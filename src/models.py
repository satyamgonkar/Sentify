"""Core data models for Sentify."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class ParsedProductURL:
    """Normalized representation of a user-pasted product link."""

    raw_url: str
    is_valid: bool
    platform: str  # "amazon" | "flipkart" | "meesho" | "unsupported" | "invalid"
    product_id: str | None = None
    title_hint: str | None = None
    error: str | None = None


@dataclass(frozen=True)
class Review:
    """Single customer review item."""

    review_id: str
    text: str
    rating: float
    title: str | None = None
    date: str | None = None
    verified: bool | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ProductBundle:
    """Standardized product + review collection returned by any ReviewFetcher."""

    platform: str
    product_id: str
    title: str
    category: str  # "fashion" | "electronics" | "home_kitchen" | "beauty" | "general"
    price_display: str | None
    listed_rating: float
    data_source: str  # "demo_catalog" | "cache" | "live_api"
    fetched_at: str
    sample_url: str
    reviews: list[Review] = field(default_factory=list)
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "platform": self.platform,
            "product_id": self.product_id,
            "title": self.title,
            "category": self.category,
            "price_display": self.price_display,
            "listed_rating": self.listed_rating,
            "data_source": self.data_source,
            "fetched_at": self.fetched_at,
            "sample_url": self.sample_url,
            "note": self.note,
            "reviews": [r.to_dict() for r in self.reviews],
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "ProductBundle":
        reviews = [Review(**item) for item in payload.get("reviews", [])]
        return cls(
            platform=payload["platform"],
            product_id=payload["product_id"],
            title=payload["title"],
            category=payload.get("category", "general"),
            price_display=payload.get("price_display"),
            listed_rating=float(payload.get("listed_rating", 0.0)),
            data_source=payload.get("data_source", "cache"),
            fetched_at=payload.get("fetched_at", ""),
            sample_url=payload.get("sample_url", ""),
            note=payload.get("note"),
            reviews=reviews,
        )


@dataclass
class GeminiInsight:
    """AI-generated (or fallback rule-based) qualitative summary."""

    source: str  # "gemini_ai" | "rule_based"
    model_name: str | None
    detected_category: str
    headline: str
    verdict_reason: str
    strengths: list[str]
    concerns: list[str]
    who_should_buy: str
    who_should_avoid: str
    mismatch_note: str
    status_message: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "GeminiInsight":
        return cls(
            source=payload.get("source", "rule_based"),
            model_name=payload.get("model_name"),
            detected_category=payload.get("detected_category", "general"),
            headline=payload.get("headline", ""),
            verdict_reason=payload.get("verdict_reason", ""),
            strengths=list(payload.get("strengths", [])),
            concerns=list(payload.get("concerns", [])),
            who_should_buy=payload.get("who_should_buy", ""),
            who_should_avoid=payload.get("who_should_avoid", ""),
            mismatch_note=payload.get("mismatch_note", ""),
            status_message=payload.get("status_message"),
        )
