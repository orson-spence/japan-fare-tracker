from __future__ import annotations

import copy
from collections import Counter
from datetime import date, timedelta

import pytest

from fare_tracker.config import ConfigError, parse_config
from fare_tracker.plan import (
    all_jobs,
    chunks,
    date_range,
    first_searchable_day,
    jobs_for,
    monthly_searches,
    plan_queries,
    round_trip_length,
)

from .conftest import small_config

DEC1 = date(2026, 12, 1)


def test_default_config(config):
    assert [o.code for o in config.origins] == ["LAX", "JFK", "MIA", "DJT", "BNE"]
    assert [(d.name, d.search_id) for d in config.destinations] == [
        ("Tokyo", "/m/07dfk"),
        ("Osaka/Kyoto", "KIX"),
    ]
    assert config.trip.lengths == (14, 15, 16, 17, 18) and config.trip.horizon_days == 330
    assert config.search.kinds == ("round_trip", "outbound", "return")
    assert config.searches_per_refresh == 30 and config.search.searches_per_day == 8
    assert config.refresh_days == 4 and config.freshness_days == 5
    assert config.searches_per_month == 250 and config.daily_search_cap == 8
    assert {o.currency for o in config.origins} == {"USD"}
    assert [o.country for o in config.origins] == ["us", "us", "us", "us", "au"]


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
        ("search", "searches_per_day", 0, "search.searches_per_day"),
        ("search", "one_ways", "yes", "true or false"),
        ("alerts", "summary_day", "someday", "alerts.summary_day"),
        ("schedule", "timezone", "Mars/Olympus", "time zone"),
    ],
)
def test_bad_values_are_explained(raw_config, section, key, value, message):
    raw = copy.deepcopy(raw_config)
    raw[section][key] = value
    with pytest.raises(ConfigError, match=message):
        parse_config(raw)


def test_something_has_to_be_searched(raw_config):
    raw = copy.deepcopy(raw_config)
    raw["search"].update(round_trips=False, one_ways=False)
    with pytest.raises(ConfigError, match="can't both be false"):
        parse_config(raw)


@pytest.mark.parametrize(
    ("value", "accepted", "message"),
    [
        ("/m/03_3d", "/m/03_3d", None),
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


def test_every_search_runs_once_per_refresh(config):
    days = [DEC1 + timedelta(days=i) for i in range(config.refresh_days)]
    seen = Counter(job for day in days for job in jobs_for(config, day))
    assert set(seen) == set(all_jobs(config)) and set(seen.values()) == {1}


def test_round_trips_rotate_through_the_lengths(config):
    lengths = {round_trip_length(config, DEC1 + timedelta(days=i * config.refresh_days)) for i in range(5)}
    assert lengths == {14, 15, 16, 17, 18}


def test_date_ranges_stay_inside_googles_horizon(raw_config):
    config = small_config(raw_config)
    # Dec 1, 2026 + 330 days = Oct 27, 2027.
    assert date_range(config, "round_trip", 14, DEC1) == (date(2027, 10, 1), date(2027, 10, 13))
    assert date_range(config, "outbound", 0, DEC1) == (date(2027, 10, 1), date(2027, 10, 27))
    assert date_range(config, "return", 0, DEC1) == (date(2027, 10, 15), date(2027, 10, 27))
    # Once everything is in range, the window itself is the limit: returns run to Nov 15 + 18 days.
    assert date_range(config, "return", 0, date(2027, 2, 1)) == (date(2027, 10, 15), date(2027, 12, 3))
    trimmed = small_config(raw_config, return_by=date(2027, 11, 15))
    assert date_range(trimmed, "return", 0, date(2027, 2, 1)) == (date(2027, 10, 15), date(2027, 11, 15))
    assert date_range(trimmed, "outbound", 0, date(2027, 2, 1)) == (date(2027, 10, 1), date(2027, 11, 1))
    assert date_range(config, "outbound", 0, date(2027, 11, 20)) is None


def test_first_searchable_day(raw_config, config):
    # One-way flights out come into range first: Oct 1, 2027 minus 330 days is Nov 5, 2026.
    assert first_searchable_day(config, date(2026, 10, 1)) == date(2026, 11, 5)
    assert plan_queries(config, date(2026, 10, 1)) == []
    round_trips_only = small_config(raw_config, search={"one_ways": False})
    assert first_searchable_day(round_trips_only, date(2026, 10, 1)) == date(2026, 11, 19)
    assert first_searchable_day(config, DEC1) is None
    assert first_searchable_day(config, date(2027, 12, 1)) is None  # window has passed


def test_queries_point_the_right_way(config):
    queries = [q for i in range(config.refresh_days) for q in plan_queries(config, DEC1 + timedelta(days=i))]
    by_kind = {q.kind: q for q in queries if q.origin.code == "LAX" and q.destination.name == "Tokyo"}
    assert (by_kind["outbound"].departure_id, by_kind["outbound"].arrival_id) == ("LAX", "/m/07dfk")
    assert (by_kind["return"].departure_id, by_kind["return"].arrival_id) == ("/m/07dfk", "LAX")
    assert by_kind["round_trip"].trip_days in config.trip.lengths and by_kind["outbound"].trip_days == 0


def test_default_plan_fits_the_free_tier(config):
    # 30 searches over 4 days: three days of 8 and one of 6.
    assert sorted(len(plan_queries(config, DEC1 + timedelta(days=i))) for i in range(4)) == [6, 8, 8, 8]
    assert monthly_searches(config, DEC1) == 224


def test_chunks_split_long_ranges():
    parts = list(chunks(date(2027, 1, 1), date(2027, 4, 10)))
    assert parts[0] == (date(2027, 1, 1), date(2027, 3, 1))
    assert parts[-1][1] == date(2027, 4, 10)
    assert all((b - a).days < 60 for a, b in parts)
