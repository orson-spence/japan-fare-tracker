"""Decide which calendar searches to run on a given day.

Every origin × destination gets up to three kinds of calendar search:

- ``round_trip``: price per departure date for one trip length (rotates through the lengths).
- ``outbound``: one-way price per date from the origin to the destination.
- ``return``: one-way price per date from the destination back to the origin.

The full set is split into ``searches_per_day`` slices and one slice runs each day, so
everything is re-priced every ``Config.refresh_days`` days and each day touches every origin.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta

from .config import Config, Destination, Origin

#: Keep each calendar request to about two months of dates.
MAX_RANGE_DAYS = 60


@dataclass(frozen=True)
class Job:
    origin: Origin
    destination: Destination
    kind: str  # round_trip | outbound | return


@dataclass(frozen=True)
class CalendarQuery:
    origin: Origin
    destination: Destination
    kind: str
    trip_days: int  # round trips only; 0 for one-way legs
    date_from: date
    date_to: date

    @property
    def is_round_trip(self) -> bool:
        return self.kind == "round_trip"

    @property
    def departure_id(self) -> str:
        return self.destination.search_id if self.kind == "return" else self.origin.code

    @property
    def arrival_id(self) -> str:
        return self.origin.code if self.kind == "return" else self.destination.search_id

    def describe(self) -> str:
        if self.kind == "round_trip":
            return f"{self.origin.code} ⇄ {self.destination.name}, {self.trip_days}-day round trips"
        if self.kind == "outbound":
            return f"{self.origin.code} → {self.destination.name}, one-way"
        return f"{self.destination.name} → {self.origin.code}, one-way"


def all_jobs(config: Config) -> list[Job]:
    """Every search in one refresh, grouped by kind and destination so each day prices one or two of them."""
    return [
        Job(origin, destination, kind)
        for kind in config.search.kinds
        for destination in config.destinations
        for origin in config.origins
    ]


def jobs_for(config: Config, today: date) -> list[Job]:
    jobs = all_jobs(config)
    per_day = config.search.searches_per_day
    slot = today.toordinal() % config.refresh_days
    return jobs[slot * per_day : (slot + 1) * per_day]


def round_trip_length(config: Config, today: date) -> int:
    """Trip length for today's round-trip searches; moves to the next length each refresh."""
    lengths = config.trip.lengths
    return lengths[(today.toordinal() // config.refresh_days) % len(lengths)]


def date_range(config: Config, kind: str, trip_days: int, today: date) -> tuple[date, date] | None:
    """Dates worth pricing for one kind of search, or None if there are none today.

    Google only prices flights up to ``horizon_days`` ahead, and a calendar search that reaches
    past that returns nothing at all. So ranges are trimmed to end inside the horizon, and later
    dates are picked up as they come into range. For round trips the limit applies to the return.
    """
    trip = config.trip
    tomorrow = today + timedelta(days=1)
    horizon = today + timedelta(days=trip.horizon_days)
    shortest, longest = trip.lengths[0], trip.lengths[-1]
    if kind == "round_trip":
        start = max(trip.depart_from, tomorrow)
        end = min(trip.depart_to, horizon - timedelta(days=trip_days))
        if trip.return_by is not None:
            end = min(end, trip.return_by - timedelta(days=trip_days))
    elif kind == "outbound":
        start = max(trip.depart_from, tomorrow)
        end = min(trip.depart_to, horizon)
        if trip.return_by is not None:
            end = min(end, trip.return_by - timedelta(days=shortest))
    else:
        start = max(trip.depart_from + timedelta(days=shortest), tomorrow)
        end = min(trip.depart_to + timedelta(days=longest), horizon)
        if trip.return_by is not None:
            end = min(end, trip.return_by)
    return (start, end) if start <= end else None


def chunks(start: date, end: date, max_days: int = MAX_RANGE_DAYS) -> Iterator[tuple[date, date]]:
    while start <= end:
        stop = min(end, start + timedelta(days=max_days - 1))
        yield start, stop
        start = stop + timedelta(days=1)


def plan_queries(config: Config, today: date) -> list[CalendarQuery]:
    length = round_trip_length(config, today)
    queries = []
    for job in jobs_for(config, today):
        days = length if job.kind == "round_trip" else 0
        window = date_range(config, job.kind, days, today)
        if window is None:
            continue
        for start, end in chunks(*window):
            queries.append(CalendarQuery(job.origin, job.destination, job.kind, days, start, end))
    return queries


def first_searchable_day(config: Config, today: date) -> date | None:
    """When nothing in the window is in Google's range yet: the day the first flights come into range."""
    kinds = config.search.kinds
    if any(date_range(config, kind, config.trip.lengths[0], today) for kind in kinds):
        return None
    lead = 0 if "outbound" in kinds else config.trip.lengths[0]
    day = config.trip.depart_from + timedelta(days=lead - config.trip.horizon_days)
    return day if day > today else None


def monthly_searches(config: Config, today: date, days: int = 30) -> int:
    """Calendar searches over the next ``days`` days (flight-detail lookups not included)."""
    return sum(len(plan_queries(config, today + timedelta(days=i))) for i in range(days))
