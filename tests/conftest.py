from __future__ import annotations

import copy
import tomllib
from datetime import date, timedelta
from pathlib import Path

import pytest

from fare_tracker.config import Config, parse_config
from fare_tracker.store import Observation

ROOT = Path(__file__).resolve().parents[1]
TOKYO, OSAKA = "Tokyo", "Osaka/Kyoto"


@pytest.fixture
def raw_config() -> dict:
    return tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))


@pytest.fixture
def config(raw_config) -> Config:
    return parse_config(raw_config)


def small_config(raw: dict, *, search: dict | None = None, **trip_overrides) -> Config:
    """One origin (LAX), both destinations, with trip/search settings overridden."""
    raw = copy.deepcopy(raw)
    raw["origins"] = [o for o in raw["origins"] if o["code"] == "LAX"]
    raw["trip"].update(trip_overrides)
    raw["search"].update(search or {})
    return parse_config(raw)


def obs(
    checked: date,
    day: date,
    price: int,
    *,
    days: int = 14,
    kind: str = "round_trip",
    destination: str = TOKYO,
    origin: str = "LAX",
    currency: str = "USD",
) -> Observation:
    """A round-trip fare (departing ``day``) or a one-way fare (flying on ``day``)."""
    if kind == "round_trip":
        return Observation(
            checked, origin, destination, days, day, day + timedelta(days=days), price, currency
        )
    return Observation(checked, origin, destination, 0, day, None, price, currency, kind=kind)
