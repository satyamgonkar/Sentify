"""Gemini Free API integration (1 compact batched call + rule-based fallback)."""

from __future__ import annotations

import json
import os
import re

from src.analyzer import AnalysisResult
from src.cache import SentifyCache
from src.models import GeminiInsight

DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite"


def _extract_json_block(raw_text: str) -> dict:
    """Parse JSON safely even if a model wraps it in markdown fences."""
    cleaned = (raw_text or "").strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    return json.loads(cleaned)


def _build_rule_based_insight(
    analysis: AnalysisResult, status_message: str | None = None
) -> GeminiInsight:
    """Deterministic fallback so the app works cleanly with zero API keys."""
    top_praises = (
        [f"{r['driver']} ({r['count']} mentions)" for _, r in analysis.praise_drivers.head(3).iterrows()]
        if not analysis.praise_drivers.empty
        else [f"{w.title()} ({c}x)" for w, c in analysis.top_positive_words[:3]]
    )
    top_concerns = (
        [f"{r['driver']} ({r['count']} negative mentions)" for _, r in analysis.driver_summary.head(3).iterrows()]
        if not analysis.driver_summary.empty
        else [f"{w.title()} ({c}x)" for w, c in analysis.top_negative_words[:3]]
    )

    if not top_praises:
        top_praises = ["Limited consistent praise found in the reviews."]
    if not top_concerns:
        top_concerns = ["No major recurring complaint cluster detected."]

    if analysis.verdict == "GOOD":
        headline = "Strong buyer satisfaction backed by both text sentiment and ratings."
        who_buy = f"Shoppers looking for a reliable {analysis.category_label.lower()} option with proven positive feedback."
        who_avoid = (
            f"Buyers very sensitive to {analysis.driver_summary.iloc[0]['driver'].lower()}."
            if not analysis.driver_summary.empty
            else "Buyers expecting perfection without reading size/spec notes."
        )
    elif analysis.verdict == "AVERAGE":
        headline = "Star rating looks decent, but review text reveals notable complaints."
        who_buy = "Budget-focused buyers willing to accept minor compromises noted in reviews."
        who_avoid = (
            f"Buyers who prioritize {analysis.driver_summary.iloc[0]['driver'].lower()} and consistent QC."
            if not analysis.driver_summary.empty
            else "Buyers needing guaranteed top-tier reliability."
        )
    else:
        headline = "High complaint volume — review text strongly warns against buying."
        who_buy = "Almost no one unless trying strictly as a replaceable low-risk purchase."
        who_avoid = "Most shoppers, especially anyone wanting reliable quality and hassle-free returns."

    mismatch_count = len(analysis.mismatch_df)
    if mismatch_count > 0:
        mismatch_note = (
            f"Detected {mismatch_count} rating-vs-text mismatch(es) "
            f"({analysis.mismatch_rate:.1f}%), such as high stars paired with complaints "
            "or low stars paired with praise. Often caused by accidental taps, sarcasm, or edited orders."
        )
    else:
        mismatch_note = "No strong rating-vs-text mismatches detected in this review set."

    return GeminiInsight(
        source="rule_based",
        model_name=None,
        detected_category=analysis.category,
        headline=headline,
        verdict_reason=analysis.verdict_reason,
        strengths=top_praises,
        concerns=top_concerns,
        who_should_buy=who_buy,
        who_should_avoid=who_avoid,
        mismatch_note=mismatch_note,
        status_message=status_message,
    )


def _build_prompt(analysis: AnalysisResult) -> str:
    """Create one compact prompt grounded strictly in analyzed review data."""
    stats = analysis.to_summary_dict()

    pos_samples = analysis.df[analysis.df["sentiment"] == "Positive"]["combined_text"].head(5).tolist()
    neg_samples = analysis.df[analysis.df["sentiment"] == "Negative"]["combined_text"].head(6).tolist()
    mismatch_samples = (
        analysis.mismatch_df[["rating", "sentiment", "combined_text"]]
        .head(4)
        .to_dict(orient="records")
        if not analysis.mismatch_df.empty
        else []
    )

    payload = {
        "stats": stats,
        "sample_positive_reviews": pos_samples,
        "sample_negative_reviews": neg_samples,
        "rating_text_mismatches": mismatch_samples,
    }

    return (
        "You are an objective e-commerce product analyst. Analyze ONLY the JSON review "
        "statistics and sample reviews below. Do NOT invent numbers, fake reviews, or "
        "facts not supported by the data.\n\n"
        "Return a valid JSON object with EXACT keys:\n"
        "- detected_category: one of ['fashion', 'electronics', 'home_kitchen', 'beauty', 'general']\n"
        "- headline: concise 1-sentence takeaway (max 18 words)\n"
        "- verdict_reason: 2 concise sentences explaining why the verdict fits the data\n"
        "- strengths: list of 3 short bullet strings\n"
        "- concerns: list of 3 short bullet strings\n"
        "- who_should_buy: 1 sentence\n"
        "- who_should_avoid: 1 sentence\n"
        "- mismatch_note: 1-2 sentences interpreting the rating-vs-text mismatches\n\n"
        f"DATA:\n{json.dumps(payload, ensure_ascii=False)}"
    )


def generate_gemini_insight(
    analysis: AnalysisResult,
    cache: SentifyCache | None = None,
    api_key: str | None = None,
    model_name: str | None = None,
    force_refresh: bool = False,
) -> GeminiInsight:
    """Generate qualitative insights using Gemini Free API with caching & fallback."""
    key = (api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    model = (model_name or os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip()

    if not key:
        return _build_rule_based_insight(
            analysis,
            status_message="No GEMINI_API_KEY configured — showing instant rule-based summary. Add a free Gemini key in the sidebar or .env to enable AI summaries.",
        )

    if cache and not force_refresh:
        cached = cache.get_insight(analysis.bundle.platform, analysis.bundle.product_id, model)
        if cached and cached.source == "gemini_ai":
            cached.status_message = f"Loaded cached Gemini AI insight ({model})."
            return cached

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=model,
            contents=_build_prompt(analysis),
            config=types.GenerateContentConfig(
                temperature=0.2,
                response_mime_type="application/json",
            ),
        )
        raw_text = response.text or ""
        parsed = _extract_json_block(raw_text)

        insight = GeminiInsight(
            source="gemini_ai",
            model_name=model,
            detected_category=str(parsed.get("detected_category", analysis.category)),
            headline=str(parsed.get("headline", "")).strip(),
            verdict_reason=str(parsed.get("verdict_reason", analysis.verdict_reason)).strip(),
            strengths=[str(x) for x in parsed.get("strengths", [])][:4],
            concerns=[str(x) for x in parsed.get("concerns", [])][:4],
            who_should_buy=str(parsed.get("who_should_buy", "")).strip(),
            who_should_avoid=str(parsed.get("who_should_avoid", "")).strip(),
            mismatch_note=str(parsed.get("mismatch_note", "")).strip(),
            status_message=f"Generated with Gemini Free API ({model}).",
        )
        if cache:
            cache.set_insight(analysis.bundle.platform, analysis.bundle.product_id, model, insight)
        return insight

    except Exception as exc:  # noqa: BLE001 - graceful fallback on quota/key/network errors
        return _build_rule_based_insight(
            analysis,
            status_message=f"Gemini API unavailable ({type(exc).__name__}: {str(exc)[:140]}). Showing rule-based summary instead.",
        )
