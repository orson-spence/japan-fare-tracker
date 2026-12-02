"""Write DASHBOARD.md and the SVG charts it embeds."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path

from . import charts
from .analysis import Alert, Itinerary, OriginView, Report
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


# --- text helpers ---------------------------------------------------------------


def lengths_text(config: Config) -> str:
    lengths = list(config.trip.lengths)
    if len(lengths) == 1:
        return f"{lengths[0]}-day trips"
    if lengths == list(range(lengths[0], lengths[-1] + 1)):
        return f"{lengths[0]}–{lengths[-1]}-day trips"
    return f"{', '.join(map(str, lengths[:-1]))} and {lengths[-1]}-day trips"


def trip_text(itinerary: Itinerary) -> str:
    """``Oct 7 → 22 (15 days)``."""
    return f"{date_span(itinerary.depart, itinerary.back)} ({itinerary.trip_days} days)"


def legs_text(itinerary: Itinerary) -> str:
    """For two one-way tickets: ``$410 out Oct 7 + $402 home Oct 22``."""
    if itinerary.one_ticket:
        return "one round-trip ticket"
    out_leg, home_leg = itinerary.legs
    return (
        f"{money(out_leg.price, itinerary.currency)} out {short_date(out_leg.outbound_date)} + "
        f"{money(home_leg.price, itinerary.currency)} home {short_date(home_leg.outbound_date)}"
    )


def _window(config: Config) -> str:
    return window_text(config.trip.depart_from, config.trip.depart_to)


def _destinations_text(config: Config) -> str:
    names = [d.name for d in config.destinations]
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} or {names[-1]}"


def _travelers_text(config: Config) -> str:
    base = config.trip.adults
    text = f"{base} adult{'s' if base != 1 else ''}"
    overrides = [f"{o.adults} from {o.code}" for o in config.origins if o.adults and o.adults != base]
    return f"{text} ({', '.join(overrides)})" if overrides else text


def _searches_text(config: Config) -> str:
    kinds = config.search.kinds
    parts = []
    if "round_trip" in kinds:
        parts.append("round trips")
    if "outbound" in kinds:
        parts.append("one-way flights out and home, so a trip can land in one city and leave from another")
    refresh = (
        "daily"
        if config.refresh_days == 1
        else f"every {config.refresh_days} days ({config.search.searches_per_day} searches a day)"
    )
    return f"It prices {' and '.join(parts)}. Each fare is re-priced {refresh}."


# --- charts -----------------------------------------------------------------------


def trend_chart(config: Config, view: OriginView) -> str:
    currency = view.origin.currency
    points = tuple(
        charts.Point(point.day, point.fare.price, _trend_note(point.day, point.fare)) for point in view.trend
    )
    label = money(view.trend[-1].fare.price, currency) if view.trend else None
    return charts.line_chart(
        [charts.Series("Best fare", 1, points, label)],
        title=f"{view.origin.label}: cheapest way to go, by day checked",
        subtitle=f"{lengths_text(config)} departing {_window(config)} · any route · {currency}",
        description=_trend_description(view),
        y_format=lambda value: money(value, currency),
        max_gap_days=max(7, config.freshness_days),
        empty_message="No complete trips priced yet",
    )


def _trend_note(day: date, fare: Itinerary) -> str:
    note = f"{short_date(day)}: {money(fare.price, fare.currency)}, {fare.route}, {trip_text(fare)}"
    if fare.first_checked != day:
        note += f" (priced {short_date(fare.first_checked)})"
    return note


def dates_chart(config: Config, view: OriginView) -> str:
    currency = view.origin.currency
    fares = view.options.by_departure
    points = tuple(
        charts.Point(f.depart, f.price, f"{trip_text(f)}: {money(f.price, currency)}, {f.route}")
        for f in fares
    )
    highlight = None
    if fares:
        cheapest = min(fares, key=Itinerary.sort_key)
        highlight = charts.Highlight(
            charts.Point(cheapest.depart, cheapest.price),
            1,
            f"Cheapest: {date_span(cheapest.depart, cheapest.back)} · {money(cheapest.price, currency)}",
        )
    return charts.line_chart(
        [charts.Series("Best fare", 1, points, end_dot=False)],
        title=f"{view.origin.label}: price by departure date",
        subtitle=f"Cheapest route and trip length for each date · {currency} · gaps = not on sale yet",
        description=_dates_description(view),
        y_format=lambda value: money(value, currency),
        x_domain=(config.trip.depart_from, config.trip.depart_to),
        max_gap_days=1,
        highlight=highlight,
        pad_low=0.3,  # room under the cheapest point for its label
        empty_message="No complete trips priced yet",
    )


def _trend_description(view: OriginView) -> str:
    if not view.trend:
        return f"No fares found yet from {view.origin.label}."
    first, last = view.trend[0], view.trend[-1]
    currency = view.origin.currency
    return (
        f"Cheapest way to go from {view.origin.label} went from {money(first.fare.price, currency)} on "
        f"{short_date(first.day)} to {money(last.fare.price, currency)} on {short_date(last.day)}."
    )


def _dates_description(view: OriginView) -> str:
    fares = view.options.by_departure
    if not fares:
        return f"No fares found yet from {view.origin.label}."
    best = min(fares, key=Itinerary.sort_key)
    return (
        f"{len(fares)} departure dates priced; cheapest is {trip_text(best)} at "
        f"{money(best.price, view.origin.currency)}, {best.route}."
    )


# --- markdown -----------------------------------------------------------------------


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
    cabin = config.trip.cabin.replace("_", " ")
    lines = ["# Japan fare tracker", ""]
    if banner:
        lines += [f"> {banner}", ""]
    lines += [
        f"Cheapest {cabin} fares for {_travelers_text(config)}: {lengths_text(config)} leaving "
        f"**{_window(config)}**, to {_destinations_text(config)}. {_searches_text(config)} "
        f"Prices are from Google Flights (via SerpApi). Updated {long_date(report.today)}.",
        "",
        "| From | Best fare now | Route | Dates | Since last check | Lowest seen | Trend |",
        "|---|---:|---|---|---|---:|---|",
    ]
    lines += [_summary_row(report, view) for view in report.origins]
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
        lines += _route_table(config, view)
        lines += _tables(config, view, report.today)

    footer = _footer(config, searches_used, month_used, searches_left, errors, notes)
    lines += ["---", "", footer, ""]
    return "\n".join(lines)


def _summary_row(report: Report, view: OriginView) -> str:
    currency = view.origin.currency
    best = view.best
    today = report.today
    if best is None:
        return f"| {view.origin.label} | — | | {report.waiting_text(view).capitalize()} | — | — | |"
    dates = trip_text(best)
    if best.first_checked != today:
        dates += f" · priced {short_date(best.first_checked)}"
    change = "first check" if view.change is None else signed_money(view.change, currency)
    lowest = view.lowest_seen
    lowest_text = money(lowest, currency) if lowest is not None else "—"
    if view.lowest_before is not None and best.price < view.lowest_before:
        lowest_text = f"**{lowest_text}** (new)"
    trend = sparkline([point.fare.price for point in view.trend[-TREND_POINTS:]])
    trend_cell = f"`{trend}`" if len(view.trend) > 1 else ""
    return (
        f"| {view.origin.label} | **{money(best.price, currency)}** | {best.route} | {dates} | {change} | "
        f"{lowest_text} | {trend_cell} |"
    )


def alert_text(alert: Alert, details: Mapping[FareKey, DetailRecord]) -> str:
    fare = alert.itinerary
    text = (
        f"**{alert.origin.label}:** {money(fare.price, fare.currency)} for {trip_text(fare)}, {fare.route} "
        f"({legs_text(fare)}). {alert.summary}."
    )
    for leg in fare.legs:
        record = details.get(leg.fare_key)
        if record is not None:
            prefix = "" if fare.one_ticket else ("Out: " if leg.kind == "outbound" else "Home: ")
            text += f" {prefix}{flight_text(record, fare.currency)}"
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


def _route_order(config: Config) -> list[tuple[str, str]]:
    cities = [d.name for d in config.destinations]
    same = [(city, city) for city in cities]
    return same + [(a, b) for a in cities for b in cities if a != b]


def _route_table(config: Config, view: OriginView) -> list[str]:
    routes = view.options.by_route
    if not routes:
        return []
    currency = view.origin.currency
    lines = ["**Cheapest by route**", "", "| Route | Best fare | Dates | Tickets |", "|---|---:|---|---|"]
    for into, out_of in _route_order(config):
        fare = routes.get((into, out_of))
        label = f"Round trip, {into}" if into == out_of else f"Into {into}, home from {out_of}"
        if fare is None:
            lines.append(f"| {label} | — | not priced yet | |")
            continue
        lines.append(f"| {label} | {money(fare.price, currency)} | {trip_text(fare)} | {legs_text(fare)} |")
    lines.append("")
    return lines


def _tables(config: Config, view: OriginView, today: date) -> list[str]:
    currency = view.origin.currency
    lines = ["<details>", "<summary>Table view</summary>", ""]
    fares = view.options.by_departure
    if fares:
        lines += [
            "Cheapest way to go for each departure date.",
            "",
            "| Departs | Best fare | Back | Route |",
            "|---|---:|---|---|",
        ]
        for fare in fares:
            back = f"{short_date(fare.back)} ({fare.trip_days} days)"
            lines.append(
                f"| {short_date(fare.depart)} | {money(fare.price, currency)} | {back} | {fare.route} |"
            )
        lines.append("")
    lines += _one_way_table(config, view, today)
    if view.trend:
        lines += [
            "Best fare by day checked.",
            "",
            "| Checked | Best fare | Route | Dates | Priced on |",
            "|---|---:|---|---|---|",
        ]
        for point in reversed(view.trend[-HISTORY_ROWS:]):
            fare = point.fare
            cells = [
                short_date(point.day),
                money(fare.price, currency),
                fare.route,
                trip_text(fare),
                short_date(fare.first_checked),
            ]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    if not fares and not view.trend:
        lines += ["No prices yet.", ""]
    lines += ["</details>", ""]
    return lines


def _one_way_table(config: Config, view: OriginView, today: date) -> list[str]:
    """One-way prices by date, out to and home from each city (latest fresh check)."""
    columns: list[tuple[str, dict[date, Observation]]] = []
    for kind, label in (("outbound", "To {}"), ("return", "Home from {}")):
        for destination in config.destinations:
            series = next(
                (s for s in view.series if s.kind == kind and s.destination == destination.name), None
            )
            prices = series.prices_as_of(today, config.freshness_days) if series else ()
            if prices:
                columns.append((label.format(destination.name), {o.outbound_date: o for o in prices}))
    if not columns:
        return []
    currency = view.origin.currency
    days = sorted({day for _, prices in columns for day in prices})
    lines = [
        "One-way prices by flight date.",
        "",
        "| Date | " + " | ".join(name for name, _ in columns) + " |",
        "|---|" + "---:|" * len(columns),
    ]
    for day in days:
        cells = [money(prices[day].price, currency) if day in prices else "—" for _, prices in columns]
        lines.append(f"| {short_date(day)} | " + " | ".join(cells) + " |")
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
