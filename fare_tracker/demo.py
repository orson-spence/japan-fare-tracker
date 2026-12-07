"""Simulated prices for previewing the dashboard (``python -m fare_tracker demo``) and for tests.

Nothing here touches the network. The fake fares are deterministic: the same day, route and
dates always produce the same price. Like the real calendar, a search takes one destination,
returns nothing if it reaches past Google's ~331-day horizon, and prices round trips (with a
trip length) or one-way flights (without one), including flights home from a city in Japan.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

from .config import Config
from .run import RunResult, run_daily
from .serpapi import CalendarPrice, CalendarResult, FlightDetails

#: Typical round-trip fare in USD from each home airport (made up, roughly realistic).
_BASE = {"LAX": 880, "JFK": 1090, "MIA": 1220, "DJT": 1250, "BNE": 980}
HORIZON_DAYS = 331
NO_RESULTS = "Google Flights Calendar hasn't returned any results for this query."
_AIRLINES = {
    "LAX": (("ZIPAIR",), 0, 700),
    "JFK": (("Japan Airlines",), 0, 840),
    "DJT": (("Delta",), 1, 1060),
    "MIA": (("American",), 1, 1035),
    "BNE": (("Qantas",), 0, 590),
}


def _is_japan(place: str) -> bool:
    return place.startswith("/") or place in {"KIX", "NRT", "HND", "ITM"}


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

    def _factor(self, home: str, city: str, day: date, salt: str) -> float:
        elapsed = (self.today - self.start).days
        weekday = {1: 0.94, 2: 0.94, 5: 1.06, 6: 1.06}.get(day.weekday(), 1.0)
        season = 1.05 - 0.10 * min(max((day - date(day.year, 10, 1)).days, 0), 60) / 60
        city_factor = 1.06 if city == "KIX" else 1.0
        drift = 1 - 0.002 * elapsed
        sale = 0.88 if home in {"LAX", "BNE"} and 9 <= elapsed <= 12 else 1.0
        noise = random.Random(f"{self.seed}|{home}|{city}|{day}|{salt}|{self.today}").uniform(-0.04, 0.04)
        return weekday * season * city_factor * drift * sale * (1 + noise)

    def round_trip_price(self, home: str, city: str, depart: date, trip_days: int) -> int:
        length = 1 + (trip_days - 14) * 0.006
        return round(_BASE.get(home, 1000) * length * self._factor(home, city, depart, f"rt{trip_days}"))

    def one_way_price(self, home: str, city: str, day: date, direction: str) -> int:
        return round(_BASE.get(home, 1000) * 0.55 * self._factor(home, city, day, direction))

    def calendar(
        self,
        *,
        departure_id: str,
        arrival_id: str,
        date_from: date,
        date_to: date,
        trip_days: int | None,
        **_: object,
    ) -> CalendarResult:
        self.left -= 1
        self.calls.append(f"calendar {departure_id}->{arrival_id} {trip_days or 'one-way'}")
        horizon = self.today + timedelta(days=HORIZON_DAYS)
        if "," in arrival_id or "," in departure_id or date_to + timedelta(days=trip_days or 0) > horizon:
            return CalendarResult([], NO_RESULTS)
        homeward = _is_japan(departure_id)
        home, city = (arrival_id, departure_id) if homeward else (departure_id, arrival_id)
        prices = []
        day = date_from
        while day <= date_to:
            if trip_days:
                back = day + timedelta(days=trip_days)
                prices.append(CalendarPrice(day, back, self.round_trip_price(home, city, day, trip_days)))
            else:
                direction = "home" if homeward else "out"
                prices.append(CalendarPrice(day, None, self.one_way_price(home, city, day, direction)))
            day += timedelta(days=1)
        lowest = min((p.price for p in prices), default=0)
        return CalendarResult(
            [CalendarPrice(p.outbound_date, p.return_date, p.price, p.price <= lowest * 1.05) for p in prices]
        )

    def flights(
        self,
        *,
        departure_id: str,
        arrival_id: str,
        outbound_date: date,
        return_date: date | None,
        **_: object,
    ) -> FlightDetails | None:
        self.left -= 1
        self.calls.append(f"flights {departure_id}->{arrival_id} {outbound_date}")
        homeward = _is_japan(departure_id)
        home, city = (arrival_id, departure_id) if homeward else (departure_id, arrival_id)
        airlines, stops, minutes = _AIRLINES.get(home, (("Example Air",), 1, 900))
        if return_date:
            price = self.round_trip_price(home, city, outbound_date, (return_date - outbound_date).days)
        else:
            price = self.one_way_price(home, city, outbound_date, "home" if homeward else "out")
        lands = home if homeward else ("KIX" if city == "KIX" else "HND")
        base = price / (1 if return_date else 0.55)
        return FlightDetails(
            price,
            airlines,
            stops,
            minutes,
            lands,
            f"{outbound_date} 11:35",
            "low",
            round(base * 0.85 * (1 if return_date else 0.55)),
            round(base * 1.2 * (1 if return_date else 0.55)),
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
