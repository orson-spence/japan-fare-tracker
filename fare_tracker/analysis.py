"""Turn stored prices into itineraries, per-origin summaries, trend lines and alerts.

Terms used here:
- series: one calendar search's results over time: (origin, destination, kind, trip days).
- itinerary: one way to make the trip, either a round-trip ticket or two one-way tickets.
  One-way tickets can land in one city and leave from another ("into Tokyo, home from Osaka").
- fresh: a series' latest check counts as current for ``Config.freshness_days`` days (one full
  refresh plus a spare day), so the daily trend uses every search even though each one only
  runs every few days.
"""

from __future__ import annotations

import bisect
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta

from .config import Config, Origin
from .store import Observation, SeriesKey


@dataclass(frozen=True)
class Itinerary:
    origin: str
    currency: str
    depart: date
    back: date
    price: int
    into: str  # city the flight out lands in
    out_of: str  # city the flight home leaves from
    legs: tuple[Observation, ...]  # (round-trip fare,) or (outbound fare, return fare)

    @property
    def trip_days(self) -> int:
        return (self.back - self.depart).days

    @property
    def one_ticket(self) -> bool:
        return len(self.legs) == 1

    @property
    def last_checked(self) -> date:
        return max(leg.checked_on for leg in self.legs)

    @property
    def first_checked(self) -> date:
        return min(leg.checked_on for leg in self.legs)

    @property
    def route(self) -> str:
        if self.into != self.out_of:
            return f"into {self.into}, home from {self.out_of}"
        return f"{self.into} round trip" if self.one_ticket else f"{self.into}, two one-ways"

    @property
    def ticket(self) -> str:
        return "round-trip ticket" if self.one_ticket else "two one-way tickets"

    def sort_key(self) -> tuple:
        return (self.price, self.depart, self.trip_days, not self.one_ticket)


@dataclass(frozen=True)
class SeriesView:
    key: SeriesKey
    checks: tuple[date, ...]  # check days, oldest first
    by_check: Mapping[date, tuple[Observation, ...]]  # every price from each check, by date

    @property
    def destination(self) -> str:
        return self.key[1]

    @property
    def kind(self) -> str:
        return self.key[2]

    @property
    def trip_days(self) -> int:
        return self.key[3]

    @property
    def latest(self) -> tuple[Observation, ...]:
        return self.by_check[self.checks[-1]] if self.checks else ()

    def prices_as_of(self, day: date, freshness_days: int) -> tuple[Observation, ...]:
        """Prices from the latest check on or before ``day``, if that check is still fresh."""
        index = bisect.bisect_right(self.checks, day)
        if index == 0:
            return ()
        check = self.checks[index - 1]
        return self.by_check[check] if (day - check).days < freshness_days else ()


@dataclass(frozen=True)
class Options:
    by_departure: tuple[Itinerary, ...]  # cheapest itinerary for each departure date
    by_route: Mapping[tuple[str, str], Itinerary]  # cheapest for each (into, home from) pair

    @property
    def best(self) -> Itinerary | None:
        return min(self.by_departure, key=Itinerary.sort_key, default=None)


@dataclass(frozen=True)
class TrendPoint:
    """The best known itinerary on ``day``; its fares can come from earlier (still fresh) checks."""

    day: date
    fare: Itinerary


@dataclass(frozen=True)
class OriginView:
    origin: Origin
    series: tuple[SeriesView, ...]
    options: Options  # as of today
    trend: tuple[TrendPoint, ...]  # best known itinerary on each check day
    previous_best: Itinerary | None  # best on the previous check day
    lowest_before: int | None  # lowest best price before today

    @property
    def best(self) -> Itinerary | None:
        return self.options.best

    @property
    def change(self) -> int | None:
        if self.best is None or self.previous_best is None:
            return None
        return self.best.price - self.previous_best.price

    @property
    def lowest_seen(self) -> int | None:
        prices = [p for p in (self.lowest_before, self.best.price if self.best else None) if p is not None]
        return min(prices) if prices else None

    def series_for(self, fare: Observation) -> SeriesView | None:
        return next((s for s in self.series if s.key == fare.series), None)


