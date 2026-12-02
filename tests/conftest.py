from __future__ import annotations

import copy
import tomllib
from datetime import date
from pathlib import Path

import pytest

from fare_tracker.config import Config, parse_config
from fare_tracker.store import Observation

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def raw_config() -> dict:
    return tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))


@pytest.fixture
def config(raw_config) -> Config:
    return parse_config(raw_config)


def small_config(raw: dict, **trip_overrides) -> Config:
    """One origin (LAX, USD), one destination, with trip settings overridden."""
    raw = copy.deepcopy(raw)
    raw["origins"] = [o for o in raw["origins"] if o["code"] == "LAX"]
    raw["trip"].update(trip_overrides)
    return parse_config(raw)


def obs(
    checked: date,
    outbound: date,
    price: int,
    *,
    days: int = 14,
    origin: str = "LAX",
    destination: str = "Japan",
    currency: str = "USD",
) -> Observation:
    from datetime import timedelta

    return Observation(
        checked, origin, destination, days, outbound, outbound + timedelta(days=days), price, currency
    )
