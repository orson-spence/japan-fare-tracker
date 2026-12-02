"""Small formatting helpers shared by the dashboard and the notifications."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date

_SYMBOLS = {"USD": "$", "AUD": "A$", "CAD": "C$", "NZD": "NZ$", "EUR": "€", "GBP": "£", "JPY": "¥"}
_BARS = "▁▂▃▄▅▆▇█"


def money(amount: float, currency: str) -> str:
    """Format a fare as ``$1,234`` or ``A$1,310``; unknown currencies get a code suffix."""
    code = currency.upper()
    whole = f"{round(amount):,}"
    symbol = _SYMBOLS.get(code)
    return f"{symbol}{whole}" if symbol else f"{whole} {code}"


def signed_money(delta: float, currency: str) -> str:
    """``▼ $41`` for a drop, ``▲ $22`` for a rise, ``no change`` for zero."""
    if round(delta) == 0:
        return "no change"
    arrow = "▼" if delta < 0 else "▲"
    return f"{arrow} {money(abs(delta), currency)}"


def short_date(day: date) -> str:
    """``Oct 14`` (no zero padding, works on every OS)."""
    return f"{day:%b} {day.day}"


def long_date(day: date) -> str:
    """``Tue, Dec 1, 2026``."""
    return f"{day:%a}, {short_date(day)}, {day.year}"


def date_span(outbound: date, inbound: date | None) -> str:
    """``Oct 14 → 28`` within a month, ``Oct 28 → Nov 11`` across months."""
    if inbound is None:
        return short_date(outbound)
    if (inbound.year, inbound.month) == (outbound.year, outbound.month):
        return f"{short_date(outbound)} → {inbound.day}"
    return f"{short_date(outbound)} → {short_date(inbound)}"


def window_text(start: date, end: date) -> str:
    """``Oct 1 – Nov 15, 2027``."""
    if start.year == end.year:
        return f"{short_date(start)} – {short_date(end)}, {end.year}"
    return f"{short_date(start)}, {start.year} – {short_date(end)}, {end.year}"


def duration_text(minutes: int | None) -> str:
    """``11h 20m``."""
    if not minutes:
        return ""
    hours, mins = divmod(int(minutes), 60)
    return f"{hours}h {mins:02d}m" if hours else f"{mins}m"


def stops_text(stops: int) -> str:
    if stops <= 0:
        return "nonstop"
    return "1 stop" if stops == 1 else f"{stops} stops"


def sparkline(values: Sequence[float]) -> str:
    """Unicode sparkline. Lower fares draw lower bars, so a falling line means cheaper."""
    if not values:
        return ""
    low, high = min(values), max(values)
    if high == low:
        return _BARS[3] * len(values)
    scale = (len(_BARS) - 1) / (high - low)
    return "".join(_BARS[round((value - low) * scale)] for value in values)


def percent_change(old: float, new: float) -> float:
    """Percent change from ``old`` to ``new`` (negative means it got cheaper)."""
    return (new - old) / old * 100 if old else 0.0
