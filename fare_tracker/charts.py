"""Dependency-free SVG line charts.

Follows the dataviz mark specs: 2px lines, r=4 end dots with a 2px surface ring,
solid hairline grid, text in ink colors (never the series color), a legend only
when there are two or more series, and selective direct labels. The light and dark
palettes were checked with the palette validator; the SVG switches between them
with ``prefers-color-scheme`` so it suits GitHub's light and dark themes.

GitHub shows SVGs in Markdown as plain images, so the per-point tooltips (SVG
``<title>`` on a 20px hit target) only work when a chart is opened on its own.
The dashboard's table views carry every value either way.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from itertools import pairwise
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 720, 320
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"

LIGHT = {"surface": "#ffffff", "ink": "#191919", "ink2": "#666666", "grid": "#e7e7e7", "axis": "#c2c2c2"}
DARK = {"surface": "#191919", "ink": "#efefef", "ink2": "#9c9c9c", "grid": "#303030", "axis": "#474747"}
#: Categorical slots in fixed order (assigned per entity, never by rank).
SERIES_LIGHT = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
SERIES_DARK = ("#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263")
MAX_SERIES = len(SERIES_LIGHT)


@dataclass(frozen=True)
class Point:
    x: date
    y: float
    note: str = ""  # tooltip text


@dataclass(frozen=True)
class Series:
    name: str
    slot: int  # 1-based categorical slot
    points: tuple[Point, ...]  # sorted by x
    end_label: str | None = None
    end_dot: bool = True  # mark the latest value (time series); off when the last x isn't special


@dataclass(frozen=True)
class Highlight:
    point: Point
    slot: int
    label: str


def line_chart(
    series: Sequence[Series],
    *,
    title: str,
    subtitle: str,
    description: str,
    y_format: Callable[[float], str],
    x_domain: tuple[date, date] | None = None,
    max_gap_days: int = 1,
    highlight: Highlight | None = None,
    pad_low: float = 0.08,
    empty_message: str = "No data yet",
    width: int = WIDTH,
    height: int = HEIGHT,
) -> str:
    series = [s for s in series if 1 <= s.slot <= MAX_SERIES][:MAX_SERIES]
    legend = len(series) > 1
    left, right, bottom = 64, 112, 36
    top = 88 if legend else 68
    x0, x1, y0, y1 = left, width - right, top, height - bottom

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-labelledby="chart-title chart-desc">',
        f'<title id="chart-title">{escape(title)}</title>',
        f'<desc id="chart-desc">{escape(description)}</desc>',
        _style(),
        f'<rect class="surface" width="{width}" height="{height}" rx="10"/>',
        _text(20, 30, title, "title"),
        _text(20, 50, subtitle, "subtitle"),
    ]
    if legend:
        out.extend(_legend(series, x=20, y=72))

    points = [p for s in series for p in s.points]
    if not points:
        out.append(_text((x0 + x1) / 2, (y0 + y1) / 2, empty_message, "empty", anchor="middle"))
        out.append("</svg>")
        return "\n".join(out) + "\n"

    d_min, d_max = x_domain or (min(p.x for p in points), max(p.x for p in points))
    if d_max <= d_min:
        d_min, d_max = d_min - timedelta(days=1), d_max + timedelta(days=1)
    ticks = nice_ticks(min(p.y for p in points), max(p.y for p in points), pad_low=pad_low)
    v_min, v_max = ticks[0], ticks[-1]
    span_days = (d_max - d_min).days

    def sx(day: date) -> float:
        return x0 + (day - d_min).days / span_days * (x1 - x0)

    def sy(value: float) -> float:
        return y1 - (value - v_min) / (v_max - v_min) * (y1 - y0)

    for value in ticks:
        y = _crisp(sy(value))
        if value != v_min:
            out.append(f'<line class="grid" x1="{x0}" x2="{x1}" y1="{y}" y2="{y}"/>')
        out.append(_text(x0 - 10, sy(value), y_format(value), "tick", anchor="end", baseline="middle"))
    out.append(f'<line class="axis" x1="{x0}" x2="{x1}" y1="{_crisp(y1)}" y2="{_crisp(y1)}"/>')
    monthly, x_ticks = date_ticks(d_min, d_max)
    for day in x_ticks:
        out.append(_text(sx(day), y1 + 22, _date_label(day, monthly, d_min, d_max), "tick", anchor="middle"))

    for s in series:
        for segment in _segments(s.points, max_gap_days):
            if len(segment) == 1:
                p = segment[0]
                out.append(f'<circle class="f{s.slot}" cx="{sx(p.x):.1f}" cy="{sy(p.y):.1f}" r="3"/>')
            else:
                path = " ".join(
                    f"{'M' if i == 0 else 'L'}{sx(p.x):.1f},{sy(p.y):.1f}" for i, p in enumerate(segment)
                )
                out.append(f'<path class="line s{s.slot}" d="{path}"/>')

    labels = []
    for s in series:
        if not s.points or not s.end_dot:
            continue
        last = s.points[-1]
        out.append(_dot(sx(last.x), sy(last.y), s.slot))
        if s.end_label:
            labels.append((sy(last.y), sx(last.x) + 10, s.end_label))
    out.extend(_end_labels(labels, width))

    if highlight is not None:
        out.extend(_highlight(highlight, sx, sy, x0, x1, y0, y1))

    for s in series:
        for p in s.points:
            if p.note:
                out.append(
                    f'<circle class="hit" cx="{sx(p.x):.1f}" cy="{sy(p.y):.1f}" r="10">'
                    f"<title>{escape(p.note)}</title></circle>"
                )
    out.append("</svg>")
    return "\n".join(out) + "\n"


# --- scales and ticks ---------------------------------------------------------


def nice_ticks(
    low: float, high: float, target: int = 5, *, pad_low: float = 0.08, pad_high: float = 0.08
) -> list[float]:
    """Round ticks covering [low, high] plus headroom (a fraction of the range); never below zero."""
    if high < low:
        low, high = high, low
    spread = high - low if high > low else max(abs(high) * 0.1, 1.0)
    low, high = max(low - spread * pad_low, 0.0), high + spread * pad_high
    raw = (high - low) / target
    magnitude = 10 ** math.floor(math.log10(raw))
    step = next(m * magnitude for m in (1, 2, 2.5, 5, 10) if m * magnitude >= raw)
    start = math.floor(low / step) * step
    count = math.ceil((high - start) / step - 1e-9)
    return [start + i * step for i in range(count + 1)]


def date_ticks(start: date, end: date, max_ticks: int = 7) -> tuple[bool, list[date]]:
    """Evenly spaced day ticks, or first-of-month ticks for long ranges. Returns (monthly, ticks)."""
    span = (end - start).days
    for step in (1, 2, 7, 14):
        if span // step + 1 <= max_ticks:
            return False, [start + timedelta(days=i) for i in range(0, span + 1, step)]
    months = []
    cursor = date(start.year, start.month, 1)
    while cursor <= end:
        if cursor >= start:
            months.append(cursor)
        cursor = date(cursor.year + cursor.month // 12, cursor.month % 12 + 1, 1)
    stride = max(1, math.ceil(len(months) / max_ticks))
    return True, months[::stride]


def _date_label(day: date, monthly: bool, d_min: date, d_max: date) -> str:
    if not monthly:
        return f"{day:%b} {day.day}"
    if day.month == 1 and d_min.year != d_max.year:
        return f"{day:%b} {day.year}"
    return f"{day:%b}"


def _segments(points: Sequence[Point], max_gap_days: int) -> Iterator[list[Point]]:
    """Split a line where data is missing for longer than ``max_gap_days``."""
    segment: list[Point] = []
    for point in points:
        if segment and (point.x - segment[-1].x).days > max_gap_days:
            yield segment
            segment = []
        segment.append(point)
    if segment:
        yield segment


# --- marks and labels -----------------------------------------------------------


def _style() -> str:
    def palette(colors: dict[str, str], series: Sequence[str]) -> str:
        rules = [
            f".surface{{fill:{colors['surface']}}}",
            f".title,.label{{fill:{colors['ink']}}}",
            f".subtitle,.tick,.legend,.empty{{fill:{colors['ink2']}}}",
            f".label{{stroke:{colors['surface']}}}",
            f".grid{{stroke:{colors['grid']}}}",
            f".axis{{stroke:{colors['axis']}}}",
            f".dot{{stroke:{colors['surface']}}}",
        ]
        rules += [f".s{i}{{stroke:{c}}}.f{i}{{fill:{c}}}" for i, c in enumerate(series, 1)]
        return "".join(rules)

    base = (
        f"text{{font-family:{FONT}}}"
        ".title{font-size:15px;font-weight:600}"
        ".subtitle,.legend{font-size:12px}"
        ".tick{font-size:11px;font-variant-numeric:tabular-nums}"
        ".empty{font-size:13px}"
        ".label{font-size:12px;font-weight:600;stroke-width:4px;stroke-linejoin:round;paint-order:stroke}"
        ".grid,.axis{stroke-width:1}"
        ".line{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}"
        ".dot{stroke-width:2}"
        ".hit{fill:transparent}"
    )
    return (
        f"<style>{base}{palette(LIGHT, SERIES_LIGHT)}"
        f"@media (prefers-color-scheme: dark){{{palette(DARK, SERIES_DARK)}}}</style>"
    )


def _text(
    x: float, y: float, text: str, cls: str, *, anchor: str = "start", baseline: str | None = None
) -> str:
    attrs = f'x="{x:.1f}" y="{y:.1f}" class="{cls}"'
    if anchor != "start":
        attrs += f' text-anchor="{anchor}"'
    if baseline:
        attrs += f' dominant-baseline="{baseline}"'
    return f"<text {attrs}>{escape(text)}</text>"


def _dot(x: float, y: float, slot: int) -> str:
    return f'<circle class="dot f{slot}" cx="{x:.1f}" cy="{y:.1f}" r="4"/>'


def _crisp(value: float) -> str:
    """Snap hairlines to the pixel grid so 1px lines stay sharp."""
    return f"{math.floor(value) + 0.5:.1f}"


def _text_width(text: str, size: float = 12) -> float:
    return len(text) * size * 0.58


def _legend(series: Sequence[Series], *, x: float, y: float) -> list[str]:
    items = []
    for s in series:
        items.append(f'<path class="line s{s.slot}" d="M{x:.1f},{y:.1f} h16"/>')
        items.append(_text(x + 22, y, s.name, "legend", baseline="middle"))
        x += 22 + _text_width(s.name) + 20
    return items


def _end_labels(labels: list[tuple[float, float, str]], width: int) -> list[str]:
    """Direct labels at line ends. If any two would collide, drop them all (the legend still names
    every series) rather than nudging labels away from their lines."""
    labels = sorted(labels)
    if any(b[0] - a[0] < 16 for a, b in pairwise(labels)):
        return []
    return [
        _text(x, y, text, "label", baseline="middle")
        for y, x, text in labels
        if x + _text_width(text) <= width - 6
    ]


def _highlight(highlight: Highlight, sx, sy, x0: float, x1: float, y0: float, y1: float) -> list[str]:
    """Dot plus label for one point. The label goes under the point when there's room (nothing is
    drawn below a minimum, so it can't sit on the line), otherwise above it."""
    px, py = sx(highlight.point.x), sy(highlight.point.y)
    width = _text_width(highlight.label)
    if px - width / 2 < x0:
        anchor, tx = "start", max(px - 8, x0)
    elif px + width / 2 > x1:
        anchor, tx = "end", min(px + 8, x1)
    else:
        anchor, tx = "middle", px
    ty = py + 22 if py + 22 <= y1 - 6 else max(py - 14, y0 + 12)
    return [_dot(px, py, highlight.slot), _text(tx, ty, highlight.label, "label", anchor=anchor)]
