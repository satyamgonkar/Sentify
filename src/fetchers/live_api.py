"""Live review fetching via SerpApi (Amazon & Flipkart).

Uses SerpApi's free tier (250 searches/month, no credit card) when SERPAPI_KEY
is configured via environment variable or the Streamlit sidebar.
Meesho is not natively supported by SerpApi.
"""

from __future__ import annotations

import os
import re
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import requests

from src.aspects import detect_category
from src.fetchers.base import FetchError, ReviewFetcher
from src.models import ParsedProductURL, ProductBundle, Review

SERPAPI_ENDPOINT = "https://serpapi.com/search.json"
AMAZON_ASIN_RE = re.compile(r"^[A-Z0-9]{10}$")


def _extract_numeric_rating(value: Any, default: float = 0.0) -> float:
    """Parse floats from raw numbers or strings like '4.3 out of 5 stars'."""
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return float(value)
    match = re.search(r"(\d+(?:\.\d+)?)", str(value))
    return float(match.group(1)) if match else default


def _detect_amazon_domain(raw_url: str) -> str:
    host = urlparse(raw_url).netloc.lower()
    if "amazon.com" in host:
        return "amazon.com"
    return "amazon.in"


def _normalize_price(product_results: dict[str, Any]) -> str | None:
    price = product_results.get("price")
    if isinstance(price, str) and price.strip():
        return price.strip()
    if isinstance(price, (int, float)):
        return f"₹{price:,.0f}"
    prices = product_results.get("prices")
    if isinstance(prices, list) and prices:
        first = prices[0]
        if isinstance(first, dict) and first.get("raw"):
            return str(first["raw"])
        if isinstance(first, str):
            return first
    return None


def _pick_review_list(*candidates: Any) -> list[dict[str, Any]]:
    """Return the first non-empty list candidate, ignoring int counts or dicts."""
    for candidate in candidates:
        if isinstance(candidate, list) and candidate:
            return candidate
    return []


def _parse_review_list(
    raw_reviews: Any, prefix: str, fallback_rating: float
) -> list[Review]:
    if not isinstance(raw_reviews, list):
        return []
    reviews: list[Review] = []
    for idx, item in enumerate(raw_reviews, start=1):
        if not isinstance(item, dict):
            continue
        text = str(
            item.get("comment")
            or item.get("text")
            or item.get("snippet")
            or item.get("body")
            or ""
        ).strip()
        title = str(item.get("title") or "").strip() or None
        if not text and not title:
            continue
        if not text and title:
            text = title
            title = None

        rating = _extract_numeric_rating(item.get("rating"), default=fallback_rating or 3.0)
        rating = max(1.0, min(5.0, rating))

        date_val = item.get("iso_date") or item.get("date")
        date_str = str(date_val)[:10] if date_val else None

        reviews.append(
            Review(
                review_id=f"{prefix}-{idx:03d}",
                text=text,
                rating=rating,
                title=title,
                date=date_str,
                verified=bool(item.get("verified_purchase", False))
                if "verified_purchase" in item
                else None,
            )
        )
    return reviews


