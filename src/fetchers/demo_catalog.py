"""Indexed local product catalog adapter for offline & academic URL demos."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from src.fetchers.base import FetchError, ReviewFetcher
from src.models import ParsedProductURL, ProductBundle, Review

DEFAULT_CATALOG_PATH = Path(__file__).resolve().parents[2] / "data" / "demo_catalog" / "catalog.json"


class IndexedCatalogAdapter(ReviewFetcher):
    """Resolves supported product URLs against a local indexed review catalog."""

    def __init__(self, catalog_path: str | Path | None = None) -> None:
        self.catalog_path = Path(catalog_path or DEFAULT_CATALOG_PATH)
        self._items: dict[tuple[str, str], dict] = {}
        self._load()

    def _load(self) -> None:
        if not self.catalog_path.exists():
            self._items = {}
            return
        raw = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        for entry in raw.get("products", []):
            key = (entry["platform"].lower(), entry["product_id"].upper())
            self._items[key] = entry

    def list_products(self) -> list[dict]:
        """Return lightweight summaries for one-click demo URL chips in the UI."""
        return [
            {
                "platform": entry["platform"],
                "product_id": entry["product_id"],
                "title": entry["title"],
                "category": entry["category"],
                "expected_verdict": entry.get("expected_verdict", ""),
                "sample_url": entry["sample_url"],
                "review_count": len(entry.get("reviews", [])),
            }
            for entry in self._items.values()
        ]

    def has_product(self, parsed: ParsedProductURL) -> bool:
        if not parsed.is_valid or not parsed.product_id:
            return False
        return (parsed.platform.lower(), parsed.product_id.upper()) in self._items

    def fetch(self, parsed: ParsedProductURL) -> ProductBundle:
        if not parsed.is_valid or not parsed.product_id:
            raise FetchError(parsed.error or "Invalid product URL.")

        key = (parsed.platform.lower(), parsed.product_id.upper())
        entry = self._items.get(key)
        if not entry:
            raise FetchError(
                f"Detected {parsed.platform.title()} product ID '{parsed.product_id}'"
                + (f" ({parsed.title_hint})" if parsed.title_hint else "")
                + ", but live review fetching is unavailable without an approved e-commerce "
                "review API. Select one of the indexed demo product links below to see the "
                "complete URL-based analysis."
            )

        reviews = [
            Review(
                review_id=r["review_id"],
                text=r["text"],
                rating=float(r["rating"]),
                title=r.get("title"),
                date=r.get("date"),
                verified=r.get("verified", True),
            )
            for r in entry.get("reviews", [])
        ]

        return ProductBundle(
            platform=entry["platform"],
            product_id=entry["product_id"],
            title=entry["title"],
            category=entry.get("category", "general"),
            price_display=entry.get("price_display"),
            listed_rating=float(entry.get("listed_rating", 0.0)),
            data_source="demo_catalog",
            fetched_at=datetime.now(timezone.utc).isoformat(),
            sample_url=entry["sample_url"],
            note=entry.get(
                "note",
                "Indexed demo dataset for academic prototype (no unauthorized scraping).",
            ),
            reviews=reviews,
        )
