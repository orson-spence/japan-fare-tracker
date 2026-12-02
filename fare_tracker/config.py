"""Load and validate ``config.toml``."""

from __future__ import annotations

import math
import re
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

#: Config cabin name -> SerpApi ``travel_class`` code.
CABINS: dict[str | int, int] = {"economy": 1, "premium_economy": 2, "business": 3, "first": 4}
#: Config ``max_stops`` -> SerpApi ``stops`` code (0 any, 1 nonstop, 2 one stop or fewer, 3 two or fewer).
STOPS: dict[str | int, int] = {"any": 0, 0: 1, 1: 2, 2: 3}
NOTIFY_MODES: dict[str | int, None] = {"daily": None, "alerts": None}

_IATA = re.compile(r"^[A-Z]{3}$")
_LOCATION_ID = re.compile(r"^/[mg]/[0-9a-z_]+$")
_CURRENCY = re.compile(r"^[A-Z]{3}$")
_COUNTRY = re.compile(r"^[a-z]{2}$")


class ConfigError(ValueError):
    """config.toml is missing something or has a value the tracker can't use."""


@dataclass(frozen=True)
class Origin:
    code: str
    name: str
    currency: str = "USD"
    country: str = "us"
    adults: int | None = None
    target: int | None = None

    @property
    def label(self) -> str:
        return f"{self.name} ({self.code})"


@dataclass(frozen=True)
class Destination:
    """Where to search: one airport code (``NRT``) or one Google location ID (``/m/03_3d`` = Japan).

    The calendar search takes a single destination; a comma-separated list of airports
    returns nothing. A country or city ID covers every airport in it.
    """

    name: str
    search_id: str

    @property
    def arrival_id(self) -> str:
        return self.search_id


@dataclass(frozen=True)
class Trip:
    depart_from: date
    depart_to: date
    return_by: date | None
    lengths: tuple[int, ...]
    adults: int
    cabin: str
    max_stops: str | int
    currency: str = "USD"
    country: str = "us"
    horizon_days: int = 330


@dataclass(frozen=True)
class Alerts:
    notify: str
    drop_percent: float
    min_history_days: int
    new_low_margin_percent: float = 2.0


@dataclass(frozen=True)
class Details:
    lookup_on_alert: bool
    max_lookups_per_run: int


@dataclass(frozen=True)
class Search:
    """What gets priced for every origin and destination, and how many calendar searches a day.

    Round trips are one search per destination (one trip length at a time). One-way flights are
    two searches per destination (out and home) and cover every trip length at once, which is
    what makes "fly into one city, home from another" possible.
    """

    round_trips: bool = True
    one_ways: bool = True
    searches_per_day: int = 6

    @property
    def kinds(self) -> tuple[str, ...]:
        return (("round_trip",) if self.round_trips else ()) + (
            ("outbound", "return") if self.one_ways else ()
        )


@dataclass(frozen=True)
class Config:
    trip: Trip
    origins: tuple[Origin, ...]
    destinations: tuple[Destination, ...]
    alerts: Alerts
    details: Details
    timezone: str
    searches_per_month: int = 250
    search: Search = Search()

    @property
    def searches_per_refresh(self) -> int:
        """Calendar searches needed to re-price everything once."""
        return len(self.origins) * len(self.destinations) * len(self.search.kinds)

    @property
    def daily_search_cap(self) -> int:
        """Most searches allowed in one day. Never spending more than budget ÷ 31 a day keeps every
        month (whenever SerpApi's month starts) under budget, even with manual re-runs."""
        return self.searches_per_month // 31

    def adults_for(self, origin: Origin) -> int:
        return origin.adults or self.trip.adults

    @property
    def travel_class(self) -> int:
        return CABINS[self.trip.cabin]

    @property
    def stops(self) -> int:
        return STOPS[self.trip.max_stops]

    @property
    def refresh_days(self) -> int:
        """Days it takes to re-price everything once at ``searches_per_day``."""
        return max(1, math.ceil(self.searches_per_refresh / self.search.searches_per_day))

    @property
    def freshness_days(self) -> int:
        """How long a price counts as current: one full rotation plus a spare day for a missed run."""
        return self.refresh_days + 1