@dataclass(frozen=True)
class Alert:
    origin: Origin
    itinerary: Itinerary
    reasons: tuple[str, ...]

    @property
    def summary(self) -> str:
        text = ", ".join(self.reasons)
        return text[:1].upper() + text[1:]


@dataclass(frozen=True)
class Report:
    today: date
    origins: tuple[OriginView, ...]
    alerts: tuple[Alert, ...]
    check_days: int
    refresh_days: int = 1

    @property
    def has_data(self) -> bool:
        return any(view.trend for view in self.origins)

    def waiting_text(self, view: OriginView) -> str:
        """Why an origin has no complete trip to show yet."""
        if not view.series:
            return "not priced yet"
        return f"still collecting prices (a full comparison takes up to {self.refresh_days} days)"


def build_report(config: Config, observations: Iterable[Observation], today: date) -> Report:
    in_scope = _scope_filter(config, today)
    grouped: dict[SeriesKey, dict[date, list[Observation]]] = defaultdict(lambda: defaultdict(list))
    for obs in observations:
        if in_scope(obs):
            grouped[obs.series][obs.checked_on].append(obs)
    check_days = {day for by_day in grouped.values() for day in by_day}

    views, alerts = [], []
    for origin in config.origins:
        series = tuple(
            _series_view(key, by_day) for key, by_day in sorted(grouped.items()) if key[0] == origin.code
        )
        trend = []
        for day in sorted({day for view in series for day in view.checks}):
            best = combine(config, origin, series, day).best
            if best is not None:
                trend.append(TrendPoint(day, best))
        earlier = [point for point in trend if point.day < today]
        view = OriginView(
            origin=origin,
            series=series,
            options=combine(config, origin, series, today),
            trend=tuple(trend),
            previous_best=earlier[-1].fare if earlier else None,
            lowest_before=min((point.fare.price for point in earlier), default=None),
        )
        views.append(view)
        alert = _alert(config, view, today)
        if alert is not None:
            alerts.append(alert)
    return Report(today, tuple(views), tuple(alerts), len(check_days), config.refresh_days)


def combine(config: Config, origin: Origin, series: Sequence[SeriesView], day: date) -> Options:
    """Every way to make the trip from fresh prices as of ``day``: the cheapest per departure date
    and per route, across round-trip tickets and pairs of one-way tickets."""
    trip = config.trip
    fresh = config.freshness_days
    cities = [d.name for d in config.destinations]
    round_trips: dict[tuple[str, int], dict[date, Observation]] = {}
    outbound: dict[str, dict[date, Observation]] = {}
    home: dict[str, dict[date, Observation]] = {}
    for view in series:
        prices = {obs.outbound_date: obs for obs in view.prices_as_of(day, fresh)}
        if not prices:
            continue
        if view.kind == "round_trip":
            round_trips[(view.destination, view.trip_days)] = prices
        elif view.kind == "outbound":
            outbound[view.destination] = prices
        else:
            home[view.destination] = prices

    # Candidates are plain tuples (cheap to compare); only the winners become Itinerary objects.
    best_by_date: dict[date, tuple] = {}
    best_by_route: dict[tuple[str, str], tuple] = {}

    def consider(candidate: tuple) -> None:
        rank = candidate[:4]
        depart, route = candidate[1], (candidate[4], candidate[5])
        if depart not in best_by_date or rank < best_by_date[depart][:4]:
            best_by_date[depart] = candidate
        if route not in best_by_route or rank < best_by_route[route][:4]:
            best_by_route[route] = candidate

    departures = {d for table in round_trips.values() for d in table} | {
        d for t in outbound.values() for d in t
    }
    for depart in departures:
        if not trip.depart_from <= depart <= trip.depart_to:
            continue
        for days in trip.lengths:
            back = depart + timedelta(days=days)
            if trip.return_by is not None and back > trip.return_by:
                continue
            for city in cities:
                fare = round_trips.get((city, days), {}).get(depart)
                if fare is not None:
                    consider((fare.price, depart, days, False, city, city, (fare,)))
            for into in cities:
                out_leg = outbound.get(into, {}).get(depart)
                if out_leg is None:
                    continue
                for out_of in cities:
                    home_leg = home.get(out_of, {}).get(back)
                    if home_leg is not None:
                        price = out_leg.price + home_leg.price
                        consider((price, depart, days, True, into, out_of, (out_leg, home_leg)))

    def itinerary(candidate: tuple) -> Itinerary:
        price, depart, days, _, into, out_of, legs = candidate
        return Itinerary(
            origin.code, origin.currency, depart, depart + timedelta(days=days), price, into, out_of, legs
        )

    return Options(
        by_departure=tuple(itinerary(best_by_date[d]) for d in sorted(best_by_date)),
        by_route={route: itinerary(c) for route, c in best_by_route.items()},
    )


