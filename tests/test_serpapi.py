from __future__ import annotations

import json
import urllib.error
import urllib.parse
from datetime import date

import pytest

from fare_tracker.serpapi import SerpApiClient, SerpApiError, parse_flights

KEY = "secret-key-123"


class FakeHttp:
    """Returns queued (status, payload) responses and records requested URLs."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.urls: list[str] = []

    def __call__(self, url: str, timeout: float):
        self.urls.append(url)
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        status, payload = item
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        return status, body

    def params(self, index: int = -1) -> dict[str, str]:
        return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(self.urls[index]).query))


def client(http, sleeps=None):
    return SerpApiClient(KEY, fetch=http, sleep=(sleeps.append if sleeps is not None else lambda s: None))


CALENDAR_ARGS = dict(
    departure_id="LAX",
    arrival_id="/m/03_3d",
    date_from=date(2027, 10, 1),
    date_to=date(2027, 10, 12),
    trip_days=15,
    currency="USD",
    country="us",
    adults=1,
    travel_class=1,
    stops=0,
)


def test_calendar_request_and_parse():
    http = FakeHttp(
        (
            200,
            {
                "prices": [
                    {"outbound_date": "2027-10-02", "return_date": "2027-10-17", "price": 812},
                    {
                        "outbound_date": "2027-10-01",
                        "return_date": "2027-10-16",
                        "price": 790.4,
                        "low_price": True,
                    },
                    {"outbound_date": "2027-10-03", "return_date": "2027-10-18", "price": None},
                ]
            },
        )
    )
    result = client(http).calendar(**CALENDAR_ARGS)
    assert [(p.outbound_date.day, p.price, p.low_price) for p in result.prices] == [
        (1, 790, True),
        (2, 812, False),
    ]
    assert result.note is None
    params = http.params()
    assert params["engine"] == "google_flights_calendar"
    assert params["arrival_id"] == "/m/03_3d"
    assert params["round_trip_days"] == "15" and params["type"] == "1"
    assert (params["date_range_start"], params["date_range_end"]) == ("2027-10-01", "2027-10-12")
    assert params["api_key"] == KEY


def test_no_results_is_empty_with_the_reason_not_an_error():
    message = "Google Flights Calendar hasn't returned any results for this query."
    result = client(FakeHttp((200, {"error": message}))).calendar(**CALENDAR_ARGS)
    assert result.prices == [] and result.note == message

    result = client(FakeHttp((200, {"search_metadata": {}}))).calendar(**CALENDAR_ARGS)
    assert result.prices == [] and "no prices field" in result.note


def test_api_errors_raise_without_leaking_the_key():
    http = FakeHttp((401, {"error": f"Invalid API key {KEY}"}))
    with pytest.raises(SerpApiError) as caught:
        client(http).calendar(**CALENDAR_ARGS)
    assert KEY not in str(caught.value) and "Invalid API key" in str(caught.value)
    assert len(http.urls) == 1  # client errors aren't retried


def test_out_of_searches_is_not_retried():
    http = FakeHttp((429, {"error": "Your account has run out of searches."}))
    with pytest.raises(SerpApiError, match="run out of searches"):
        client(http).calendar(**CALENDAR_ARGS)
    assert len(http.urls) == 1


def test_server_errors_and_network_errors_are_retried():
    sleeps: list[float] = []
    http = FakeHttp((502, b"<html>bad gateway</html>"), urllib.error.URLError("reset"), (200, {"prices": []}))
    result = client(http, sleeps).calendar(**CALENDAR_ARGS)
    assert result.prices == [] and result.note == "no prices in the response"
    assert sleeps == [2, 6]

    http = FakeHttp(*(TimeoutError() for _ in range(3)))
    with pytest.raises(SerpApiError, match="after 3 tries"):
        client(http).calendar(**CALENDAR_ARGS)


def test_unreadable_calendar_format_is_reported():
    http = FakeHttp((200, {"prices": [{"outbound_date": "Oct 1", "price": 800}]}))
    with pytest.raises(SerpApiError, match="format changed"):
        client(http).calendar(**CALENDAR_ARGS)


def test_flight_details_pick_the_cheapest_option():
    data = {
        "best_flights": [
            {
                "price": 905,
                "total_duration": 760,
                "flights": [
                    {
                        "airline": "Delta",
                        "departure_airport": {"id": "LAX", "time": "2027-10-02 10:00"},
                        "arrival_airport": {"id": "SEA"},
                    },
                    {"airline": "Delta", "arrival_airport": {"id": "HND"}},
                ],
            }
        ],
        "other_flights": [
            {
                "price": 641,
                "total_duration": 700,
                "flights": [
                    {
                        "airline": "ZIPAIR",
                        "departure_airport": {"id": "LAX", "time": "2027-10-02 11:35"},
                        "arrival_airport": {"id": "NRT"},
                    }
                ],
            }
        ],
        "price_insights": {"lowest_price": 641, "price_level": "low", "typical_price_range": [700, 1050]},
    }
    flight = parse_flights(data)
    assert flight.price == 641 and flight.airlines == ("ZIPAIR",) and flight.stops == 0
    assert flight.arrival_airport == "NRT" and flight.duration_min == 700
    assert (flight.price_level, flight.typical_low, flight.typical_high) == ("low", 700, 1050)
    assert parse_flights({}) is None


def test_searches_left():
    assert (
        client(FakeHttp((200, {"plan_searches_left": 212, "total_searches_left": 230}))).searches_left()
        == 230
    )
    assert client(FakeHttp((500, b""), (500, b""), (500, b""))).searches_left() is None


def test_missing_key():
    with pytest.raises(SerpApiError, match="SERPAPI_API_KEY"):
        SerpApiClient("")


def test_one_way_calendar_and_flight_lookup():
    http = FakeHttp((200, {"prices": [{"outbound_date": "2027-10-15", "price": 402}]}))
    result = client(http).calendar(
        **{**CALENDAR_ARGS, "departure_id": "KIX", "arrival_id": "LAX", "trip_days": None}
    )
    assert [(p.outbound_date, p.return_date, p.price) for p in result.prices] == [
        (date(2027, 10, 15), None, 402)
    ]
    params = http.params()
    assert params["type"] == "2" and "round_trip_days" not in params
    assert (params["departure_id"], params["arrival_id"]) == ("KIX", "LAX")

    http = FakeHttp((200, {"best_flights": [{"price": 402, "flights": [{"airline": "ZIPAIR"}]}]}))
    flight = client(http).flights(
        departure_id="KIX",
        arrival_id="LAX",
        outbound_date=date(2027, 10, 15),
        return_date=None,
        currency="USD",
        country="us",
        adults=1,
        travel_class=1,
        stops=0,
    )
    assert flight.price == 402 and flight.airlines == ("ZIPAIR",)
    params = http.params()
    assert params["type"] == "2" and "return_date" not in params
