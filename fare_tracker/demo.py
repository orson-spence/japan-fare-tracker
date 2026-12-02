"""Simulated prices for previewing the dashboard (``python -m fare_tracker demo``) and for tests.

Nothing here touches the network. The fake fares are deterministic: the same day,
route and trip length always produce the same price.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

from .config import Config
from .run import RunResult, run_daily
from .serpapi import CalendarPrice, CalendarResult, FlightDetails

_BASE = {"LAX": 880, "JFK": 1090, "JAX": 1220, "BNE": 1480}
#: Google prices trips up to ~331 days out; a calendar search reaching past that returns nothing.
HORIZON_DAYS = 331
NO_RESULTS = "Google Flights Calendar hasn't returned any results for this query."
_AIRLINES = {
    "LAX": (("ZIPAIR",), 0, "NRT", 700),
    "JFK": (("Japan Airlines",), 0, "HND", 840),
    "JAX": (("Delta",), 1, "HND", 1035),
    "BNE": (("Qantas",), 0, "HND", 590),
}


class FakeClient:
    """Stands in for ``SerpApiClient`` with plausible, repeatable prices."""

    def __init__(self, start: date, *, searches: int = 250, seed: int = 7) -> None:
        self.start = start
        self.today = start
        self.left = searches
        self.seed = seed
        self.calls: list[str] = []

    def searches_left(self) -> int | None:
        return self.left

    def price(self, origin: str, outbound: date, trip_days: int) -> int:
        elapsed = (self.today - self.start).days
        weekday = {1: 0.94, 2: 0.94, 5: 1.06, 6: 1.06}.get(outbound.weekday(), 1.0)
        season = 1.05 - 0.10 * min(max((outbound - date(outbound.year, 10, 1)).days, 0), 45) / 45
        length = 1 + (trip_days - 14) * 0.006
        drift = 1 - 0.002 * elapsed
        sale = 0.88 if origin in {"LAX", "BNE"} and 9 <= elapsed <= 12 else 1.0
        noise = random.Random(f"{self.seed}|{origin}|{outbound}|{trip_days}|{self.today}").uniform(
            -0.03, 0.03
        )
        return round(_BASE.get(origin, 1000) * weekday * season * length * drift * sale * (1 + noise))

    def calendar(
        self,
        *,
        departure_id: str,
        arrival_id: str,
        date_from: date,
        date_to: date,
        trip_days: int,
        **_: object,
    ) -> CalendarResult:
        """Behaves like the real calendar: one destination only, nothing past the horizon."""
        self.left -= 1
        self.calls.append(f"calendar {departure_id} {trip_days}d")
        horizon = self.today + timedelta(days=HORIZON_DAYS)
        if "," in arrival_id or date_to + timedelta(days=trip_days) > horizon:
            return CalendarResult([], NO_RESULTS)
        prices = []
        day = date_from
        while day <= date_to:
            prices.append(
                CalendarPrice(day, day + timedelta(days=trip_days), self.price(departure_id, day, trip_days))
            )
            day += timedelta(days=1)
        lowest = min((p.price for p in prices), default=0)
        priced = [
            CalendarPrice(p.outbound_date, p.return_date, p.price, p.price <= lowest * 1.05) for p in prices
        ]
        return CalendarResult(priced)

    def flights(
        self, *, departure_id: str, outbound_date: date, return_date: date, **_: object
    ) -> FlightDetails | None:
        self.left -= 1
        self.calls.append(f"flights {departure_id} {outbound_date}")
        airlines, stops, airport, minutes = _AIRLINES.get(departure_id, (("Example Air",), 1, "NRT", 900))
        trip_days = (return_date - outbound_date).days
        price = self.price(departure_id, outbound_date, trip_days)
        base = _BASE.get(departure_id, 1000)
        return FlightDetails(
            price,
            airlines,
            stops,
            minutes,
            airport,
            f"{outbound_date} 11:35",
            "low",
            round(base * 0.85),
            round(base * 1.2),
        )


def run_demo(
    config: Config, root: Path, *, start: date, days: int, log: Callable[[str], None] = print
) -> RunResult:
    """Simulate ``days`` daily runs from ``start`` into ``root`` and return the last one."""
    client = FakeClient(start)
    result = None
    for offset in range(days):
        client.today = start + timedelta(days=offset)
        result = run_daily(
            config,
            client,
            root=root,
            today=client.today,
            notify=False,
            banner="**Demo:** simulated prices, not real fares.",
            log=lambda _: None,
        )
    assert result is not None
    log(f"Simulated {days} days of checks ({len(client.calls)} fake searches).")
    return result
