from __future__ import annotations

import copy
from collections import Counter
from datetime import date, timedelta

import pytest

from fare_tracker.config import ConfigError, parse_config
from fare_tracker.plan import (
    chunks,
    departure_range,
    first_searchable_day,
    lengths_for,
    monthly_searches,
    plan_queries,
)

from .conftest import small_config


def test_default_config(config):
    assert [o.code for o in config.origins] == ["LAX", "JFK", "JAX", "BNE"]
    assert config.trip.lengths == (14, 15, 16, 17, 18)
    assert config.trip.lengths_per_day == 1
    assert config.refresh_days == 5 and config.freshness_days == 6
    assert config.destinations[0].arrival_id == "/m/03_3d"  # all of Japan in one search
    assert config.trip.horizon_days == 330
    assert {o.currency for o in config.origins} == {"USD"}
    assert [o.country for o in config.origins] == ["us", "us", "us", "au"]
    assert config.travel_class == 1 and config.stops == 0
    assert config.searches_per_month == 250 and config.daily_search_cap == 8


def test_budget_must_allow_a_search_a_day(raw_config):
    raw = copy.deepcopy(raw_config)
    raw["budget"]["searches_per_month"] = 30
    with pytest.raises(ConfigError, match="at least 31"):
        parse_config(raw)
    del raw["budget"]
    assert parse_config(raw).searches_per_month == 250


@pytest.mark.parametrize(
    ("section", "key", "value", "message"),
    [
        ("trip", "depart_to", date(2027, 9, 1), "on or before"),
        ("trip", "trip_lengths", [], "at least one"),
        ("trip", "trip_lengths", [14, 14], "Duplicate"),
        ("trip", "adults", True, "whole number"),
        ("trip", "cabin", "lie-flat", "trip.cabin"),
        ("trip", "max_stops", 5, "trip.max_stops"),
        ("alerts", "notify", "hourly", "alerts.notify"),
        ("schedule", "timezone", "Mars/Olympus", "time zone"),
    ],
)
def test_bad_values_are_explained(raw_config, section, key, value, message):
    raw = copy.deepcopy(raw_config)
    raw[section][key] = value
    with pytest.raises(ConfigError, match=message):
        parse_config(raw)


@pytest.mark.parametrize(
    ("value", "accepted", "message"),
    [
        ("/m/07dfk", "/m/07dfk", None),
        ("kix", "KIX", None),
        ("NRT,HND,KIX", None, "takes one destination"),
        ("Tokyo", None, "3-letter airport code"),
        ("", None, "needs an id"),
    ],
)
def test_destination_ids(raw_config, value, accepted, message):
    raw = copy.deepcopy(raw_config)
    raw["destinations"][0]["id"] = value
    if message:
        with pytest.raises(ConfigError, match=message):
            parse_config(raw)
    else:
        assert parse_config(raw).destinations[0].search_id == accepted


def test_duplicate_origin(raw_config):
    raw = copy.deepcopy(raw_config)
    raw["origins"].append({"code": "lax"})
    with pytest.raises(ConfigError, match="Duplicate origin code: LAX"):
        parse_config(raw)


def test_dates_given_as_strings_and_lengths_per_day_defaults_to_all(raw_config):
    raw = copy.deepcopy(raw_config)
    raw["trip"]["depart_from"] = "2027-10-01"
    del raw["trip"]["lengths_per_day"]
    config = parse_config(raw)
    assert config.trip.depart_from == date(2027, 10, 1)
    assert config.trip.lengths_per_day == 5 and config.refresh_days == 1


def test_rotation_prices_every_length_once_per_cycle(config):
    start = date(2026, 12, 1)
    seen = [lengths_for(config, start + timedelta(days=i)) for i in range(5)]
    assert all(len(day) == 1 for day in seen)
    assert sorted(n for day in seen for n in day) == [14, 15, 16, 17, 18]


def test_rotation_with_two_lengths_a_day(raw_config):
    config = small_config(raw_config, lengths_per_day=2)
    counts = Counter(n for i in range(5) for n in lengths_for(config, date(2026, 12, 1) + timedelta(days=i)))
    assert counts == {14: 2, 15: 2, 16: 2, 17: 2, 18: 2}


def test_departure_range_stays_inside_googles_horizon(raw_config):
    config = small_config(raw_config, return_by=date(2027, 11, 15))
    # Dec 1, 2026 + 330 days = Oct 27, 2027: the last 14-day trip leaves Oct 13.
    assert departure_range(config, 14, date(2026, 12, 1)) == (date(2027, 10, 1), date(2027, 10, 13))
    assert departure_range(config, 18, date(2026, 12, 1)) == (date(2027, 10, 1), date(2027, 10, 9))
    # Closer in, return_by and "not in the past" are what trim the range.
    assert departure_range(config, 14, date(2027, 10, 10)) == (date(2027, 10, 11), date(2027, 11, 1))
    assert departure_range(config, 14, date(2027, 11, 2)) is None


def test_first_searchable_day(config):
    # Nothing in range yet on Oct 1, 2026: Oct 1 + 14 days, minus 330, is Nov 19, 2026.
    assert first_searchable_day(config, date(2026, 10, 1)) == date(2026, 11, 19)
    assert plan_queries(config, date(2026, 10, 1)) == []
    assert first_searchable_day(config, date(2026, 12, 1)) is None  # already searchable
    assert first_searchable_day(config, date(2027, 12, 1)) is None  # window has passed


def test_chunks_split_long_ranges():
    parts = list(chunks(date(2027, 1, 1), date(2027, 4, 10)))
    assert parts[0] == (date(2027, 1, 1), date(2027, 3, 1))
    assert parts[-1][1] == date(2027, 4, 10)
    assert all((b - a).days < 60 for a, b in parts)


def test_default_plan_fits_the_free_tier(config):
    today = date(2026, 12, 1)
    queries = plan_queries(config, today)
    assert len(queries) == 4
    assert {q.origin.code for q in queries} == {"LAX", "JFK", "JAX", "BNE"}
    # Today's length is 15 days, so departures run Oct 1 – Oct 12 (returns by Oct 27).
    assert {q.trip_days for q in queries} == {15}
    assert all((q.date_from, q.date_to) == (date(2027, 10, 1), date(2027, 10, 12)) for q in queries)
    assert all(q.destination.arrival_id == "/m/03_3d" for q in queries)
    assert monthly_searches(config, today) == 120
