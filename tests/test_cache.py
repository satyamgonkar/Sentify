"""Unit tests for SQLite WAL cache round-trips, key normalization, and clearing."""

from __future__ import annotations

from pathlib import Path

from src.cache import SentifyCache
from src.models import GeminiInsight, ProductBundle, Review


def _sample_bundle(platform: str = "flipkart", product_id: str = "itm123abc") -> ProductBundle:
    return ProductBundle(
        platform=platform,
        product_id=product_id,
        title="Sample Headphones",
        category="electronics",
        price_display="₹1,499",
        listed_rating=4.2,
        data_source="live_api",
        fetched_at="2026-12-23T00:00:00+00:00",
        sample_url="https://www.flipkart.com/sample/p/itm123abc?pid=itm123abc",
        note="unit test",
        reviews=[
            Review(
                review_id="r-1",
                text="Great sound and solid battery.",
                rating=5.0,
                title="Awesome",
                date="2026-12-01",
                verified=True,
            )
        ],
    )


def _sample_insight() -> GeminiInsight:
    return GeminiInsight(
        source="gemini_ai",
        model_name="gemini-3.1-flash-lite",
        detected_category="electronics",
        headline="Solid value headphones.",
        verdict_reason="Positive reviews align with ratings.",
        strengths=["Sound quality"],
        concerns=["None major"],
        who_should_buy="Daily listeners.",
        who_should_avoid="Audiophiles seeking studio monitors.",
        mismatch_note="No mismatches.",
        status_message="ok",
    )


def test_wal_mode_enabled(tmp_path: Path):
    cache = SentifyCache(tmp_path / "cache.db")
    with cache._connect() as conn:
        mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
    assert mode.lower() == "wal"


def test_bundle_round_trip_and_case_insensitive_keys(tmp_path: Path):
    cache = SentifyCache(tmp_path / "cache.db")
    assert cache.get_bundle("flipkart", "ITM123ABC") is None

    cache.set_bundle(_sample_bundle(platform="Flipkart", product_id="itm123abc"))
    loaded = cache.get_bundle("FLIPKART", "ITM123ABC")
    assert loaded is not None
    assert loaded.data_source == "cache"
    assert loaded.title == "Sample Headphones"
    assert len(loaded.reviews) == 1
    assert loaded.reviews[0].rating == 5.0


def test_insight_round_trip_scoped_by_model(tmp_path: Path):
    cache = SentifyCache(tmp_path / "cache.db")
    cache.set_insight("amazon", "b0test1234", "gemini-3.1-flash-lite", _sample_insight())

    assert cache.get_insight("amazon", "B0TEST1234", "other-model") is None
    loaded = cache.get_insight("AMAZON", "B0TEST1234", "gemini-3.1-flash-lite")
    assert loaded is not None
    assert loaded.source == "gemini_ai"
    assert loaded.headline == "Solid value headphones."


def test_bundle_upsert_overwrites_existing_row(tmp_path: Path):
    cache = SentifyCache(tmp_path / "cache.db")
    first = _sample_bundle()
    cache.set_bundle(first)

    updated = _sample_bundle()
    updated.title = "Updated Headphones Title"
    cache.set_bundle(updated)

    loaded = cache.get_bundle("flipkart", "ITM123ABC")
    assert loaded is not None
    assert loaded.title == "Updated Headphones Title"


def test_clear_empties_both_tables(tmp_path: Path):
    cache = SentifyCache(tmp_path / "cache.db")
    cache.set_bundle(_sample_bundle())
    cache.set_insight("flipkart", "ITM123ABC", "gemini-3.1-flash-lite", _sample_insight())

    cache.clear()
    assert cache.get_bundle("flipkart", "ITM123ABC") is None
    assert cache.get_insight("flipkart", "ITM123ABC", "gemini-3.1-flash-lite") is None
