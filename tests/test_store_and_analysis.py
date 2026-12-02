from __future__ import annotations

import stat
from datetime import UTC, date, datetime, timedelta

from fare_tracker.analysis import build_report
from fare_tracker.serpapi import FlightDetails
from fare_tracker.store import (
    DetailRecord,
    append_run,
    load_details,
    load_observations,
    save_detail,
    save_observations,
)

from .conftest import obs, small_config

D1 = date(2026, 12, 1)
OCT = date(2027, 10, 1)


def day(n: int) -> date:
    return D1 + timedelta(days=n)


# --- storage ------------------------------------------------------------------


def test_observations_round_trip_and_same_day_rerun_replaces(tmp_path):
    first = [obs(D1, OCT, 900), obs(D1, OCT + timedelta(days=1), 880), obs(D1, OCT, 910, days=15)]
    save_observations(tmp_path, first)
    assert sorted(o.price for o in load_observations(tmp_path)) == [880, 900, 910]

    save_observations(tmp_path, [obs(D1, OCT, 850)])  # re-run of the 14-day series only
    prices = sorted((o.trip_days, o.price) for o in load_observations(tmp_path))
    assert prices == [(14, 850), (15, 910)]

    path = tmp_path / "calendar" / "2026-12-01.csv"
    assert stat.S_IMODE(path.stat().st_mode) == 0o644


def test_details_and_run_log(tmp_path):
    flight = FlightDetails(640, ("ZIPAIR",), 0, 700, "NRT", None, "low", 700, 1050)
    record = DetailRecord(D1, "LAX", "Japan", 14, OCT, OCT + timedelta(days=14), 650, "USD", flight)
    save_detail(tmp_path, record)
    save_detail(tmp_path, record)  # same fare, same day: no duplicate
    assert load_details(tmp_path) == [record]

    for _ in range(2):
        append_run(
            tmp_path,
            D1,
            searches_used=4,
            searches_left=None,
            errors=["x"],
            finished_at=datetime(2026, 12, 1, 14, 30, tzinfo=UTC),
        )
    lines = (tmp_path / "runs.csv").read_text().splitlines()
    assert lines[0].startswith("checked_on") and len(lines) == 3


# --- analysis -------------------------------------------------------------------


def test_best_previous_lowest_and_carry_forward(raw_config):
    config = small_config(raw_config, trip_lengths=[14, 15], lengths_per_day=1)  # freshness: 3 days
    data = [
        obs(day(0), OCT, 900, days=14),
        obs(day(1), OCT, 870, days=15),
        obs(day(2), OCT, 880, days=14),
        obs(day(3), OCT, 860, days=15),
    ]
    report = build_report(config, data, day(3))
    view = report.origins[0]
    assert [p.day for p in view.trend] == [day(0), day(1), day(2), day(3)]
    # Day 2's best is the 15-day fare carried forward from day 1 (cheaper than day 2's 14-day check).
    assert view.trend[2].fare.price == 870 and view.trend[2].fare.checked_on == day(1)
    assert view.best.price == 860 and view.previous_best.price == 870
    assert view.change == -10 and view.lowest_before == 870 and view.lowest_seen == 860


def test_stale_prices_drop_out(raw_config):
    config = small_config(raw_config, trip_lengths=[14], lengths_per_day=1)  # freshness: 2 days
    report = build_report(config, [obs(day(0), OCT, 900)], day(5))
    assert report.origins[0].best is None
    assert report.origins[0].routes[0].by_departure == ()


def test_out_of_scope_prices_are_ignored(raw_config):
    config = small_config(raw_config, trip_lengths=[14])
    data = [
        obs(day(0), date(2027, 9, 30), 500),  # before the window
        obs(day(0), OCT, 600, currency="AUD"),  # currency changed in config since
        obs(day(0), OCT, 700, days=21),  # trip length no longer tracked
        obs(day(0), OCT, 900),
    ]
    assert build_report(config, data, day(0)).origins[0].best.price == 900


def test_new_low_alert_needs_history(raw_config):
    config = small_config(raw_config, trip_lengths=[14])
    history = [obs(day(i), OCT, 900 - i) for i in range(3)]
    assert build_report(config, history, day(2)).alerts == ()  # only 2 earlier days

    # $8 under the old low (under 1%) isn't worth a ping; 3% under is.
    assert build_report(config, [*history, obs(day(3), OCT, 890)], day(3)).alerts == ()
    report = build_report(config, [*history, obs(day(3), OCT, 870)], day(3))
    (alert,) = report.alerts
    assert alert.reasons == ("lowest fare seen yet",)


def test_drop_and_target_alerts(raw_config):
    raw = dict(raw_config)
    raw["origins"] = [{**raw_config["origins"][0], "target": 800}]
    config = small_config(raw, trip_lengths=[14])
    data = [obs(day(0), OCT, 900), obs(day(1), OCT, 790)]
    (alert,) = build_report(config, data, day(1)).alerts
    assert alert.reasons == ("down 12% since the last check", "at or under your $800 target")

    # Still under target the next day but not cheaper: no repeat alert.
    data.append(obs(day(2), OCT, 795))
    assert build_report(config, data, day(2)).alerts == ()


def test_no_alert_for_a_fare_that_was_not_checked_today(raw_config):
    config = small_config(raw_config, trip_lengths=[14, 15], lengths_per_day=1)
    data = [obs(day(0), OCT, 900, days=14), obs(day(1), OCT, 700, days=15), obs(day(2), OCT, 950, days=14)]
    report = build_report(config, data, day(2))
    assert report.origins[0].best.price == 700  # carried forward from day 1
    assert report.alerts == ()


def test_by_departure_takes_the_cheapest_length_per_date(raw_config):
    config = small_config(raw_config, trip_lengths=[14, 15])
    data = [
        obs(day(0), OCT, 900, days=14),
        obs(day(0), OCT + timedelta(days=1), 850, days=14),
        obs(day(0), OCT, 880, days=15),
        obs(day(0), OCT + timedelta(days=1), 860, days=15),
    ]
    route = build_report(config, data, day(0)).origins[0].routes[0]
    assert [(o.outbound_date.day, o.price, o.trip_days) for o in route.by_departure] == [
        (1, 880, 15),
        (2, 850, 14),
    ]


def test_a_cheaper_date_that_just_went_on_sale_is_not_called_a_price_drop(raw_config):
    config = small_config(raw_config, trip_lengths=[14])
    second = OCT + timedelta(days=1)
    history = [o for i in range(3) for o in (obs(day(i), OCT, 900 + i), obs(day(i), second, 910 + i))]

    new_date = [
        *history,
        obs(day(3), OCT, 904),
        obs(day(3), second, 914),
        obs(day(3), OCT + timedelta(days=2), 800),
    ]
    (alert,) = build_report(config, new_date, day(3)).alerts
    assert alert.reasons == ("lowest fare seen yet, on a date that just went on sale",)

    real_drop = [*history, obs(day(3), OCT, 800), obs(day(3), second, 914)]
    (alert,) = build_report(config, real_drop, day(3)).alerts
    assert alert.reasons == ("lowest fare seen yet", "down 11% since the last check")
