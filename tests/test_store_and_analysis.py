from __future__ import annotations

import copy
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

from .conftest import OSAKA, TOKYO, obs, small_config

D1 = date(2026, 12, 1)
OCT1 = date(2027, 10, 1)


def day(n: int) -> date:
    return D1 + timedelta(days=n)


def oct_(n: int) -> date:
    return date(2027, 10, n)


# --- storage ------------------------------------------------------------------


def test_observations_round_trip_and_same_day_rerun_replaces(tmp_path):
    first = [
        obs(D1, OCT1, 900),
        obs(D1, OCT1, 410, kind="outbound"),
        obs(D1, oct_(15), 420, kind="return", destination=OSAKA),
    ]
    save_observations(tmp_path, first)
    assert sorted((o.kind, o.price) for o in load_observations(tmp_path)) == [
        ("outbound", 410),
        ("return", 420),
        ("round_trip", 900),
    ]
    save_observations(tmp_path, [obs(D1, OCT1, 850)])  # re-run of the round-trip series only
    assert sorted(o.price for o in load_observations(tmp_path)) == [410, 420, 850]
    path = tmp_path / "calendar" / "2026-12-01.csv"
    assert stat.S_IMODE(path.stat().st_mode) == 0o644


def test_rows_from_before_the_kind_column_are_round_trips(tmp_path):
    folder = tmp_path / "calendar"
    folder.mkdir()
    (folder / "2026-12-01.csv").write_text(
        "checked_on,origin,destination,trip_days,outbound_date,return_date,price,currency,low_price\n"
        "2026-12-01,LAX,Japan,15,2027-10-01,2027-10-16,749,USD,1\n"
    )
    (loaded,) = load_observations(tmp_path)
    assert loaded.kind == "round_trip" and loaded.price == 749


def test_details_and_run_log(tmp_path):
    flight = FlightDetails(400, ("ZIPAIR",), 0, 700, "NRT", None, "low", 380, 520)
    record = DetailRecord.for_fare(D1, obs(D1, OCT1, 410, kind="outbound"), flight)
    save_detail(tmp_path, record)
    save_detail(tmp_path, record)  # same fare, same day: no duplicate
    assert load_details(tmp_path) == [record]
    assert record.fare_key == obs(D1, OCT1, 410, kind="outbound").fare_key

    for _ in range(2):
        append_run(
            tmp_path,
            D1,
            searches_used=8,
            searches_left=None,
            errors=["x"],
            finished_at=datetime(2026, 12, 1, 14, 30, tzinfo=UTC),
        )
    lines = (tmp_path / "runs.csv").read_text().splitlines()
    assert lines[0].startswith("checked_on") and len(lines) == 3


# --- combining fares into itineraries -------------------------------------------


def test_into_one_city_and_home_from_another_beats_a_pricier_round_trip(raw_config):
    config = small_config(raw_config)
    data = [
        obs(day(0), OCT1, 900, days=14),  # Tokyo round trip
        obs(day(0), OCT1, 400, kind="outbound"),  # LAX → Tokyo
        obs(day(0), oct_(15), 420, kind="return", destination=OSAKA),  # Osaka → LAX, 14 days later
        obs(day(0), oct_(15), 520, kind="return"),  # Tokyo → LAX
    ]
    view = build_report(config, data, day(0)).origins[0]
    best = view.best
    assert (best.price, best.into, best.out_of, best.trip_days) == (820, TOKYO, OSAKA, 14)
    assert best.route == "into Tokyo, home from Osaka/Kyoto" and not best.one_ticket
    assert view.options.by_route[(TOKYO, TOKYO)].price == 900  # round trip beats $400 + $520
    assert view.options.by_route[(TOKYO, TOKYO)].one_ticket


def test_a_cheaper_round_trip_wins_and_returns_must_match_a_trip_length(raw_config):
    config = small_config(raw_config)
    data = [
        obs(day(0), OCT1, 790, days=15),
        obs(day(0), OCT1, 400, kind="outbound"),
        obs(day(0), oct_(21), 300, kind="return"),  # 20 days later: not a 14–18-day trip
    ]
    best = build_report(config, data, day(0)).origins[0].best
    assert best.one_ticket and best.price == 790 and best.route == "Tokyo round trip"


def test_one_way_legs_combine_across_check_days_while_fresh(raw_config):
    config = small_config(raw_config)  # fresh for 4 days
    data = [obs(day(0), OCT1, 400, kind="outbound"), obs(day(1), oct_(16), 380, kind="return")]
    view = build_report(config, data, day(1)).origins[0]
    assert view.best.price == 780 and view.best.first_checked == day(0)
    assert [point.day for point in view.trend] == [day(1)]  # nothing to pair with on day 0
    assert build_report(config, data, day(4)).origins[0].best is None  # day-0 leg has gone stale


