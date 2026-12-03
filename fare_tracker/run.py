"""One daily run: search, save, analyse, update the dashboard, notify."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Protocol

from .analysis import Report, build_report
from .config import Config
from .dashboard import write_dashboard
from .fmt import long_date
from .notify import Channel, Message, build_message, send_all
from .plan import first_searchable_day, plan_queries
from .serpapi import CalendarResult, FlightDetails, SerpApiError
from .store import (
    DetailRecord,
    FareKey,
    Observation,
    append_run,
    load_details,
    load_observations,
    save_detail,
    save_observations,
    searches_used,
)

#: When SerpApi reports fewer searches left than this many days of calendar checks,
#: stop spending searches on flight details.
DETAIL_RESERVE_DAYS = 7


class FlightsClient(Protocol):
    def calendar(self, **kwargs) -> CalendarResult: ...
    def flights(self, **kwargs) -> FlightDetails | None: ...
    def searches_left(self) -> int | None: ...


@dataclass(frozen=True)
class Budget:
    """What this run may spend."""

    daily_cap: int
    used_earlier_today: int
    serpapi_left: int | None

    @property
    def allowance(self) -> int:
        allowance = max(self.daily_cap - self.used_earlier_today, 0)
        return allowance if self.serpapi_left is None else min(allowance, self.serpapi_left)

    @property
    def serpapi_is_limit(self) -> bool:
        return self.serpapi_left is not None and self.serpapi_left < self.daily_cap - self.used_earlier_today


@dataclass
class RunResult:
    report: Report
    message: Message
    searches_used: int
    searches_left: int | None
    errors: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    notify_failures: list[str] = field(default_factory=list)
    notified: bool = False
    prices_saved: int = 0


def run_daily(
    config: Config,
    client: FlightsClient,
    *,
    root: Path,
    today: date,
    channels: Sequence[Channel] = (),
    dashboard_url: str | None = None,
    notify: bool = True,
    banner: str | None = None,
    log: Callable[[str], None] = print,
) -> RunResult:
    data_dir = root / "data"
    queries = plan_queries(config, today)
    budget = Budget(config.daily_search_cap, searches_used(data_dir, today, today), client.searches_left())
    used = 0
    errors: list[str] = []
    notes: list[str] = []
    fresh: list[Observation] = []

    if not queries:
        opens = first_searchable_day(config, today)
        if opens is not None:
            notes.append(
                f"Nothing to check yet: Google prices flights up to {config.trip.horizon_days} days ahead, "
                f"and the first flights in your window come into range on {long_date(opens)}."
            )
        else:
            notes.append("Nothing to check: the departure window has passed. You can disable the workflow.")
    for index, query in enumerate(queries):
        if used >= budget.allowance:
            skipped = len(queries) - index
            if budget.serpapi_is_limit:
                errors.append(f"Out of SerpApi searches; skipped {skipped} of today's checks.")
            else:
                notes.append(
                    f"Daily search limit reached ({config.daily_search_cap} a day keeps the month under "
                    f"{config.searches_per_month}); skipped {skipped} of today's checks."
                )
            break
        used += 1
        try:
            result = client.calendar(
                departure_id=query.departure_id,
                arrival_id=query.arrival_id,
                date_from=query.date_from,
                date_to=query.date_to,
                trip_days=query.trip_days or None,
                currency=query.origin.currency,
                country=query.origin.country,
                adults=config.adults_for(query.origin),
                travel_class=config.travel_class,
                stops=config.stops,
            )
        except SerpApiError as exc:
            errors.append(f"{query.describe()}: {exc}")
            continue
        prices = result.prices
        log(f"{query.describe()}: {len(prices)} dates priced")
        if not prices:
            notes.append(f"{query.describe()}: no prices returned ({result.note}).")
        fresh.extend(
            Observation(
                checked_on=today,
                origin=query.origin.code,
                destination=query.destination.name,
                trip_days=query.trip_days,
                outbound_date=price.outbound_date,
                return_date=price.return_date,
                price=price.price,
                currency=query.origin.currency,
                low_price=price.low_price,
                kind=query.kind,
            )
            for price in prices
        )

    save_observations(data_dir, fresh)
    report = build_report(config, load_observations(data_dir), today)

    details: dict[FareKey, DetailRecord] = {record.fare_key: record for record in load_details(data_dir)}
    lookup_budget = budget.allowance - used
    if budget.serpapi_left is not None:
        lookup_budget = min(lookup_budget, budget.serpapi_left - used - len(queries) * DETAIL_RESERVE_DAYS)
    used += _look_up_alert_flights(config, client, report, details, data_dir, today, lookup_budget, errors)

    remaining = None if budget.serpapi_left is None else max(budget.serpapi_left - used, 0)
    month_used = searches_used(data_dir, today.replace(day=1), today) + used
    write_dashboard(
        root,
        config,
        report,
        details,
        searches_used=used,
        month_used=month_used,
        searches_left=remaining,
        errors=errors,
        notes=notes,
        banner=banner,
    )
    # The price summary goes out on its day (weekly by default); a new all-time low, or a run
    # that hit problems, posts on any day without the summary. A day with nothing to post still
    # builds the summary for the job log.
    summary_due = config.alerts.summary_due(today)
    urgent_news = bool(report.alerts) or bool(errors)
    message = build_message(
        report,
        details,
        errors,
        dashboard_url,
        notes=notes,
        summary=summary_due or not urgent_news,
        weekly=summary_due and config.alerts.summary_day != "daily",
    )
    should_notify = notify and (summary_due or urgent_news)
    failures = send_all(channels, message) if should_notify else []
    append_run(
        data_dir,
        today,
        searches_used=used,
        searches_left=remaining,
        errors=[*errors, *notes],
        finished_at=datetime.now(UTC),
    )
    return RunResult(
        report,
        message,
        used,
        remaining,
        errors,
        notes,
        failures,
        notified=should_notify,
        prices_saved=len(fresh),
    )


def _look_up_alert_flights(
    config: Config,
    client: FlightsClient,
    report: Report,
    details: dict[FareKey, DetailRecord],
    data_dir: Path,
    today: date,
    budget: int,
    errors: list[str],
) -> int:
    """Fetch airline/stops for each leg of alerted itineraries not looked up before.

    A round-trip ticket is one lookup; two one-way tickets are one lookup each. Returns searches used.
    """
    if not config.details.lookup_on_alert:
        return 0
    limit = min(budget, config.details.max_lookups_per_run)
    spent = 0
    for alert in report.alerts:
        for leg in alert.itinerary.legs:
            if spent >= limit:
                return spent
            if leg.fare_key in details:
                continue
            city = next(d for d in config.destinations if d.name == leg.destination).search_id
            from_id, to_id = (city, leg.origin) if leg.kind == "return" else (leg.origin, city)
            spent += 1
            try:
                flight = client.flights(
                    departure_id=from_id,
                    arrival_id=to_id,
                    outbound_date=leg.outbound_date,
                    return_date=leg.return_date if leg.kind == "round_trip" else None,
                    currency=leg.currency,
                    country=alert.origin.country,
                    adults=config.adults_for(alert.origin),
                    travel_class=config.travel_class,
                    stops=config.stops,
                )
            except SerpApiError as exc:
                errors.append(f"Flight details for {from_id} → {to_id} on {leg.outbound_date}: {exc}")
                continue
            if flight is None:
                continue
            record = DetailRecord.for_fare(today, leg, flight)
            save_detail(data_dir, record)
            details[record.fare_key] = record
    return spent
