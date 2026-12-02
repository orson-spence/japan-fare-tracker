"""Write DASHBOARD.md and the SVG charts it embeds."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path

from . import charts
from .analysis import Alert, OriginView, Report, RouteView
from .config import Config
from .fmt import (
    date_span,
    duration_text,
    long_date,
    money,
    short_date,
    signed_money,
    sparkline,
    stops_text,
    window_text,
)
from .store import DetailRecord, FareKey, Observation

TREND_POINTS = 14
HISTORY_ROWS = 30


def write_dashboard(
    root: Path,
    config: Config,
    report: Report,
    details: Mapping[FareKey, DetailRecord],
    *,
    searches_used: int | None = None,
    month_used: int | None = None,
    searches_left: int | None = None,
    errors: Sequence[str] = (),
    notes: Sequence[str] = (),
    banner: str | None = None,
) -> Path:
    chart_dir = root / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    for view in report.origins:
        (chart_dir / f"{view.origin.code}-trend.svg").write_text(trend_chart(config, view), encoding="utf-8")
        (chart_dir / f"{view.origin.code}-dates.svg").write_text(dates_chart(config, view), encoding="utf-8")
    path = root / "DASHBOARD.md"
    markdown = render_markdown(
        config,
        report,
        details,
        searches_used=searches_used,
        month_used=month_used,
        searches_left=searches_left,
        errors=errors,
        notes=notes,
        banner=banner,
    )
    path.write_text(markdown, encoding="utf-8")
    return path


# --- charts -----------------------------------------------------------------------


def _window(config: Config) -> str:
    return window_text(config.trip.depart_from, config.trip.depart_to)


def _slot(config: Config, destination: str) -> int:
    names = [d.name for d in config.destinations]
    return names.index(destination) + 1


def trend_chart(config: Config, view: OriginView) -> str:
    currency = view.origin.currency
    single = len(view.routes) == 1
    series = []
    for route in view.routes:
        points = tuple(
            charts.Point(point.day, point.fare.price, _trend_note(point.day, point.fare, currency))
            for point in route.trend
        )
        latest = route.trend[-1].fare if route.trend else None
        label = None
        if latest is not None:
            label = (
                money(latest.price, currency)
                if single
                else f"{route.destination} {money(latest.price, currency)}"
            )
        series.append(charts.Series(route.destination, _slot(config, route.destination), points, label))
    return charts.line_chart(
        series,
        title=f"{view.origin.label}: cheapest round trip, by day checked",
        subtitle=f"{lengths_text(config)} departing {_window(config)} · {currency}",
        description=_trend_description(view),
        y_format=lambda value: money(value, currency),
        max_gap_days=max(7, config.freshness_days),
        empty_message="No fares on sale in this window yet",
    )


def _trend_note(day: date, fare: Observation, currency: str) -> str:
    note = (
        f"{short_date(day)}: best {money(fare.price, currency)} for "
        f"{date_span(fare.outbound_date, fare.return_date)} ({fare.trip_days} days)"
    )
    if fare.checked_on != day:
        note += f", priced {short_date(fare.checked_on)}"
    return note


def dates_chart(config: Config, view: OriginView) -> str:
    currency = view.origin.currency
    series, cheapest = [], None
    for route in view.routes:
        slot = _slot(config, route.destination)
        points = tuple(
            charts.Point(
                obs.outbound_date,
                obs.price,
                f"{date_span(obs.outbound_date, obs.return_date)} ({obs.trip_days} days): "
                f"{money(obs.price, currency)} · checked {short_date(obs.checked_on)}",
            )
            for obs in route.by_departure
        )
        series.append(charts.Series(route.destination, slot, points, end_dot=False))
        for obs in route.by_departure:
            if cheapest is None or (obs.price, obs.outbound_date) < (
                cheapest[0].price,
                cheapest[0].outbound_date,
            ):
                cheapest = (obs, slot)
    highlight = None
    if cheapest is not None:
        obs, slot = cheapest
        highlight = charts.Highlight(
            charts.Point(obs.outbound_date, obs.price),
            slot,
            f"Cheapest: {date_span(obs.outbound_date, obs.return_date)} · {money(obs.price, currency)}",
        )
    return charts.line_chart(
        series,
        title=f"{view.origin.label}: price by departure date",
        subtitle=f"Cheapest of {lengths_text(config)} for each date · {currency} · gaps = not on sale yet",
        description=_dates_description(view),
        y_format=lambda value: money(value, currency),
        x_domain=(config.trip.depart_from, config.trip.depart_to),
        max_gap_days=1,
        highlight=highlight,
        pad_low=0.3,  # room under the cheapest point for its label
        empty_message="No fares on sale in this window yet",
    )


def _trend_description(view: OriginView) -> str:
    if not view.trend:
        return f"No fares found yet from {view.origin.label}."
    first, last = view.trend[0], view.trend[-1]
    currency = view.origin.currency
    return (
        f"Cheapest fare from {view.origin.label} went from {money(first.fare.price, currency)} on "
        f"{short_date(first.day)} to {money(last.fare.price, currency)} on {short_date(last.day)}."
    )


def _dates_description(view: OriginView) -> str:
    fares = [obs for route in view.routes for obs in route.by_departure]
    if not fares:
        return f"No fares found yet from {view.origin.label}."
    best = min(fares, key=lambda o: o.price)
    return (
        f"{len(fares)} departure dates priced; cheapest is {date_span(best.outbound_date, best.return_date)} "
        f"at {money(best.price, view.origin.currency)}."
    )


# --- markdown -----------------------------------------------------------------------


def lengths_text(config: Config) -> str:
    lengths = sorted(config.trip.lengths)
    if len(lengths) == 1:
        return f"{lengths[0]}-day trips"
    if lengths == list(range(lengths[0], lengths[-1] + 1)):
        return f"{lengths[0]}–{lengths[-1]}-day trips"
    return f"{', '.join(map(str, lengths[:-1]))} and {lengths[-1]}-day trips"


def _destinations_text(config: Config) -> str:
    parts = []
    for destination in config.destinations:
        if destination.search_id.startswith("/"):
            parts.append(f"{destination.name} (any airport)")
        elif destination.name == destination.search_id:
            parts.append(destination.name)
        else:
            parts.append(f"{destination.name} ({destination.search_id})")
    return ", ".join(parts)


def _travelers_text(config: Config) -> str:
    base = config.trip.adults
    text = f"{base} adult{'s' if base != 1 else ''}"
    overrides = [f"{o.adults} from {o.code}" for o in config.origins if o.adults and o.adults != base]
    return f"{text} ({', '.join(overrides)})" if overrides else text


def _refresh_text(config: Config) -> str:
    if config.refresh_days == 1:
        return "Every trip length is re-priced daily."
    per_day = config.trip.lengths_per_day
    count = "one trip length is" if per_day == 1 else f"{per_day} trip lengths are"
    return (
        f"To stay inside the search budget, {count} priced per day, so each length is "
        f"re-priced every {config.refresh_days} days."
    )


def render_markdown(
    config: Config,
    report: Report,
    details: Mapping[FareKey, DetailRecord],
    *,
    searches_used: int | None = None,
    month_used: int | None = None,
    searches_left: int | None = None,
    errors: Sequence[str] = (),
    notes: Sequence[str] = (),
    banner: str | None = None,
) -> str:
    trip = config.trip
    cabin = trip.cabin.replace("_", " ")
    lines = ["# Japan fare tracker", ""]
    if banner:
        lines += [f"> {banner}", ""]
    lines += [
        f"Round-trip {cabin} fares for {_travelers_text(config)}: {lengths_text(config)} leaving "
        f"**{window_text(trip.depart_from, trip.depart_to)}**, to {_destinations_text(config)}. "
        f"Prices are Google Flights calendar fares (via SerpApi), checked every morning. "
        f"{_refresh_text(config)} Updated {long_date(report.today)}.",
        "",
        "| From | Best fare now | Dates | Since last check | Lowest seen | Trend |",
        "|---|---:|---|---|---:|---|",
    ]
    lines += [_summary_row(view, report.today) for view in report.origins]
    lines.append("")

    if report.alerts:
        lines += ["## Today's alerts", ""]
        lines += [f"- {alert_text(alert, details)}" for alert in report.alerts]
        lines.append("")

    for view in report.origins:
        code = view.origin.code
        lines += [
            f"## {view.origin.label}",
            "",
            f"![Cheapest fare from {view.origin.name} by day checked](charts/{code}-trend.svg)",
            "",
            f"![Price from {view.origin.name} by departure date](charts/{code}-dates.svg)",
            "",
        ]
        lines += _tables(config, view)

    footer = _footer(config, searches_used, month_used, searches_left, errors, notes)
    lines += ["---", "", footer, ""]
    return "\n".join(lines)


def _summary_row(view: OriginView, today: date) -> str:
    currency = view.origin.currency
    best = view.best
    if best is None:
        return f"| {view.origin.label} | — | No fares on sale in the window yet | — | — | |"
    dates = f"{date_span(best.outbound_date, best.return_date)} ({best.trip_days} days)"
    if best.checked_on != today:
        dates += f" · checked {short_date(best.checked_on)}"
    change = "first check" if view.change is None else signed_money(view.change, currency)
    lowest = view.lowest_seen
    lowest_text = money(lowest, currency) if lowest is not None else "—"
    if view.lowest_before is not None and best.price < view.lowest_before:
        lowest_text = f"**{lowest_text}** (new)"
    trend = sparkline([point.fare.price for point in view.trend[-TREND_POINTS:]])
    trend_cell = f"`{trend}`" if len(view.trend) > 1 else ""
    return (
        f"| {view.origin.label} | **{money(best.price, currency)}** | {dates} | {change} | "
        f"{lowest_text} | {trend_cell} |"
    )


def alert_text(alert: Alert, details: Mapping[FareKey, DetailRecord]) -> str:
    obs = alert.observation
    currency = alert.origin.currency
    text = (
        f"**{alert.origin.label}:** {money(obs.price, currency)} for "
        f"{date_span(obs.outbound_date, obs.return_date)} ({obs.trip_days} days). {alert.summary}."
    )
    record = details.get(obs.fare_key)
    if record is not None:
        text += f" {flight_text(record, currency)}"
    return text


def flight_text(record: DetailRecord, currency: str) -> str:
    """``ZIPAIR · nonstop · lands NRT · 11h 20m. Google rates this fare low (typical $700–$1,050).``"""
    flight = record.flight
    bits = [" + ".join(flight.airlines) or "Airline unknown", stops_text(flight.stops)]
    if flight.arrival_airport:
        bits.append(f"lands {flight.arrival_airport}")
    if flight.duration_min:
        bits.append(duration_text(flight.duration_min))
    text = " · ".join(bits) + "."
    if abs(flight.price - record.price) > max(10, record.price * 0.03):
        text += f" Live price {money(flight.price, currency)}."
    if flight.price_level:
        text += f" Google rates this fare {flight.price_level}"
        if flight.typical_low and flight.typical_high:
            text += f" (typical {money(flight.typical_low, currency)}–{money(flight.typical_high, currency)})"
        text += "."
    return text


def _tables(config: Config, view: OriginView) -> list[str]:
    currency = view.origin.currency
    lines = ["<details>", "<summary>Table view</summary>", ""]
    for route in view.routes:
        if len(view.routes) > 1:
            lines += [f"**{route.destination}**", ""]
        lines += _departure_table(config, route, currency)
        lines += _history_table(route, currency)
    if not any(route.series for route in view.routes):
        lines += ["No prices yet.", ""]
    lines += ["</details>", ""]
    return lines


def _departure_table(config: Config, route: RouteView, currency: str) -> list[str]:
    if not route.series:
        return []
    lengths = [s.trip_days for s in route.series]
    prices: dict[date, dict[int, int]] = {}
    for view in route.series:
        for obs in view.snapshot:
            prices.setdefault(obs.outbound_date, {})[view.trip_days] = obs.price
    cheapest = min((p for row in prices.values() for p in row.values()), default=None)
    checked = ", ".join(
        f"{s.trip_days}-day {short_date(s.latest.checked_on)}" for s in route.series if s.latest is not None
    )
    lines = [
        f"Price by departure date and trip length (last checked: {checked}).",
        "",
        "| Departs | " + " | ".join(f"{n} days" for n in lengths) + " |",
        "|---|" + "---:|" * len(lengths),
    ]
    for day in sorted(prices):
        cells = []
        for n in lengths:
            price = prices[day].get(n)
            text = money(price, currency) if price is not None else "—"
            cells.append(f"**{text}**" if price is not None and price == cheapest else text)
        lines.append(f"| {short_date(day)} | " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def _history_table(route: RouteView, currency: str) -> list[str]:
    if not route.trend:
        return []
    lines = [
        "Best fare by day checked.",
        "",
        "| Checked | Best fare | Trip | Priced on |",
        "|---|---:|---|---|",
    ]
    for point in reversed(route.trend[-HISTORY_ROWS:]):
        fare = point.fare
        lines.append(
            f"| {short_date(point.day)} | {money(fare.price, currency)} | "
            f"{date_span(fare.outbound_date, fare.return_date)} ({fare.trip_days} days) | "
            f"{short_date(fare.checked_on)} |"
        )
    lines.append("")
    return lines


def _footer(
    config: Config,
    searches_used: int | None,
    month_used: int | None,
    searches_left: int | None,
    errors: Sequence[str],
    notes: Sequence[str],
) -> str:
    bits = []
    if searches_used is not None:
        bits.append(f"Last run used {searches_used} search{'es' if searches_used != 1 else ''}")
    if month_used is not None:
        bits.append(
            f"{month_used} of the {config.searches_per_month}-search monthly budget used this month "
            f"(at most {config.daily_search_cap} a day)"
        )
    if searches_left is not None:
        bits.append(f"SerpApi reports {searches_left:,} left")
    text = " · ".join(bits) + "." if bits else ""
    if notes:
        text += "\n\n" + "\n".join(f"- {note}" for note in notes)
    if errors:
        text += "\n\n**Problems on the last run:**\n\n" + "\n".join(f"- {e}" for e in errors)
    return text.strip()