def load_config(path: str | Path) -> Config:
    path = Path(path)
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigError(f"Config file not found: {path}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"{path} is not valid TOML: {exc}") from exc
    return parse_config(raw)


def parse_config(raw: Mapping[str, Any]) -> Config:
    trip = _trip(_table(raw, "trip"))

    origins = tuple(_origin(item, i, trip) for i, item in enumerate(_list(raw, "origins", "config"), 1))
    if not origins:
        raise ConfigError("Add at least one [[origins]] entry")
    _unique((o.code for o in origins), "origin code")

    destinations = tuple(
        _destination(item, i) for i, item in enumerate(_list(raw, "destinations", "config"), 1)
    )
    if not destinations:
        raise ConfigError("Add at least one [[destinations]] entry")
    _unique((d.name for d in destinations), "destination name")

    alerts_raw = _table(raw, "alerts", required=False)
    alerts = Alerts(
        notify=str(_choice(alerts_raw.get("notify", "daily"), NOTIFY_MODES, "alerts.notify")),
        drop_percent=_non_negative_number(alerts_raw.get("drop_percent", 8), "alerts.drop_percent"),
        min_history_days=_non_negative_int(alerts_raw.get("min_history_days", 3), "alerts.min_history_days"),
        new_low_margin_percent=_non_negative_number(
            alerts_raw.get("new_low_margin_percent", 2), "alerts.new_low_margin_percent"
        ),
    )

    details_raw = _table(raw, "details", required=False)
    details = Details(
        lookup_on_alert=_bool(details_raw.get("lookup_on_alert", True), "details.lookup_on_alert"),
        max_lookups_per_run=_non_negative_int(
            details_raw.get("max_lookups_per_run", 4), "details.max_lookups_per_run"
        ),
    )

    timezone = str(_table(raw, "schedule", required=False).get("timezone", "UTC"))
    try:
        ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ConfigError(f"schedule.timezone {timezone!r} is not a known time zone") from exc

    budget = _table(raw, "budget", required=False).get("searches_per_month", 250)
    budget = _positive_int(budget, "budget.searches_per_month")
    if budget < 31:
        raise ConfigError("budget.searches_per_month must be at least 31 (one search a day)")

    search_raw = _table(raw, "search", required=False)
    search = Search(
        round_trips=_bool(search_raw.get("round_trips", True), "search.round_trips"),
        one_ways=_bool(search_raw.get("one_ways", True), "search.one_ways"),
        searches_per_day=_positive_int(search_raw.get("searches_per_day", 6), "search.searches_per_day"),
    )
    if not search.kinds:
        raise ConfigError("search.round_trips and search.one_ways can't both be false")

    return Config(trip, origins, destinations, alerts, details, timezone, budget, search)


def _trip(raw: Mapping[str, Any]) -> Trip:
    lengths = tuple(_positive_int(v, "trip.trip_lengths") for v in _list(raw, "trip_lengths", "trip"))
    if not lengths:
        raise ConfigError("trip.trip_lengths needs at least one trip length (in days)")
    _unique((str(n) for n in lengths), "trip length")

    trip = Trip(
        depart_from=_date(raw, "depart_from", "trip"),
        depart_to=_date(raw, "depart_to", "trip"),
        return_by=_date(raw, "return_by", "trip", required=False),
        lengths=tuple(sorted(lengths)),
        adults=_positive_int(raw.get("adults", 1), "trip.adults"),
        cabin=str(_choice(raw.get("cabin", "economy"), CABINS, "trip.cabin")),
        max_stops=_choice(raw.get("max_stops", "any"), STOPS, "trip.max_stops"),
        currency=_currency(raw.get("currency", "USD"), "trip.currency"),
        country=_country(raw.get("country", "us"), "trip.country"),
        horizon_days=_positive_int(raw.get("horizon_days", 330), "trip.horizon_days"),
    )
    if trip.depart_from > trip.depart_to:
        raise ConfigError("trip.depart_from must be on or before trip.depart_to")
    if trip.return_by is not None and trip.return_by <= trip.depart_from:
        raise ConfigError("trip.return_by must be after trip.depart_from")
    return trip


def _origin(item: Any, index: int, trip: Trip) -> Origin:
    where = f"origins #{index}"
    if not isinstance(item, Mapping):
        raise ConfigError(f"{where} must be a table with at least a code")
    code = _iata(item.get("code"), f"{where}.code")
    currency = _currency(item.get("currency", trip.currency), f"{where}.currency")
    country = _country(item.get("country", trip.country), f"{where}.country")
    adults = _positive_int(item["adults"], f"{where}.adults") if "adults" in item else None
    target = _positive_int(item["target"], f"{where}.target") if "target" in item else None
    return Origin(code, str(item.get("name") or code), currency, country, adults, target)


def _destination(item: Any, index: int) -> Destination:
    where = f"destinations #{index}"
    if not isinstance(item, Mapping):
        raise ConfigError(f"{where} must be a table with a name and an id")
    name = str(item.get("name") or "").strip()
    if not name:
        raise ConfigError(f"{where} needs a name")
    value = str(item.get("id") or "").strip()
    if not value:
        raise ConfigError(f"{where} needs an id: one airport code (NRT) or a Google location ID (/m/03_3d)")
    if "," in value:
        raise ConfigError(
            f"{where}.id has several airports; the calendar search takes one destination. "
            'Use a city or country ID instead (Japan is "/m/03_3d") or add one destination per airport.'
        )
    if _LOCATION_ID.match(value):
        return Destination(name, value)
    return Destination(name, _iata(value, f"{where}.id"))


# --- small validators -------------------------------------------------------


def _table(raw: Mapping[str, Any], key: str, *, required: bool = True) -> Mapping[str, Any]:
    value = raw.get(key)
    if value is None:
        if required:
            raise ConfigError(f"config.toml needs a [{key}] section")
        return {}
    if not isinstance(value, Mapping):
        raise ConfigError(f"[{key}] must be a table")
    return value


def _list(raw: Mapping[str, Any], key: str, where: str) -> list[Any]:
    value = raw.get(key)
    if value is None:
        raise ConfigError(f"{where} is missing {key}")
    if not isinstance(value, list):
        raise ConfigError(f"{where}.{key} must be a list")
    return value


def _date(raw: Mapping[str, Any], key: str, where: str, *, required: bool = True) -> date | None:
    value = raw.get(key)
    if value is None:
        if required:
            raise ConfigError(f"{where}.{key} is required (YYYY-MM-DD)")
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError as exc:
        raise ConfigError(f"{where}.{key} must be a date like 2027-10-01 (got {value!r})") from exc


def _currency(value: Any, name: str) -> str:
    code = str(value).strip().upper()
    if not _CURRENCY.match(code):
        raise ConfigError(f"{name} must be a 3-letter currency code like USD (got {value!r})")
    return code


def _country(value: Any, name: str) -> str:
    code = str(value).strip().lower()
    if not _COUNTRY.match(code):
        raise ConfigError(f"{name} must be a 2-letter country code like us (got {value!r})")
    return code


def _iata(value: Any, name: str) -> str:
    code = str(value or "").strip().upper()
    if not _IATA.match(code):
        raise ConfigError(f"{name} must be a 3-letter airport code (got {value!r})")
    return code


def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ConfigError(f"{name} must be a whole number of 1 or more (got {value!r})")
    return value


def _non_negative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ConfigError(f"{name} must be a whole number of 0 or more (got {value!r})")
    return value


def _non_negative_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ConfigError(f"{name} must be a number of 0 or more (got {value!r})")
    return float(value)


def _bool(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise ConfigError(f"{name} must be true or false (got {value!r})")
    return value


def _choice(value: Any, options: Mapping[str | int, Any], name: str) -> str | int:
    key = value.strip().lower() if isinstance(value, str) else value
    if isinstance(key, bool) or key not in options:
        allowed = ", ".join(f'"{o}"' if isinstance(o, str) else str(o) for o in options)
        raise ConfigError(f"{name} must be one of {allowed} (got {value!r})")
    return key


def _unique(values: Any, what: str) -> None:
    seen: set[str] = set()
    for value in values:
        if value in seen:
            raise ConfigError(f"Duplicate {what}: {value}")
        seen.add(value)
