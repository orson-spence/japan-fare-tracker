"""Turn stored prices into per-origin summaries, trend lines and alerts.

Terms used here:
- series: one origin → destination group for one trip length (one calendar search).
- route: one origin → destination group, all trip lengths combined.
- best known fare on a day: the cheapest price among every series' latest check that
  is still fresh (see ``Config.freshness_days``). When trip lengths rotate, this is
  what keeps the trend daily even though each length is only re-priced every few days.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date

from .config import Config, Origin
from .fmt import money, percent_change
from .store import Observation, SeriesKey


def _cheapest(observations: Iterable[Observation]) -> Observation | None:
    return min(observations, key=lambda o: (o.price, o.outbound_date, o.trip_days), default=None)


@dataclass(frozen=True)
class SeriesView:
    key: SeriesKey
    daily: tuple[Observation, ...]  # cheapest departure date on each check day, oldest first
    snapshot: tuple[Observation, ...]  # every departure date from the latest check
    prior_dates: frozenset[date] | None = None  # departure dates priced in the check before that

    @property
    def trip_days(self) -> int:
        return self.key[2]

    def is_newly_released(self, obs: Observation) -> bool:
        """True if ``obs`` is from the latest check but its date wasn't on sale in the one before."""
        return self.prior_dates is not None and obs.outbound_date not in self.prior_dates

    @property
    def latest(self) -> Observation | None:
        return self.daily[-1] if self.daily else None

    def latest_on_or_before(self, day: date) -> Observation | None:
        for obs in reversed(self.daily):
            if obs.checked_on <= day:
                return obs
        return None


def best_known(series: Sequence[SeriesView], day: date, freshness_days: int) -> Observation | None:
    """Cheapest fare across ``series`` whose latest check on/before ``day`` is still fresh."""
    fresh = []
    for view in series:
        obs = view.latest_on_or_before(day)
        if obs is not None and (day - obs.checked_on).days < freshness_days:
            fresh.append(obs)
    return _cheapest(fresh)


@dataclass(frozen=True)
class TrendPoint:
    """The best known fare on ``day``. ``fare.checked_on`` can be earlier when it was carried forward."""

    day: date
    fare: Observation


def _trend(series: Sequence[SeriesView], freshness_days: int) -> tuple[TrendPoint, ...]:
    days = sorted({obs.checked_on for view in series for obs in view.daily})
    points = []
    for day in days:
        fare = best_known(series, day, freshness_days)
        if fare is not None:
            points.append(TrendPoint(day, fare))
    return tuple(points)


@dataclass(frozen=True)
class RouteView:
    origin: Origin
    destination: str
    series: tuple[SeriesView, ...]  # in config trip-length order
    trend: tuple[TrendPoint, ...]  # best known fare on each check day (any trip length)
    by_departure: tuple[Observation, ...]  # cheapest fresh fare per departure date (any length)


@dataclass(frozen=True)
class OriginView:
    origin: Origin
    routes: tuple[RouteView, ...]
    trend: tuple[TrendPoint, ...]  # best known fare on each check day, across routes
    best: Observation | None  # best known fare today
    previous_best: Observation | None  # best known fare on the previous check day
    lowest_before: int | None  # lowest best-known fare before today

    @property
    def change(self) -> int | None:
        if self.best is None or self.previous_best is None:
            return None
        return self.best.price - self.previous_best.price

    @property
    def lowest_seen(self) -> int | None:
        prices = [p for p in (self.lowest_before, self.best.price if self.best else None) if p is not None]
        return min(prices) if prices else None


@dataclass(frozen=True)
class Alert:
    origin: Origin
    observation: Observation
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

    @property
    def has_data(self) -> bool:
        return any(view.trend for view in self.origins)


