"""Unit tests for text preprocessing, VADER scoring, and analyzer edge cases."""

from __future__ import annotations

import pytest

from src.analyzer import analyze_product
from src.models import ProductBundle, Review
from src.nlp import clean_for_keywords, clean_for_vader, score_sentiment


def test_clean_for_vader_strips_urls_html_preserves_negation():
    raw = "<b>NOT good!</b> Check https://example.com/item   please"
    cleaned = clean_for_vader(raw)
    assert "http" not in cleaned
    assert "<b>" not in cleaned
    assert "NOT good!" in cleaned


def test_clean_for_keywords_removes_stopwords_and_short_tokens():
    cleaned = clean_for_keywords("This is a very good product with fast battery charging!")
    tokens = cleaned.split()
    assert "product" not in tokens
    assert "this" not in tokens
    assert "is" not in tokens
    assert "fast" in tokens
    assert "battery" in tokens
    assert "charging" in tokens


def test_score_sentiment_handles_empty_positive_negative_negation():
    assert score_sentiment("")["sentiment"] == "Neutral"
    assert score_sentiment("   ")["compound"] == 0.0
    assert score_sentiment("Amazing build quality and super fast delivery!")["sentiment"] == "Positive"
    assert score_sentiment("Terrible waste of money, completely broken!")["sentiment"] == "Negative"
    assert score_sentiment("This product is not good at all.")["sentiment"] == "Negative"


def test_analyze_product_rejects_empty_reviews():
    bundle = ProductBundle(
        platform="amazon",
        product_id="B0EMPTY123",
        title="Empty Listing",
        category="general",
        price_display=None,
        listed_rating=0.0,
        data_source="live_api",
        fetched_at="2026-12-23T00:00:00+00:00",
        sample_url="https://www.amazon.in/dp/B0EMPTY123",
        reviews=[],
    )
    with pytest.raises(ValueError, match="zero reviews"):
        analyze_product(bundle)


def test_analyze_product_flags_both_mismatch_directions():
    bundle = ProductBundle(
        platform="flipkart",
        product_id="ITMMISMATCH",
        title="Test Earbuds",
        category="electronics",
        price_display="₹999",
        listed_rating=3.0,
        data_source="live_api",
        fetched_at="2026-12-23T00:00:00+00:00",
        sample_url="https://www.flipkart.com/test/p/ITMMISMATCH?pid=ITMMISMATCH",
        reviews=[
            Review(review_id="m1", rating=5.0, text="Terrible battery drain and awful broken mic!"),
            Review(review_id="m2", rating=1.0, text="Amazing sound quality, love it so much!"),
        ],
    )
    result = analyze_product(bundle)
    assert len(result.mismatch_df) == 2
    assert result.mismatch_rate == 100.0
    types = set(result.mismatch_df["mismatch_type"].tolist())
    assert "High rating, negative text" in types
    assert "Low rating, positive text" in types
