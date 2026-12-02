"""CSV storage, kept in the repo so every day's prices build the trend history.

- ``data/calendar/YYYY-MM-DD.csv``: every calendar price seen on that check day. One file per
  day means old files never change, so the repo's git history stays small.
- ``data/details.csv``: airline/stops lookups for fares that triggered an alert.
- ``data/runs.csv``: one line per run (searches used and left, errors).

Each price has a ``kind``: ``round_trip`` (``trip_days`` long, departing ``outbound_date``),
``outbound`` (one-way from the origin to the destination on ``outbound_date``) or ``return``
(one-way from the destination home to the origin on ``outbound_date``). ``origin`` is always
the traveler's home airport and ``destination`` the city in Japan. Rows written before the
``kind`` column existed are round trips.
"""

from __future__ import annotations

import csv
import os
import tempfile
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from .serpapi import FlightDetails

SeriesKey = tuple[str, str, str, int]  # (origin code, destination name, kind, trip days)
FareKey = tuple[str, str, str, int, date, "date | None", int]

CALENDAR_FIELDS = (
    "checked_on",
    "origin",
    "destination",
    "kind",
    "trip_days",
    "outbound_date",
    "return_date",
    "price",
    "currency",
    "low_price",
)
DETAIL_FIELDS = (
    "checked_on",
    "origin",
    "destination",
    "kind",
    "trip_days",
    "outbound_date",
    "return_date",
    "price",
    "currency",
    "live_price",
    "airlines",
    "stops",
    "duration_min",
    "arrival_airport",
    "departure_time",
    "price_level",
    "typical_low",
    "typical_high",
)
RUN_FIELDS = ("checked_on", "finished_at", "searches_used", "searches_left", "errors")


@dataclass(frozen=True)
class Observation:
    """One price from the Google Flights calendar, as seen on ``checked_on``."""

    checked_on: date
    origin: str
    destination: str
    trip_days: int
    outbound_date: date
    return_date: date | None
    price: int
    currency: str
    low_price: bool = False
    kind: str = "round_trip"

    @property
    def series(self) -> SeriesKey:
        return (self.origin, self.destination, self.kind, self.trip_days)

    @property
    def fare_key(self) -> FareKey:
        return (
            self.origin,
            self.destination,
            self.kind,
            self.trip_days,
            self.outbound_date,
            self.return_date,
            self.price,
        )


@dataclass(frozen=True)
class DetailRecord:
    """Itinerary details for one calendar fare (``price`` is the calendar price it was looked up for)."""

    checked_on: date
    origin: str
    destination: str
    trip_days: int
    outbound_date: date
    return_date: date | None
    price: int
    currency: str
    flight: FlightDetails
    kind: str = "round_trip"

    @classmethod
    def for_fare(cls, checked_on: date, fare: Observation, flight: FlightDetails) -> DetailRecord:
        return cls(
            checked_on,
            fare.origin,
            fare.destination,
            fare.trip_days,
            fare.outbound_date,
            fare.return_date,
            fare.price,
            fare.currency,
            flight,
            fare.kind,
        )

    @property
    def fare_key(self) -> FareKey:
        return (
            self.origin,
            self.destination,
            self.kind,
            self.trip_days,
            self.outbound_date,
            self.return_date,
            self.price,
        )


# --- calendar prices ---------------------------------------------------------


def save_observations(data_dir: Path, observations: Sequence[Observation]) -> None:
    """Add prices. A same-day re-run replaces that day's rows for the series it re-checked."""
    by_day: dict[date, list[Observation]] = {}
    for obs in observations:
        by_day.setdefault(obs.checked_on, []).append(obs)
    for day, new in by_day.items():
        path = data_dir / "calendar" / f"{day.isoformat()}.csv"
        replaced = {o.series for o in new}
        kept = [o for o in _read(path, _to_observation) if o.series not in replaced]
        rows = sorted([*kept, *new], key=lambda o: (*o.series, o.outbound_date))
        _write(path, CALENDAR_FIELDS, (_from_observation(o) for o in rows))


def load_observations(data_dir: Path) -> list[Observation]:
    folder = data_dir / "calendar"
    if not folder.is_dir():
        return []
    return [obs for path in sorted(folder.glob("*.csv")) for obs in _read(path, _to_observation)]


def _to_observation(row: dict[str, str]) -> Observation:
    return Observation(
        checked_on=date.fromisoformat(row["checked_on"]),
        origin=row["origin"],
        destination=row["destination"],
        trip_days=int(row["trip_days"]),
        outbound_date=date.fromisoformat(row["outbound_date"]),
        return_date=date.fromisoformat(row["return_date"]) if row.get("return_date") else None,
        price=int(row["price"]),
        currency=row["currency"],
        low_price=row.get("low_price") == "1",
        kind=row.get("kind") or "round_trip",
    )


