"""Charts, dashboard, notifications and full simulated runs."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from datetime import date, timedelta

import pytest

from fare_tracker import __main__ as cli
from fare_tracker.charts import Highlight, Point, Series, date_ticks, line_chart, nice_ticks
from fare_tracker.demo import FakeClient, run_demo
from fare_tracker.notify import DiscordChannel, Message, NtfyChannel, channels_from_env, send_all
from fare_tracker.run import run_daily
from fare_tracker.serpapi import SerpApiError
from fare_tracker.store import load_observations

SVG = "{http://www.w3.org/2000/svg}"
START = date(2026, 12, 1)
FULL_DAY = date(2026, 12, 2)  # a day with a full 8 searches (one day in each 4-day refresh has 6)


def money(value: float) -> str:
    return f"${value:,.0f}"


def chart(series, **kwargs) -> ET.Element:
    svg = line_chart(series, title="T", subtitle="S", description="D", y_format=money, **kwargs)
    return ET.fromstring(svg)


def pts(*values, start=START):
    return tuple(Point(start + timedelta(days=i), v, f"note {i}") for i, v in enumerate(values))


# --- charts ----------------------------------------------------------------------


def test_chart_is_valid_svg_with_accessible_text():
    root = chart([Series("Japan", 1, pts(900, 880, 860), end_label="$860")])
    assert root.find(f"{SVG}title").text == "T" and root.find(f"{SVG}desc").text == "D"
    assert len(root.findall(f"{SVG}path")) == 1
    texts = [t.text for t in root.iter(f"{SVG}text")]
    assert "$860" in texts and not any(t == "Japan" for t in texts)  # single series: no legend
    assert len([c for c in root.iter(f"{SVG}circle") if c.get("class") == "hit"]) == 3


def test_legend_for_two_series_and_colliding_end_labels_are_dropped():
    root = chart(
        [
            Series("Tokyo", 1, pts(900, 880), end_label="Tokyo $880"),
            Series("Osaka", 2, pts(905, 881), end_label="Osaka $881"),
        ]
    )
    texts = [t.text for t in root.iter(f"{SVG}text")]
    assert "Tokyo" in texts and "Osaka" in texts
    assert "Tokyo $880" not in texts  # 1px apart: legend carries identity instead


def test_gaps_split_lines_and_single_points_draw_dots():
    points = (Point(START, 900), Point(START + timedelta(days=1), 890), Point(START + timedelta(days=5), 870))
    root = chart([Series("Japan", 1, points, end_dot=False)], max_gap_days=1)
    assert len(root.findall(f"{SVG}path")) == 1
    assert any(c.get("r") == "3" for c in root.iter(f"{SVG}circle"))


def test_empty_chart_and_highlight_below_minimum():
    root = chart([Series("Japan", 1, ())], empty_message="Nothing yet")
    assert "Nothing yet" in [t.text for t in root.iter(f"{SVG}text")]

    low = Point(START + timedelta(days=1), 700)
    root = chart(
        [Series("Japan", 1, pts(900, 700, 950))], highlight=Highlight(low, 1, "Cheapest"), pad_low=0.3
    )
    label = next(t for t in root.iter(f"{SVG}text") if t.text == "Cheapest")
    dot = [c for c in root.iter(f"{SVG}circle") if c.get("r") == "4"][-1]
    assert float(label.get("y")) > float(dot.get("cy"))


def test_ticks():
    ticks = nice_ticks(712, 1180)
    assert ticks[0] <= 712 and ticks[-1] >= 1180 and ticks == sorted(ticks) and ticks[0] >= 0
    assert nice_ticks(5, 5)[0] >= 0
    monthly, days = date_ticks(date(2027, 10, 1), date(2027, 11, 15))
    assert not monthly and len(days) <= 7
    monthly, months = date_ticks(date(2026, 12, 1), date(2027, 10, 1))
    assert monthly and all(d.day == 1 for d in months) and len(months) <= 7


# --- notifications --------------------------------------------------------------------


def message(**kwargs) -> Message:
    defaults = dict(
        title="Japan fares",
        body="LAX $612",
        markdown="**LAX** $612" + "x" * 3000,
        urgent=True,
        url="https://x",
    )
    return Message(**{**defaults, **kwargs})


def test_ntfy_and_discord_payloads():
    sent = []
    NtfyChannel("topic-1", token="tok", post=lambda *a: sent.append(a)).send(message())
    url, body, headers = sent[0]
    payload = json.loads(body)
    assert url == "https://ntfy.sh" and headers["Authorization"] == "Bearer tok"
    assert payload["topic"] == "topic-1" and payload["priority"] == 4 and payload["click"] == "https://x"

    discord = DiscordChannel("https://discord.com/api/webhooks/123/abc", post=lambda *a: sent.append(a))
    discord.send(message())
    payload = json.loads(sent[1][1])
    assert len(payload["content"]) <= 2000 and payload["allowed_mentions"] == {"parse": []}
    assert payload["flags"] == 4  # alert: no link previews, normal notification
    discord.send(message(urgent=False))
    assert json.loads(sent[2][1])["flags"] == 4 | 4096  # daily summary posts silently


def test_channels_from_env_skips_empty_secrets():
    env = {
        "NTFY_TOPIC": "  ",
        "DISCORD_WEBHOOK_URL": "",
        "SMTP_HOST": "smtp.example.com",
        "EMAIL_TO": "a@x.com, b@x.com",
        "SMTP_USERNAME": "me@x.com",
        "SMTP_PORT": "",
    }
    (email,) = channels_from_env(env)
    assert email.name == "email" and email.port == 587 and email.recipients == ("a@x.com", "b@x.com")
    assert email.sender == "me@x.com"


def test_send_all_reports_failures_without_raising():
    def boom(*_):
        raise OSError("down")

    good = []
    failures = send_all(
        [NtfyChannel("t", post=boom), NtfyChannel("t2", post=lambda *a: good.append(a))], message()
    )
    assert failures == ["ntfy: OSError: down"] and len(good) == 1


# --- full runs -------------------------------------------------------------------------


def test_demo_run_writes_everything(config, tmp_path):
    result = run_demo(config, tmp_path, start=START, days=8, log=lambda _: None)
    assert len(list((tmp_path / "data" / "calendar").glob("*.csv"))) == 8
    assert (tmp_path / "data" / "runs.csv").read_text().count("\n") == 9
    for code in ("LAX", "JFK", "MIA", "DJT", "BNE"):
        for kind in ("trend", "dates"):
            ET.fromstring((tmp_path / "charts" / f"{code}-{kind}.svg").read_text())
    dashboard = (tmp_path / "DASHBOARD.md").read_text()
    assert "| Los Angeles (LAX) | **$" in dashboard and "charts/BNE-dates.svg" in dashboard
    assert "Into Tokyo, home from Osaka/Kyoto" in dashboard and "One-way prices by flight date" in dashboard
    assert result.message.title.startswith("Japan fares")
    assert all(view.best is not None for view in result.report.origins)


class Recorder:
    name = "rec"

    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


def test_summary_posts_on_monday_and_a_same_day_rerun_spends_nothing(config, tmp_path):
    monday = date(2026, 12, 7)
    client = FakeClient(monday)
    channel = Recorder()
    first = run_daily(config, client, root=tmp_path, today=monday, channels=[channel], log=lambda _: None)
    count = len(load_observations(tmp_path / "data"))
    again = run_daily(config, client, root=tmp_path, today=monday, channels=[channel], log=lambda _: None)
    assert first.searches_used == 8 and again.searches_used == 0  # the day's 8 are already spent
    assert len(load_observations(tmp_path / "data")) == count
    assert len(channel.messages) == 2 and again.notified
    assert channel.messages[0].title == "Japan fares, weekly summary Dec 7"
    assert not channel.messages[0].urgent  # the summary posts silently


def test_first_days_say_prices_are_still_being_collected(config, tmp_path):
    # Day one prices only the one-way flights out, so there's no complete trip yet.
    result = run_daily(config, FakeClient(START), root=tmp_path, today=START, log=lambda _: None)
    assert all(view.best is None for view in result.report.origins)
    assert "LAX: still collecting prices (a full comparison takes up to 4 days)" in result.message.body
    assert "Still collecting prices" in (tmp_path / "DASHBOARD.md").read_text()


def test_other_days_stay_quiet_without_alerts(raw_config, tmp_path):
    from fare_tracker.config import parse_config

    channel = Recorder()
    result = run_daily(
        parse_config(raw_config),
        FakeClient(START),  # a Tuesday
        root=tmp_path,
        today=START,
        channels=[channel],
        log=lambda _: None,
    )
    assert channel.messages == [] and not result.notified
    assert "LAX:" in result.message.body  # the job log still gets the summary


def test_alert_posts_start_with_the_alert_lines():
    from fare_tracker.analysis import Alert, Itinerary, Report
    from fare_tracker.config import Origin
    from fare_tracker.notify import build_message

    from .conftest import obs

    fares = [(Origin("LAX", "Los Angeles"), 729), (Origin("BNE", "Brisbane"), 812)]
    alerts = tuple(
        Alert(o, Itinerary(
            o.code, "USD", date(2027, 10, 19), date(2027, 11, 6), p, "Tokyo", "Tokyo",
            (obs(START, date(2027, 10, 19), p, days=18, origin=o.code),),
        ), ("lowest fare seen yet",))
        for o, p in fares
    )
    report = Report(START, (), alerts, 0)
    alone = build_message(report, {}, [], None, summary=False)
    assert alone.urgent and alone.title == "Japan fares: LAX $729, lowest fare seen yet (+1 more)"
    assert alone.markdown.startswith("🔔 **Los Angeles (LAX):** $729")
    assert alone.markdown.count("🔔") == 2
    monday = build_message(report, {}, [], None, summary=True, weekly=True)
    assert monday.markdown.startswith("**Japan fares, weekly summary Dec 1**")


def test_daily_summary_setting(raw_config, tmp_path):
    from fare_tracker.config import parse_config

    raw = {**raw_config, "alerts": {"summary_day": "daily"}}
    channel = Recorder()
    run_daily(parse_config(raw), FakeClient(START), root=tmp_path, today=START, channels=[channel], log=lambda _: None)
    assert len(channel.messages) == 1 and channel.messages[0].title == "Japan fares, Tue Dec 1"


def test_budget_guard_and_errors(config, tmp_path):
    client = FakeClient(FULL_DAY, searches=2)
    result = run_daily(config, client, root=tmp_path, today=FULL_DAY, log=lambda _: None)
    assert result.searches_used == 2
    assert any("Out of SerpApi searches; skipped 6" in e for e in result.errors)

    class Broken(FakeClient):
        def calendar(self, **kwargs):
            raise SerpApiError("google_flights_calendar: Invalid API key.")

    result = run_daily(config, Broken(FULL_DAY), root=tmp_path / "b", today=FULL_DAY, log=lambda _: None)
    assert result.prices_saved == 0 and len(result.errors) == 8
    assert result.message.title == "Japan fares: today's check failed"


def test_a_month_of_runs_stays_within_the_search_budget(config, tmp_path):
    client = FakeClient(FULL_DAY, searches=10_000)  # only the tracker's own budget can stop it
    per_day = []
    for offset in range(31):
        client.today = FULL_DAY + timedelta(days=offset)
        result = run_daily(config, client, root=tmp_path, today=client.today, log=lambda _: None)
        per_day.append(result.searches_used)
    assert max(per_day) <= config.daily_search_cap == 8
    assert sum(per_day) <= config.searches_per_month
    assert sorted(set(per_day)) == [6, 8]  # 30 searches a refresh: three days of 8, one of 6


def test_daily_cap_covers_manual_reruns(raw_config, tmp_path):
    from fare_tracker.config import parse_config

    raw = {**raw_config, "budget": {"searches_per_month": 124}}  # 4 a day
    config = parse_config(raw)
    client = FakeClient(FULL_DAY, searches=10_000)
    first = run_daily(config, client, root=tmp_path, today=FULL_DAY, log=lambda _: None)
    again = run_daily(config, client, root=tmp_path, today=FULL_DAY, log=lambda _: None)
    assert first.searches_used == 4 and "skipped 4" in first.notes[-1]
    assert again.searches_used == 0 and again.errors == []
    assert "Daily search limit reached" in again.notes[0] and "skipped 8" in again.notes[0]
    tomorrow = run_daily(config, client, root=tmp_path, today=FULL_DAY + timedelta(days=1), log=lambda _: None)
    assert tomorrow.searches_used == 4


def test_cli_plan_and_missing_key(capsys, monkeypatch):
    config_path = str(cli.Path(__file__).resolve().parents[1] / "config.toml")
    assert cli.main(["--config", config_path, "plan"]) == 0
    out = capsys.readouterr().out
    assert "Budget: 250 searches a month, so at most 8 a day." in out
    assert "Busiest day: 8 calendar searches, leaving 0 for flight lookups" in out
    assert "Everything (30 searches) is re-priced every 4 days" in out
    monkeypatch.delenv("SERPAPI_API_KEY", raising=False)
    assert cli.main(["--config", config_path, "run"]) == 2


def test_discord_rejects_something_that_is_not_a_webhook_url():
    with pytest.raises(ValueError, match="should start with https://discord.com/api/webhooks/"):
        DiscordChannel("MTIzNDU2.not-a-url", post=lambda *a: None).send(message())
    failures = send_all([DiscordChannel("oops", post=lambda *a: None)], message())
    assert failures and "isn't a Discord webhook URL" in failures[0]


def test_searches_reaching_past_googles_horizon_are_trimmed(raw_config, tmp_path):
    from fare_tracker.config import parse_config

    # The first real run asked for departures through Nov 15 and Google returned nothing.
    # With the horizon setting, every search ends inside Google's range and gets prices.
    result = run_daily(
        parse_config(raw_config), FakeClient(FULL_DAY), root=tmp_path, today=FULL_DAY, log=lambda _: None
    )
    assert result.prices_saved > 0 and result.notes == []

    # Too generous a horizon reproduces the original failure, and the run now says why.
    raw = {**raw_config, "trip": {**raw_config["trip"], "horizon_days": 400}}
    result = run_daily(
        parse_config(raw), FakeClient(FULL_DAY), root=tmp_path / "x", today=FULL_DAY, log=lambda _: None
    )
    assert result.prices_saved == 0 and len(result.notes) == 8
    assert "no prices returned (Google Flights Calendar hasn't returned any results" in result.notes[0]
    assert "hasn't returned any results" in result.message.body


def test_before_the_window_is_in_range_no_searches_are_spent(config, tmp_path):
    early = date(2026, 10, 1)
    client = FakeClient(early)
    result = run_daily(config, client, root=tmp_path, today=early, log=lambda _: None)
    assert result.searches_used == 0 and client.calls == []
    assert "first flights in your window come into range on Thu, Nov 5, 2026" in result.notes[0]
