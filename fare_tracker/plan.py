"""Decide which calendar searches to run on a given day."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta

from .config import Config, Destination, Origin

#: Keep each calendar request to about two months of departure dates.
MAX_RANGE_DAYS = 60


@dataclass(frozen=True)
class CalendarQuery:
    origin: Origin
    destination: Destination
    trip_days: int
    date_from: date
    date_to: date

    def describe(self) -> str:
        return f"{self.origin.code} → {self.destination.name}, {self.trip_days}-day trips"


def lengths_for(config: Config, today: date) -> tuple[int, ...]:
    """Trip lengths to price today.

    With ``lengths_per_day`` below the number of lengths, a different slice is
    taken each day so every length is re-priced once per rotation.
    """
    lengths = config.trip.lengths
    per_day = config.trip.lengths_per_day
    if per_day >= len(lengths):
        return lengths
    start = (today.toordinal() * per_day) % len(lengths)
    return tuple(lengths[(start + i) % len(lengths)] for i in range(per_day))


def departure_range(config: Config, trip_days: int, today: date) -> tuple[date, date] | None:
    """Departure dates worth pricing for one trip length, or None if none are left."""
    start = max(config.trip.depart_from, today + timedelta(days=1))
    end = config.trip.depart_to
    if config.trip.return_by is not None:
        end = min(end, config.trip.return_by - timedelta(days=trip_days))
    return (start, end) if start <= end else None


def chunks(start: date, end: date, max_days: int = MAX_RANGE_DAYS) -> Iterator[tuple[date, date]]:
    while start <= end:
        stop = min(end, start + timedelta(days=max_days - 1))
        yield start, stop
        start = stop + timedelta(days=1)


def plan_queries(config: Config, today: date) -> list[CalendarQuery]:
    queries = []
    for origin in config.origins:
        for destination in config.destinations:
            for days in lengths_for(config, today):
                window = departure_range(config, days, today)
                if window is None:
                    continue
                for start, end in chunks(*window):
                    queries.append(CalendarQuery(origin, destination, days, start, end))
    return queries


def monthly_searches(config: Config, today: date, days: int = 30) -> int:
    """Calendar searches over the next ``days`` days (flight-detail lookups not included)."""
    return sum(len(plan_queries(config, today + timedelta(days=i))) for i in range(days))
