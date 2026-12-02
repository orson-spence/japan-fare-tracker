"""Minimal SerpApi client (standard library only) for Google Flights data.

Endpoints used:
- ``google_flights_calendar``: one round-trip price per departure date for a fixed trip length.
- ``google_flights``: the actual itineraries for one date pair (used for alert details).
- ``account.json``: searches left this month (free, doesn't use a search).
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any

SEARCH_URL = "https://serpapi.com/search.json"
ACCOUNT_URL = "https://serpapi.com/account.json"
USER_AGENT = "japan-fare-tracker/1.0"
_NO_RESULTS = "hasn't returned any results"

Fetch = Callable[[str, float], tuple[int, bytes]]


class SerpApiError(RuntimeError):
    """A SerpApi request failed. Messages never contain the API key."""


@dataclass(frozen=True)
class CalendarPrice:
    outbound_date: date
    return_date: date | None
    price: int
    low_price: bool = False


@dataclass(frozen=True)
class CalendarResult:
    prices: list[CalendarPrice]
    note: str | None = None  # why there are no prices, when known


@dataclass(frozen=True)
class FlightDetails:
    price: int
    airlines: tuple[str, ...]
    stops: int
    duration_min: int | None
    arrival_airport: str | None
    departure_time: str | None
    price_level: str | None
    typical_low: int | None
    typical_high: int | None


def urllib_fetch(url: str, timeout: float) -> tuple[int, bytes]:
    """GET ``url`` and return (status, body); HTTP error statuses are returned, not raised."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