def _from_observation(obs: Observation) -> dict[str, object]:
    return {
        "checked_on": obs.checked_on.isoformat(),
        "origin": obs.origin,
        "destination": obs.destination,
        "kind": obs.kind,
        "trip_days": obs.trip_days,
        "outbound_date": obs.outbound_date.isoformat(),
        "return_date": obs.return_date.isoformat() if obs.return_date else "",
        "price": obs.price,
        "currency": obs.currency,
        "low_price": int(obs.low_price),
    }


# --- flight details ------------------------------------------------------------


def save_detail(data_dir: Path, record: DetailRecord) -> None:
    path = data_dir / "details.csv"
    key = (record.checked_on, record.fare_key)
    kept = [r for r in _read(path, _to_detail) if (r.checked_on, r.fare_key) != key]
    _write(path, DETAIL_FIELDS, (_from_detail(r) for r in [*kept, record]))


def load_details(data_dir: Path) -> list[DetailRecord]:
    return _read(data_dir / "details.csv", _to_detail)


def _to_detail(row: dict[str, str]) -> DetailRecord:
    def optional_int(name: str) -> int | None:
        return int(row[name]) if row.get(name) else None

    flight = FlightDetails(
        price=int(row["live_price"]),
        airlines=tuple(a for a in row.get("airlines", "").split("|") if a),
        stops=int(row["stops"]),
        duration_min=optional_int("duration_min"),
        arrival_airport=row.get("arrival_airport") or None,
        departure_time=row.get("departure_time") or None,
        price_level=row.get("price_level") or None,
        typical_low=optional_int("typical_low"),
        typical_high=optional_int("typical_high"),
    )
    return DetailRecord(
        checked_on=date.fromisoformat(row["checked_on"]),
        origin=row["origin"],
        destination=row["destination"],
        trip_days=int(row["trip_days"]),
        outbound_date=date.fromisoformat(row["outbound_date"]),
        return_date=date.fromisoformat(row["return_date"]) if row.get("return_date") else None,
        price=int(row["price"]),
        currency=row["currency"],
        flight=flight,
        kind=row.get("kind") or "round_trip",
    )


def _from_detail(record: DetailRecord) -> dict[str, object]:
    flight = record.flight
    return {
        "checked_on": record.checked_on.isoformat(),
        "origin": record.origin,
        "destination": record.destination,
        "kind": record.kind,
        "trip_days": record.trip_days,
        "outbound_date": record.outbound_date.isoformat(),
        "return_date": record.return_date.isoformat() if record.return_date else "",
        "price": record.price,
        "currency": record.currency,
        "live_price": flight.price,
        "airlines": "|".join(flight.airlines),
        "stops": flight.stops,
        "duration_min": flight.duration_min or "",
        "arrival_airport": flight.arrival_airport or "",
        "departure_time": flight.departure_time or "",
        "price_level": flight.price_level or "",
        "typical_low": flight.typical_low or "",
        "typical_high": flight.typical_high or "",
    }


# --- run log ---------------------------------------------------------------------


def append_run(
    data_dir: Path,
    checked_on: date,
    *,
    searches_used: int,
    searches_left: int | None,
    errors: Sequence[str],
    finished_at: datetime,
) -> None:
    path = data_dir / "runs.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RUN_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(
            {
                "checked_on": checked_on.isoformat(),
                "finished_at": finished_at.isoformat(timespec="seconds"),
                "searches_used": searches_used,
                "searches_left": "" if searches_left is None else searches_left,
                "errors": " | ".join(errors),
            }
        )


def searches_used(data_dir: Path, start: date, end: date) -> int:
    """Searches recorded in the run log for check days from ``start`` to ``end`` (inclusive)."""

    def convert(row: dict[str, str]) -> tuple[date, int]:
        return date.fromisoformat(row["checked_on"]), int(row["searches_used"] or 0)

    return sum(used for day, used in _read(data_dir / "runs.csv", convert) if start <= day <= end)


# --- csv helpers -------------------------------------------------------------------


def _read(path: Path, convert) -> list:
    """Read rows with ``convert``; rows that don't parse (hand edits, old formats) are skipped."""
    if not path.exists():
        return []
    items = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            try:
                items.append(convert(row))
            except (KeyError, TypeError, ValueError):
                continue
    return items


def _write(path: Path, fields: Sequence[str], rows: Iterable[dict[str, object]]) -> None:
    """Write atomically so an interrupted run never leaves a half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        os.chmod(tmp, 0o644)  # mkstemp creates files readable only by the owner
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
