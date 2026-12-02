"""Command line: ``python -m fare_tracker {run,plan,render,test-notify,demo}``."""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .analysis import build_report
from .config import Config, ConfigError, load_config
from .dashboard import write_dashboard
from .fmt import long_date, window_text
from .notify import Message, channels_from_env, send_all
from .plan import monthly_searches, plan_queries
from .run import run_daily
from .serpapi import SerpApiClient
from .store import load_details, load_observations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fare_tracker", description="Daily Google Flights fare tracker.")
    parser.add_argument(
        "--config", default="config.toml", help="path to config.toml (default: ./config.toml)"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="check prices, update the dashboard, send notifications")
    run.add_argument("--no-notify", action="store_true", help="skip notifications (still prints the summary)")
    run.add_argument("--today", type=date.fromisoformat, help=argparse.SUPPRESS)
    commands.add_parser("plan", help="show today's searches and the monthly search estimate")
    commands.add_parser("render", help="rebuild DASHBOARD.md and charts from saved data (no searches)")
    commands.add_parser("test-notify", help="send a test message to every configured channel")
    demo = commands.add_parser("demo", help="build a sample dashboard from simulated prices (no API key)")
    demo.add_argument("--out", default="demo", help="folder for the sample dashboard (default: ./demo)")
    demo.add_argument("--days", type=int, default=21, help="days of checks to simulate (default: 21)")
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config)
    except ConfigError as exc:
        print(f"Config problem: {exc}", file=sys.stderr)
        return 2
    root = Path(args.config).resolve().parent
    today = datetime.now(ZoneInfo(config.timezone)).date()

    if args.command == "run":
        return _run(config, root, args.today or today, notify=not args.no_notify)
    if args.command == "plan":
        return _plan(config, today)
    if args.command == "render":
        return _render(config, root, today)
    if args.command == "test-notify":
        return _test_notify()
    return _demo(config, Path(args.out), today, args.days)


def _run(config: Config, root: Path, today: date, *, notify: bool) -> int:
    api_key = os.environ.get("SERPAPI_API_KEY", "").strip()
    if not api_key:
        print(
            "SERPAPI_API_KEY is not set (add it as a repository secret or export it locally).",
            file=sys.stderr,
        )
        return 2
    channels = channels_from_env(os.environ) if notify else []
    result = run_daily(
        config,
        SerpApiClient(api_key),
        root=root,
        today=today,
        channels=channels,
        dashboard_url=_dashboard_url(),
        notify=notify,
    )
    print(f"\n{result.message.title}\n{result.message.body}\n")
    if notify and not channels:
        print("No notification channel configured: add the DISCORD_WEBHOOK_URL secret.")
    for failure in result.notify_failures:
        print(f"Notification failed: {failure}", file=sys.stderr)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(result.message.markdown + "\n")
    all_checks_failed = result.searches_used > 0 and result.prices_saved == 0 and bool(result.errors)
    return 1 if (all_checks_failed or result.notify_failures) else 0


def _plan(config: Config, today: date) -> int:
    queries = plan_queries(config, today)
    print(f"Today ({long_date(today)}): {len(queries)} calendar search{'es' if len(queries) != 1 else ''}")
    for query in queries:
        print(f"  {query.describe()} · {window_text(query.date_from, query.date_to)}")
    print(
        f"Everything ({config.searches_per_refresh} searches) is re-priced every {config.refresh_days} "
        f"day{'s' if config.refresh_days != 1 else ''}; round trips use the next trip length each time."
    )
    trip = config.trip
    whole_window = trip.depart_to + timedelta(days=trip.lengths[-1] - trip.horizon_days)
    if whole_window > today:
        print(
            f"Google prices flights up to {trip.horizon_days} days ahead, so later dates are added as they "
            f"come into range; the whole window is covered from {long_date(whole_window)}."
        )

    cap = config.daily_search_cap
    busiest = max(len(plan_queries(config, today + timedelta(days=i))) for i in range(31))
    lookups = config.details.max_lookups_per_run if config.details.lookup_on_alert else 0
    print(f"\nBudget: {config.searches_per_month} searches a month, so at most {cap} a day.")
    month = monthly_searches(config, today)
    print(f"Next 30 days: {month} calendar searches, plus flight lookups on alert days.")
    if busiest > cap:
        print(
            f"WARNING: these settings need {busiest} calendar searches a day but the budget allows {cap}, "
            "so some will be skipped. Lower search.searches_per_day or raise budget.searches_per_month."
        )
    elif busiest + lookups > cap:
        spare = cap - busiest
        print(
            f"Busiest day: {busiest} calendar searches, leaving {spare} for flight lookups on alerts "
            f"(capped at {cap} a day)."
        )
    else:
        print(
            f"Busiest day: {busiest} calendar + {lookups} flight lookups = {busiest + lookups}, within {cap}."
        )
    print("SerpApi plans: Free 250 searches/month · Starter $25 for 1,000 · Developer $75 for 5,000.")
    return 0


def _render(config: Config, root: Path, today: date) -> int:
    report = build_report(config, load_observations(root / "data"), today)
    details = {record.fare_key: record for record in load_details(root / "data")}
    path = write_dashboard(root, config, report, details)
    print(f"Wrote {path}")
    return 0


def _test_notify() -> int:
    channels = channels_from_env(os.environ)
    if not channels:
        print(
            "No channel configured. Set DISCORD_WEBHOOK_URL (or NTFY_TOPIC, or SMTP_HOST + EMAIL_TO).",
            file=sys.stderr,
        )
        return 2
    message = Message(
        title="Japan fare tracker: test message",
        body="If you can read this, notifications are working.",
        markdown="**Japan fare tracker:** test message. If you can read this, notifications are working.",
        urgent=False,
        url=_dashboard_url(),
    )
    failures = send_all(channels, message)
    for channel in channels:
        status = next((f for f in failures if f.startswith(f"{channel.name}:")), None)
        print(f"{channel.name}: {'FAILED ' + status if status else 'sent'}")
    return 1 if failures else 0


def _demo(config: Config, out: Path, today: date, days: int) -> int:
    from .demo import run_demo  # only needed for the demo

    out.mkdir(parents=True, exist_ok=True)
    result = run_demo(config, out, start=today, days=max(days, 1))
    print(f"Sample dashboard: {out / 'DASHBOARD.md'}\n\n{result.message.title}\n{result.message.body}")
    return 0


def _dashboard_url() -> str | None:
    """DASHBOARD_URL if set, else the dashboard's GitHub page when running in Actions."""
    explicit = os.environ.get("DASHBOARD_URL", "").strip()
    if explicit:
        return explicit
    server, repo = os.environ.get("GITHUB_SERVER_URL"), os.environ.get("GITHUB_REPOSITORY")
    branch = os.environ.get("GITHUB_REF_NAME") or "main"
    return f"{server}/{repo}/blob/{branch}/DASHBOARD.md" if server and repo else None


if __name__ == "__main__":
    sys.exit(main())