def test_out_of_scope_prices_are_ignored(raw_config):
    config = small_config(raw_config)
    data = [
        obs(day(0), date(2027, 9, 30), 500),  # before the window
        obs(day(0), OCT1, 600, currency="AUD"),  # currency changed in config since
        obs(day(0), OCT1, 650, destination="Japan"),  # destination no longer tracked
        obs(day(0), OCT1, 700, days=21),  # trip length no longer tracked
        obs(day(0), date(2027, 12, 20), 100, kind="return"),  # return after the last possible trip
        obs(day(0), OCT1, 900),
    ]
    assert build_report(config, data, day(0)).origins[0].best.price == 900


# --- alerts -----------------------------------------------------------------------


def _round_trips_to_tokyo(raw_config):
    """LAX to Tokyo, round trips only: one search is a full cycle, so every day is complete."""
    raw = copy.deepcopy(raw_config)
    raw["destinations"] = [d for d in raw["destinations"] if d["name"] == TOKYO]
    return small_config(raw, search={"one_ways": False})


def _alerts(config, data, today):
    return build_report(config, data, today).alerts


def test_alert_only_on_a_new_all_time_low(raw_config):
    config = _round_trips_to_tokyo(raw_config)
    data = [obs(day(0), OCT1, 900)]
    assert _alerts(config, data, day(0)) == ()  # nothing to compare with yet
    assert _alerts(config, [*data, obs(day(1), OCT1, 900)], day(1)) == ()  # matching isn't new
    data.append(obs(day(1), OCT1, 899))
    (alert,) = _alerts(config, data, day(1))  # any amount lower counts
    assert alert.reasons == ("lowest fare seen yet",) and alert.itinerary.price == 899
    data.append(obs(day(2), OCT1, 899))
    assert _alerts(config, data, day(2)) == ()  # staying at the low doesn't repeat
    data += [obs(day(3), OCT1, 950), obs(day(4), OCT1, 899)]
    assert _alerts(config, data, day(4)) == ()  # back down to the low isn't a new low
    data.append(obs(day(5), OCT1, 880))
    assert len(_alerts(config, data, day(5))) == 1


def _full_cycle(checked):
    """Every kind of fare to both cities, priced on one day; the best trip is the $900 round trip."""
    fares = []
    for city, round_trip in ((TOKYO, 900), (OSAKA, 1000)):
        fares += [
            obs(checked, OCT1, round_trip, destination=city),
            obs(checked, OCT1, 600, kind="outbound", destination=city),
            obs(checked, oct_(15), 600, kind="return", destination=city),
        ]
    return fares


def test_no_alerts_until_a_full_cycle_and_partial_days_dont_set_the_low(raw_config):
    config = small_config(raw_config)  # 2 cities x 3 kinds of fare
    partial = [obs(day(0), OCT1, 800)]  # only Tokyo round trips priced: not a full comparison
    data = [*partial, *_full_cycle(day(3))]
    assert _alerts(config, data, day(3)) == ()  # first full day: nothing to compare with
    cheaper = [o if o.price != 900 else obs(day(4), OCT1, 890) for o in _full_cycle(day(4))]
    (alert,) = _alerts(config, [*data, *cheaper], day(4))  # beats $900; the partial $800 doesn't count
    assert alert.itinerary.price == 890
    # Once the cycle's prices go stale (4 days), a day with only some kinds re-priced is partial again.
    late = [*data, obs(day(8), OCT1, 700)]
    assert build_report(config, late, day(8)).origins[0].best.price == 700
    assert _alerts(config, late, day(8)) == ()


def test_no_alert_for_an_itinerary_not_priced_today(raw_config):
    config = small_config(raw_config)
    data = [obs(day(0), OCT1, 900), obs(day(1), OCT1, 700, days=15), obs(day(2), oct_(2), 950)]
    report = build_report(config, data, day(2))
    assert report.origins[0].best.price == 700  # carried forward from day 1
    assert report.alerts == ()


def test_a_new_low_on_dates_that_just_went_on_sale_counts(raw_config):
    config = _round_trips_to_tokyo(raw_config)
    second = oct_(2)
    history = [o for i in range(3) for o in (obs(day(i), OCT1, 900 + i), obs(day(i), second, 910 + i))]
    new_date = [*history, obs(day(3), OCT1, 904), obs(day(3), second, 914), obs(day(3), oct_(3), 800)]
    (alert,) = _alerts(config, new_date, day(3))
    assert alert.itinerary.depart == oct_(3)


def test_a_new_kind_of_fare_arriving_is_not_a_price_drop(raw_config):
    # Day 1: two one-ways make the best trip ($915). Day 2: round trips are priced for the first
    # time and come in cheaper ($826). The best fare improved, but no trip got cheaper.
    config = small_config(raw_config)
    data = [
        obs(day(0), OCT1, 455, kind="outbound"),
        obs(day(1), oct_(16), 460, kind="return"),
        obs(day(2), OCT1, 826, days=15),
    ]
    report = build_report(config, data, day(2))
    assert report.origins[0].best.one_ticket and report.origins[0].change == 826 - 915
    assert report.alerts == ()