def build_report(config: Config, observations: Iterable[Observation], today: date) -> Report:
    in_scope = _scope_filter(config, today)
    grouped: dict[SeriesKey, dict[date, list[Observation]]] = defaultdict(lambda: defaultdict(list))
    check_days: set[date] = set()
    for obs in observations:
        if in_scope(obs):
            grouped[obs.series][obs.checked_on].append(obs)
            check_days.add(obs.checked_on)

    fresh = config.freshness_days
    views, alerts = [], []
    for origin in config.origins:
        routes = []
        for destination in config.destinations:
            keys = [(origin.code, destination.name, days) for days in config.trip.lengths]
            series = tuple(_series_view(key, grouped[key]) for key in keys if key in grouped)
            routes.append(
                RouteView(
                    origin,
                    destination.name,
                    series,
                    _trend(series, fresh),
                    _by_departure(series, today, fresh),
                )
            )
        every_series = [s for route in routes for s in route.series]
        trend = _trend(every_series, fresh)
        best = best_known(every_series, today, fresh)
        earlier = [point for point in trend if point.day < today]
        previous_best = earlier[-1].fare if earlier else None
        lowest_before = min((point.fare.price for point in earlier), default=None)
        view = OriginView(origin, tuple(routes), trend, best, previous_best, lowest_before)
        views.append(view)
        alert = _alert(config, view, today, history_days=len(earlier))
        if alert is not None:
            alerts.append(alert)
    return Report(today, tuple(views), tuple(alerts), len(check_days))


def _scope_filter(config: Config, today: date):
    """Only keep prices that match the current config, so edits to it apply to old data too."""
    trip = config.trip
    currencies = {o.code: o.currency for o in config.origins}
    destinations = {d.name for d in config.destinations}
    lengths = set(trip.lengths)

    def in_scope(obs: Observation) -> bool:
        return (
            obs.checked_on <= today
            and currencies.get(obs.origin) == obs.currency
            and obs.destination in destinations
            and obs.trip_days in lengths
            and trip.depart_from <= obs.outbound_date <= trip.depart_to
            and (trip.return_by is None or obs.return_date is None or obs.return_date <= trip.return_by)
        )

    return in_scope


def _series_view(key: SeriesKey, by_day: dict[date, list[Observation]]) -> SeriesView:
    days = sorted(by_day)
    daily = tuple(_cheapest(by_day[day]) for day in days)
    snapshot = tuple(sorted(by_day[days[-1]], key=lambda o: o.outbound_date))
    prior = frozenset(o.outbound_date for o in by_day[days[-2]]) if len(days) > 1 else None
    return SeriesView(key, daily, snapshot, prior)  # type: ignore[arg-type]


def _by_departure(series: Sequence[SeriesView], today: date, freshness_days: int) -> tuple[Observation, ...]:
    cheapest: dict[date, Observation] = {}
    for view in series:
        latest = view.latest
        if latest is None or (today - latest.checked_on).days >= freshness_days:
            continue
        for obs in view.snapshot:
            current = cheapest.get(obs.outbound_date)
            if current is None or (obs.price, obs.trip_days) < (current.price, current.trip_days):
                cheapest[obs.outbound_date] = obs
    return tuple(cheapest[day] for day in sorted(cheapest))


def _alert(config: Config, view: OriginView, today: date, *, history_days: int) -> Alert | None:
    """Alert on a fare seen today that is a new low, a big drop, or under the origin's target.

    While the window is still coming into Google's range, a cheaper best fare is often just a
    date that went on sale since the last check. That is reported as such, not as a price drop.
    """
    best, previous = view.best, view.previous_best
    if best is None or best.checked_on != today:
        return None
    series = next((s for route in view.routes for s in route.series if s.key == best.series), None)
    newly_released = series is not None and series.is_newly_released(best)
    reasons = []
    margin = config.alerts.new_low_margin_percent / 100
    if (
        history_days >= config.alerts.min_history_days
        and view.lowest_before is not None
        and best.price < view.lowest_before
        and best.price <= view.lowest_before * (1 - margin)
    ):
        reasons.append(
            "lowest fare seen yet, on a date that just went on sale"
            if newly_released
            else "lowest fare seen yet"
        )
    if previous is not None and not newly_released:
        drop = -percent_change(previous.price, best.price)
        if drop > 0 and drop >= config.alerts.drop_percent:
            reasons.append(f"down {drop:.0f}% since the last check")
    target = view.origin.target
    if target is not None and best.price <= target:
        if previous is None or previous.price > target or best.price < previous.price:
            reasons.append(f"at or under your {money(target, view.origin.currency)} target")
    return Alert(view.origin, best, tuple(reasons)) if reasons else None