class SerpApiClient:
    def __init__(
        self,
        api_key: str,
        *,
        fetch: Fetch = urllib_fetch,
        timeout: float = 90.0,
        retries: int = 2,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        if not api_key:
            raise SerpApiError("SERPAPI_API_KEY is not set")
        self._key = api_key
        self._fetch = fetch
        self._timeout = timeout
        self._retries = retries
        self._sleep = sleep

    def calendar(
        self,
        *,
        departure_id: str,
        arrival_id: str,
        date_from: date,
        date_to: date,
        trip_days: int | None,
        currency: str,
        country: str,
        adults: int,
        travel_class: int,
        stops: int,
    ) -> CalendarResult:
        """Price per date: round trips of ``trip_days`` days, or one-way flights when it's None."""
        params: dict[str, Any] = {
            "engine": "google_flights_calendar",
            "departure_id": departure_id,
            "arrival_id": arrival_id,
            "type": 1 if trip_days else 2,
            "date_range_start": date_from.isoformat(),
            "date_range_end": date_to.isoformat(),
            "currency": currency,
            "gl": country,
            "hl": "en",
            "adults": adults,
            "travel_class": travel_class,
            "stops": stops,
        }
        if trip_days:
            params["round_trip_days"] = trip_days
        data = self._search(params)
        prices = parse_calendar(data)
        note = None
        if not prices:
            note = data.get("_no_results") or ("no prices in the response" if "prices" in data else None)
            note = note or f"response had no prices field (got: {', '.join(sorted(data)) or 'nothing'})"
        return CalendarResult(prices, note)

    def flights(
        self,
        *,
        departure_id: str,
        arrival_id: str,
        outbound_date: date,
        return_date: date | None,
        currency: str,
        country: str,
        adults: int,
        travel_class: int,
        stops: int,
    ) -> FlightDetails | None:
        """Cheapest itinerary for a round trip, or for a one-way flight when ``return_date`` is None."""
        params: dict[str, Any] = {
            "engine": "google_flights",
            "departure_id": departure_id,
            "arrival_id": arrival_id,
            "type": 1 if return_date else 2,
            "outbound_date": outbound_date.isoformat(),
            "currency": currency,
            "gl": country,
            "hl": "en",
            "adults": adults,
            "travel_class": travel_class,
            "stops": stops,
        }
        if return_date:
            params["return_date"] = return_date.isoformat()
        return parse_flights(self._search(params))

    def searches_left(self) -> int | None:
        """Searches left this month, or None if the account API can't be reached."""
        try:
            data = self._get(ACCOUNT_URL, {"api_key": self._key}, what="account")
        except SerpApiError:
            return None
        value = data.get("total_searches_left", data.get("plan_searches_left"))
        return int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None

    # --- plumbing -----------------------------------------------------------

    def _search(self, params: dict[str, Any]) -> dict[str, Any]:
        engine = params["engine"]
        data = self._get(SEARCH_URL, {**params, "api_key": self._key}, what=engine)
        error = data.get("error")
        if error:
            if _NO_RESULTS in str(error).lower():
                return {"_no_results": self._redact(str(error))}
            raise SerpApiError(f"{engine}: {self._redact(str(error))}")
        return data

    def _get(self, url: str, params: Mapping[str, Any], *, what: str) -> dict[str, Any]:
        full_url = f"{url}?{urllib.parse.urlencode(params)}"
        problem = "no response"
        for attempt in range(self._retries + 1):
            if attempt:
                self._sleep(2 * 3 ** (attempt - 1))  # 2s, then 6s
            try:
                status, body = self._fetch(full_url, self._timeout)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                problem = f"network error ({type(exc).__name__})"
                continue
            data = _decode(body)
            if status == 200 and data is not None:
                return data
            message = str((data or {}).get("error") or f"HTTP {status}")
            if status >= 500 or (status == 200 and data is None):
                problem = message if data else f"unreadable response (HTTP {status})"
                continue
            raise SerpApiError(f"{what}: {self._redact(message)}")
        raise SerpApiError(f"{what}: {self._redact(problem)} after {self._retries + 1} tries")

    def _redact(self, text: str) -> str:
        return text.replace(self._key, "***")


def _decode(body: bytes) -> dict[str, Any] | None:
    try:
        data = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def parse_calendar(data: Mapping[str, Any]) -> list[CalendarPrice]:
    entries = data.get("prices") or []
    prices = []
    for entry in entries:
        if not isinstance(entry, Mapping):
            continue
        price = _number(entry.get("price"))
        if price is None or price <= 0:
            continue
        try:
            outbound = date.fromisoformat(str(entry["outbound_date"]))
            inbound = date.fromisoformat(str(entry["return_date"])) if entry.get("return_date") else None
        except (KeyError, ValueError):
            continue
        prices.append(CalendarPrice(outbound, inbound, round(price), bool(entry.get("low_price"))))
    if entries and not prices and any(isinstance(e, Mapping) and e.get("price") for e in entries):
        raise SerpApiError("google_flights_calendar: couldn't read any prices (response format changed?)")
    return sorted(prices, key=lambda p: p.outbound_date)


def parse_flights(data: Mapping[str, Any]) -> FlightDetails | None:
    options = [
        option
        for option in [*(data.get("best_flights") or []), *(data.get("other_flights") or [])]
        if isinstance(option, Mapping) and (_number(option.get("price")) or 0) > 0
    ]
    if not options:
        return None
    best = min(options, key=lambda option: option["price"])
    legs = [leg for leg in best.get("flights") or [] if isinstance(leg, Mapping)]
    insights = data.get("price_insights") or {}
    typical = insights.get("typical_price_range") or []
    low, high = (typical + [None, None])[:2] if isinstance(typical, list) else (None, None)
    duration = _number(best.get("total_duration"))
    return FlightDetails(
        price=round(best["price"]),
        airlines=tuple(dict.fromkeys(str(leg["airline"]) for leg in legs if leg.get("airline"))),
        stops=max(len(legs) - 1, 0),
        duration_min=int(duration) if duration else None,
        arrival_airport=(legs[-1].get("arrival_airport") or {}).get("id") if legs else None,
        departure_time=(legs[0].get("departure_airport") or {}).get("time") if legs else None,
        price_level=insights.get("price_level"),
        typical_low=round(low) if _number(low) else None,
        typical_high=round(high) if _number(high) else None,
    )