def _scope_filter(config: Config, today: date):
    """Only keep prices that match the current config, so edits to it apply to old data too."""
    trip = config.trip
    currencies = {o.code: o.currency for o in config.origins}
    destinations = {d.name for d in config.destinations}
    kinds = set(config.search.kinds)
    lengths = set(trip.lengths)
    first_return = trip.depart_from + timedelta(days=trip.lengths[0])
    last_return = trip.depart_to + timedelta(days=trip.lengths[-1])

    def in_scope(obs: Observation) -> bool:
        if not (
            obs.checked_on <= today
            and currencies.get(obs.origin) == obs.currency
            and obs.destination in destinations
            and obs.kind in kinds
        ):
            return False
        if obs.kind == "round_trip":
            back_ok = trip.return_by is None or obs.return_date is None or obs.return_date <= trip.return_by
            return (
                obs.trip_days in lengths
                and trip.depart_from <= obs.outbound_date <= trip.depart_to
                and back_ok
            )
        if obs.kind == "outbound":
            return trip.depart_from <= obs.outbound_date <= trip.depart_to
        return first_return <= obs.outbound_date <= last_return and (
            trip.return_by is None or obs.outbound_date <= trip.return_by
        )

    return in_scope


def _series_view(key: SeriesKey, by_day: Mapping[date, list[Observation]]) -> SeriesView:
    checks = tuple(sorted(by_day))
    by_check = {day: tuple(sorted(by_day[day], key=lambda o: o.outbound_date)) for day in checks}
    return SeriesView(key, checks, by_check)


def _complete(config: Config, series: Sequence[SeriesView], day: date) -> bool:
    """Whether every kind of fare to every destination has fresh prices on ``day``: one full
    refresh cycle, so the day's best fare compares every option (round trips, one-ways, open-jaw)."""
    fresh = config.freshness_days
    priced = {(view.destination, view.kind) for view in series if view.prices_as_of(day, fresh)}
    return all(
        (destination.name, kind) in priced
        for destination in config.destinations
        for kind in config.search.kinds
    )


def _alert(config: Config, view: OriginView, today: date) -> Alert | None:
    """Alert when the cheapest way to make the trip from a home city (any date, trip length or
    route) is lower than it has ever been.

    Only days with a full cycle of prices count, so the first few days of partial prices never
    alert, and the low has to beat every earlier full day. A fare that stays at the low, or comes
    back up to it, doesn't alert again.
    """
    best = view.best
    if best is None or best.last_checked != today or not _complete(config, view.series, today):
        return None
    earlier = [
        point.fare.price
        for point in view.trend
        if point.day < today and _complete(config, view.series, point.day)
    ]
    if not earlier or best.price >= min(earlier):
        return None
    return Alert(view.origin, best, ("lowest fare seen yet",))
