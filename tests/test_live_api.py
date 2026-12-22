"""Unit tests for SerpApi-backed LiveAPIAdapter (all HTTP calls mocked)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.analyzer import analyze_product
from src.fetchers.base import FetchError
from src.fetchers.live_api import LiveAPIAdapter
from src.url_parser import parse_product_url


def _mock_response(status_code: int, payload: dict | None = None, text: str = "") -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    resp.json.return_value = payload or {}
    return resp


def test_missing_key_raises_helpful_error():
    adapter = LiveAPIAdapter(api_key="")
    parsed = parse_product_url("https://www.flipkart.com/demo/p/itm123?pid=RCTHC7G3GZGYQMNU")
    with pytest.raises(FetchError, match="SERPAPI_KEY"):
        adapter.fetch(parsed)


def test_unsupported_platform_rejected():
    adapter = LiveAPIAdapter(api_key="test_key")
    parsed = parse_product_url("https://www.example.com/some-product/p/XYZ999")
    with pytest.raises(FetchError, match="Unsupported"):
        adapter.fetch(parsed)


def test_amazon_short_link_rejected_cleanly():
    adapter = LiveAPIAdapter(api_key="test_key")
    parsed = parse_product_url("https://amzn.in/d/ab12CD34")
    with pytest.raises(FetchError, match="/dp/<ASIN>"):
        adapter.fetch(parsed)


@patch("src.fetchers.live_api.requests.get")
def test_amazon_live_fetch_parses_and_analyzes(mock_get):
    mock_get.return_value = _mock_response(
        200,
        {
            "product_results": {
                "title": "Sample Wireless Bluetooth Headphones",
                "rating": 4.3,
                "price": "₹1,999",
            },
            "reviews_information": {
                "authors_reviews": [
                    {"title": "Awesome bass", "rating": 5, "date": "2026-10-01", "comment": "Super crisp sound and long battery life!", "verified_purchase": True},
                    {"title": "Terrible mic", "rating": 1, "date": "2026-10-03", "comment": "Call microphone is horrible and battery drains quickly.", "verified_purchase": True},
                    {"title": "Good build", "rating": 4, "date": "2026-10-04", "comment": "Comfortable fit and sturdy build quality.", "verified_purchase": True},
                ]
            },
        },
    )
    adapter = LiveAPIAdapter(api_key="test_key")
    parsed = parse_product_url("https://www.amazon.in/Sample-Headphones/dp/B0ABCDEF12")
    bundle = adapter.fetch(parsed)

    assert bundle.data_source == "live_api"
    assert bundle.platform == "amazon"
    assert bundle.category == "electronics"
    assert len(bundle.reviews) == 3

    analysis = analyze_product(bundle)
    assert analysis.total_reviews == 3
    assert analysis.verdict in {"GOOD", "AVERAGE", "WASTE"}


@patch("src.fetchers.live_api.requests.get")
def test_flipkart_live_fetch_parses_real_user_reviews_schema(mock_get):
    """Matches real SerpApi flipkart_product response where product_results.reviews is an int."""
    mock_get.return_value = _mock_response(
        200,
        {
            "product_results": {
                "title": "Test Running Shoes",
                "categories": ["Footwear", "Sports Shoes"],
                "rating": 3.7,
                "reviews": 1736,
                "price": "₹687",
            },
            "user_reviews": [
                {"title": "Great fit", "rating": 5, "iso_date": "2026-09-12T00:00:00Z", "text": "Super comfortable shoes and fast delivery.", "author": "A"},
                {"title": "Size issue", "rating": 2, "iso_date": "2026-09-15T00:00:00Z", "text": "Very tight size and cheap sole quality.", "author": "B"},
            ],
        },
    )
    adapter = LiveAPIAdapter(api_key="test_key")
    parsed = parse_product_url("https://www.flipkart.com/test-running-shoes/p/itm999?pid=RCTHC7G3GZGYQMNU")
    bundle = adapter.fetch(parsed)

    called_params = mock_get.call_args.kwargs["params"]
    assert called_params["engine"] == "flipkart_product"
    assert called_params["product_id"] == "RCTHC7G3GZGYQMNU"
    assert bundle.data_source == "live_api"
    assert bundle.category == "fashion"
    assert len(bundle.reviews) == 2
    assert bundle.reviews[0].date == "2026-09-12"


@patch("src.fetchers.live_api.requests.get")
def test_serpapi_quota_error_429(mock_get):
    mock_get.return_value = _mock_response(429, text="Too Many Requests")
    adapter = LiveAPIAdapter(api_key="test_key")
    parsed = parse_product_url("https://www.flipkart.com/test/p/itm1?pid=PID12345")
    with pytest.raises(FetchError, match="quota"):
        adapter.fetch(parsed)
