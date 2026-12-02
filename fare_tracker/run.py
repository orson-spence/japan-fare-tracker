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
                f"Nothing to check yet: Google prices trips up to {config.trip.horizon_days} days ahead, "
                f"and the first trips in your window come into range on {long_date(opens)}."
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
                departure_id=query.origin.code,
                arrival_id=query.destination.arrival_id,
                date_from=query.date_from,
                date_to=query.date_to,
                trip_days=query.trip_days,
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
        log(f"{query.describe()}: {len(prices)} departure dates priced")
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
    message = build_message(report, details, errors, dashboard_url, notes=notes)

    should_notify = notify and (config.alerts.notify == "daily" or bool(report.alerts) or bool(errors))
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
    """Fetch airline/stops for alerted fares not looked up before. Returns searches used."""
    if not config.details.lookup_on_alert:
        return 0
    limit = min(budget, config.details.max_lookups_per_run)
    spent = 0
    for alert in report.alerts:
        obs = alert.observation
        if spent >= limit:
            break
        if obs.fare_key in details or obs.return_date is None:
            continue
        destination = next(d for d in config.destinations if d.name == obs.destination)
        spent += 1
        try:
            flight = client.flights(
                departure_id=obs.origin,
                arrival_id=destination.arrival_id,
                outbound_date=obs.outbound_date,
                return_date=obs.return_date,
                currency=obs.currency,
                country=alert.origin.country,
                adults=config.adults_for(alert.origin),
                travel_class=config.travel_class,
                stops=config.stops,
            )
        except SerpApiError as exc:
            errors.append(f"Flight details for {obs.origin} {obs.outbound_date}: {exc}")
            continue
        if flight is None:
            continue
        record = DetailRecord(
            today,
            obs.origin,
            obs.destination,
            obs.trip_days,
            obs.outbound_date,
            obs.return_date,
            obs.price,
            obs.currency,
            flight,
        )
        save_detail(data_dir, record)
        details[record.fare_key] = record
    return spent