class LiveAPIAdapter(ReviewFetcher):
    """Fetches live Amazon and Flipkart product reviews via SerpApi."""

    def __init__(self, api_key: str | None = None, timeout: int = 25) -> None:
        self.api_key = (api_key or os.getenv("SERPAPI_KEY") or "").strip()
        self.timeout = timeout

    def _call_serpapi(self, params: dict[str, Any]) -> dict[str, Any]:
        query = {**params, "api_key": self.api_key}
        try:
            response = requests.get(SERPAPI_ENDPOINT, params=query, timeout=self.timeout)
        except requests.Timeout as exc:
            raise FetchError("SerpApi request timed out. Please try again.") from exc
        except requests.RequestException as exc:
            raise FetchError(f"Network error contacting SerpApi: {exc}") from exc

        if response.status_code == 401:
            raise FetchError("Invalid SERPAPI_KEY. Please check your key from serpapi.com.")
        if response.status_code == 429:
            raise FetchError("SerpApi rate limit or monthly quota reached (free tier: 250/month).")
        if response.status_code >= 400:
            raise FetchError(f"SerpApi returned HTTP {response.status_code}: {response.text[:180]}")

        try:
            data = response.json()
        except ValueError as exc:
            raise FetchError("SerpApi returned an invalid JSON response.") from exc

        if data.get("error"):
            raise FetchError(f"SerpApi error: {data['error']}")
        return data

    def _fetch_amazon(self, parsed: ParsedProductURL) -> ProductBundle:
        asin = (parsed.product_id or "").upper()
        if not AMAZON_ASIN_RE.match(asin):
            raise FetchError(
                f"Amazon short link ID '{asin}' cannot be queried directly. "
                "Please open the product page and paste the full URL containing /dp/<ASIN>."
            )

        domain = _detect_amazon_domain(parsed.raw_url)
        data = self._call_serpapi(
            {
                "engine": "amazon_product",
                "asin": asin,
                "amazon_domain": domain,
                "device": "mobile",
            }
        )

        product = data.get("product_results") or {}
        reviews_info = data.get("reviews_information") or {}
        raw_reviews = _pick_review_list(
            reviews_info.get("authors_reviews"),
            (data.get("reviews_results") or {}).get("reviews"),
            data.get("user_reviews"),
            data.get("top_reviews"),
            product.get("reviews"),
        )

        listed_rating = _extract_numeric_rating(product.get("rating"), default=0.0)
        reviews = _parse_review_list(raw_reviews, prefix=f"serp-amz-{asin}", fallback_rating=listed_rating)
        if not reviews:
            summary_text = ((reviews_info.get("summary") or {}).get("text") or "").strip()
            if summary_text:
                reviews = [
                    Review(
                        review_id=f"serp-amz-{asin}-sum",
                        title="Aggregated Customer Summary",
                        text=summary_text,
                        rating=listed_rating or 3.0,
                        verified=None,
                    )
                ]

        if not reviews:
            raise FetchError(
                f"SerpApi found Amazon product '{product.get('title') or asin}', "
                "but returned no individual review texts on this listing."
            )

        title = str(product.get("title") or parsed.title_hint or f"Amazon Product {asin}")
        return ProductBundle(
            platform="amazon",
            product_id=asin,
            title=title,
            category=detect_category(title),
            price_display=_normalize_price(product),
            listed_rating=listed_rating or (sum(r.rating for r in reviews) / len(reviews)),
            data_source="live_api",
            fetched_at=datetime.now(timezone.utc).isoformat(),
            sample_url=parsed.raw_url,
            note=f"Fetched live via SerpApi (amazon_product, {domain}). Cached locally in SQLite to save quota.",
            reviews=reviews,
        )

    def _fetch_flipkart(self, parsed: ParsedProductURL) -> ProductBundle:
        pid = (parsed.product_id or "").upper()
        data = self._call_serpapi(
            {
                "engine": "flipkart_product",
                "product_id": pid,
            }
        )

        product = data.get("product_results") or {}
        # SerpApi returns total review count as int in product_results["reviews"],
        # while actual customer review objects live in top-level "user_reviews".
        raw_reviews = _pick_review_list(
            data.get("user_reviews"),
            (data.get("reviews_results") or {}).get("reviews"),
            data.get("reviews"),
            product.get("reviews"),
        )
        listed_rating = _extract_numeric_rating(product.get("rating"), default=0.0)
        reviews = _parse_review_list(raw_reviews, prefix=f"serp-flp-{pid}", fallback_rating=listed_rating)

        if not reviews:
            raise FetchError(
                f"SerpApi found Flipkart product '{product.get('title') or pid}', "
                "but returned no individual customer review texts. Make sure the link uses the "
                "Flipkart ?pid=... identifier (e.g. RCTHC7G3GZGYQMNU)."
            )

        title = str(product.get("title") or parsed.title_hint or f"Flipkart Product {pid}")
        cat_hint = " ".join(
            [title, *(str(c) for c in (product.get("categories") or []))]
        )
        return ProductBundle(
            platform="flipkart",
            product_id=pid,
            title=title,
            category=detect_category(cat_hint),
            price_display=_normalize_price(product),
            listed_rating=listed_rating or (sum(r.rating for r in reviews) / len(reviews)),
            data_source="live_api",
            fetched_at=datetime.now(timezone.utc).isoformat(),
            sample_url=parsed.raw_url,
            note=(
                f"Fetched live via SerpApi (flipkart_product): analyzed {len(reviews)} featured "
                f"reviews (listing reports {product.get('reviews', len(reviews))} total reviews). "
                "Cached locally in SQLite to save quota."
            ),
            reviews=reviews,
        )

    def fetch(self, parsed: ParsedProductURL) -> ProductBundle:
        if not parsed.is_valid or not parsed.product_id:
            raise FetchError(parsed.error or "Invalid product URL.")

        if parsed.platform == "meesho":
            raise FetchError(
                f"Meesho product '{parsed.product_id}' is not supported by SerpApi yet. "
                "Live fetching currently works for Amazon and Flipkart links. "
                "Try one of the indexed Meesho demo links below."
            )

        if not self.api_key:
            raise FetchError(
                f"Live review fetching for {parsed.platform.title()} (ID: {parsed.product_id}) "
                "requires a free SERPAPI_KEY (250 free searches/month at serpapi.com). "
                "Paste your key in the sidebar under 'SerpApi Key' or set SERPAPI_KEY in .env, "
                "or try one of the indexed demo product links below."
            )

        if parsed.platform == "amazon":
            return self._fetch_amazon(parsed)
        if parsed.platform == "flipkart":
            return self._fetch_flipkart(parsed)

        raise FetchError(f"Unsupported platform '{parsed.platform}' for live fetching.")
