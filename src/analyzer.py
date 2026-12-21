"""Core analytics engine: mismatch detection, driver breakdown, trust score & verdict."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.aspects import CATEGORY_LABELS, detect_category, match_aspects
from src.models import ProductBundle
from src.nlp import clean_for_keywords, score_sentiment


@dataclass
class AnalysisResult:
    """Complete quantitative analysis output for one product."""

    bundle: ProductBundle
    category: str
    category_label: str
    df: pd.DataFrame
    total_reviews: int
    avg_rating: float
    mean_compound: float
    sentiment_index: float  # 0-100
    rating_index: float  # 0-100
    trust_score: float  # 0-100
    positive_pct: float
    neutral_pct: float
    negative_pct: float
    rating_counts: dict[int, int]
    mismatch_df: pd.DataFrame
    mismatch_rate: float
    driver_summary: pd.DataFrame
    praise_drivers: pd.DataFrame
    top_positive_words: list[tuple[str, int]]
    top_negative_words: list[tuple[str, int]]
    verdict: str  # "GOOD" | "AVERAGE" | "WASTE"
    verdict_reason: str

    def to_summary_dict(self) -> dict[str, Any]:
        """Compact summary dictionary for Gemini prompts or logging."""
        top_complaints = (
            self.driver_summary.head(4).to_dict(orient="records")
            if not self.driver_summary.empty
            else []
        )
        top_praises = (
            self.praise_drivers.head(4).to_dict(orient="records")
            if not self.praise_drivers.empty
            else []
        )
        return {
            "title": self.bundle.title,
            "platform": self.bundle.platform,
            "category": self.category,
            "total_reviews": self.total_reviews,
            "listed_rating": self.bundle.listed_rating,
            "computed_avg_rating": round(self.avg_rating, 2),
            "positive_pct": round(self.positive_pct, 1),
            "neutral_pct": round(self.neutral_pct, 1),
            "negative_pct": round(self.negative_pct, 1),
            "trust_score": round(self.trust_score, 1),
            "verdict": self.verdict,
            "mismatch_count": int(len(self.mismatch_df)),
            "mismatch_rate_pct": round(self.mismatch_rate, 1),
            "top_complaints": top_complaints,
            "top_praises": top_praises,
        }


def _detect_mismatch(rating: float, sentiment: str) -> str | None:
    if rating >= 4.0 and sentiment == "Negative":
        return "High rating, negative text"
    if rating <= 2.0 and sentiment == "Positive":
        return "Low rating, positive text"
    return None


def _compute_verdict(
    trust_score: float,
    negative_pct: float,
    positive_pct: float,
    avg_rating: float,
    mismatch_rate: float,
    top_drivers: list[str],
) -> tuple[str, str]:
    if trust_score < 45 or negative_pct >= 45:
        verdict = "WASTE"
        driver_txt = f" driven mainly by {', '.join(top_drivers[:2])}" if top_drivers else ""
        reason = (
            f"{negative_pct:.0f}% of reviews are negative (avg {avg_rating:.1f}★){driver_txt}. "
            "High buyer dissatisfaction makes this risky to purchase."
        )
    elif trust_score >= 65 and negative_pct < 25:
        verdict = "GOOD"
        extra = (
            f" Note: {mismatch_rate:.0f}% rating-vs-text mismatches flagged."
            if mismatch_rate >= 5
            else ""
        )
        reason = (
            f"{positive_pct:.0f}% positive sentiment aligns strongly with its "
            f"{avg_rating:.1f}★ average rating.{extra}"
        )
    else:
        verdict = "AVERAGE"
        driver_txt = f", with recurring issues in {', '.join(top_drivers[:2])}" if top_drivers else ""
        reason = (
            f"Despite a {avg_rating:.1f}★ average rating, {negative_pct:.0f}% of reviews "
            f"express negative sentiment{driver_txt}. Worth comparing alternatives."
        )
    return verdict, reason


def _top_words(texts: list[str], limit: int = 12) -> list[tuple[str, int]]:
    counter: Counter[str] = Counter()
    for text in texts:
        for tok in text.split():
            counter[tok] += 1
    return counter.most_common(limit)


def analyze_product(bundle: ProductBundle) -> AnalysisResult:
    """Run the full Sentify 8-step NLP & rating analysis pipeline."""
    if not bundle.reviews:
        raise ValueError("Cannot analyze a product with zero reviews.")

    category = detect_category(bundle.title, explicit_category=bundle.category)
    category_label = CATEGORY_LABELS.get(category, "General E-Commerce")

    rows: list[dict[str, Any]] = []
    for review in bundle.reviews:
        combined_text = (
            f"{review.title}. {review.text}" if review.title else review.text
        ).strip()
        scores = score_sentiment(combined_text)
        sentiment = str(scores["sentiment"])
        aspects = match_aspects(combined_text, category)
        mismatch_type = _detect_mismatch(review.rating, sentiment)
        kw_text = clean_for_keywords(combined_text)

        rows.append(
            {
                "review_id": review.review_id,
                "date": review.date or "",
                "rating": int(round(max(1.0, min(5.0, review.rating)))),
                "title": review.title or "",
                "text": review.text,
                "combined_text": combined_text,
                "compound": float(scores["compound"]),
                "sentiment": sentiment,
                "aspects": aspects,
                "mismatch_type": mismatch_type,
                "kw_text": kw_text,
            }
        )

    df = pd.DataFrame(rows)
    total = len(df)
    avg_rating = float(df["rating"].mean())
    mean_compound = float(df["compound"].mean())

    sentiment_counts = df["sentiment"].value_counts()
    positive_pct = (sentiment_counts.get("Positive", 0) / total) * 100.0
    neutral_pct = (sentiment_counts.get("Neutral", 0) / total) * 100.0
    negative_pct = (sentiment_counts.get("Negative", 0) / total) * 100.0

    rating_counts = {star: int((df["rating"] == star).sum()) for star in range(1, 6)}

    sentiment_index = (mean_compound + 1.0) * 50.0  # [-1, 1] -> [0, 100]
    rating_index = (avg_rating - 1.0) * 25.0  # [1, 5] -> [0, 100]
    trust_score = max(0.0, min(100.0, 0.6 * sentiment_index + 0.4 * rating_index))

    mismatch_df = df[df["mismatch_type"].notna()].copy()
    mismatch_rate = (len(mismatch_df) / total) * 100.0

    # Small transparency adjustment only when mismatches are widespread.
    if mismatch_rate >= 10.0:
        trust_score = max(0.0, trust_score - min(6.0, mismatch_rate * 0.25))

    neg_df = df[df["sentiment"] == "Negative"]
    pos_df = df[df["sentiment"] == "Positive"]

    neg_counter: Counter[str] = Counter()
    for aspect_list in neg_df["aspects"]:
        for aspect in aspect_list:
            neg_counter[aspect] += 1

    pos_counter: Counter[str] = Counter()
    for aspect_list in pos_df["aspects"]:
        for aspect in aspect_list:
            pos_counter[aspect] += 1

    driver_rows = [
        {
            "driver": driver,
            "count": count,
            "share_pct": round((count / max(1, len(neg_df))) * 100.0, 1),
        }
        for driver, count in neg_counter.most_common()
    ]
    driver_summary = pd.DataFrame(driver_rows)

    praise_rows = [
        {
            "driver": driver,
            "count": count,
            "share_pct": round((count / max(1, len(pos_df))) * 100.0, 1),
        }
        for driver, count in pos_counter.most_common()
    ]
    praise_drivers = pd.DataFrame(praise_rows)

    top_pos_words = _top_words(pos_df["kw_text"].tolist())
    top_neg_words = _top_words(neg_df["kw_text"].tolist())

    top_driver_names = [row["driver"] for row in driver_rows[:3]]
    verdict, verdict_reason = _compute_verdict(
        trust_score=trust_score,
        negative_pct=negative_pct,
        positive_pct=positive_pct,
        avg_rating=avg_rating,
        mismatch_rate=mismatch_rate,
        top_drivers=top_driver_names,
    )

    return AnalysisResult(
        bundle=bundle,
        category=category,
        category_label=category_label,
        df=df,
        total_reviews=total,
        avg_rating=avg_rating,
        mean_compound=mean_compound,
        sentiment_index=sentiment_index,
        rating_index=rating_index,
        trust_score=trust_score,
        positive_pct=positive_pct,
        neutral_pct=neutral_pct,
        negative_pct=negative_pct,
        rating_counts=rating_counts,
        mismatch_df=mismatch_df,
        mismatch_rate=mismatch_rate,
        driver_summary=driver_summary,
        praise_drivers=praise_drivers,
        top_positive_words=top_pos_words,
        top_negative_words=top_neg_words,
        verdict=verdict,
        verdict_reason=verdict_reason,
    )
