"""Text preprocessing and VADER sentiment scoring (zero-download offline safe)."""

from __future__ import annotations

import re

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Analyzer instance reused across calls for speed.
_VADER = SentimentIntensityAnalyzer()

# Clean English + e-commerce filler stopwords for word clouds and keyword counts.
BASE_STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "an", "the", "and", "or", "but", "if", "while", "with", "without", "for",
        "to", "of", "in", "on", "at", "by", "from", "up", "down", "out", "off", "over",
        "under", "again", "then", "once", "here", "there", "when", "where", "why", "how",
        "all", "any", "both", "each", "few", "more", "most", "other", "some", "such",
        "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "just",
        "is", "am", "are", "was", "were", "be", "been", "being", "have", "has", "had",
        "do", "does", "did", "will", "would", "shall", "should", "can", "could", "may",
        "might", "must", "i", "me", "my", "myself", "we", "our", "you", "your", "he",
        "him", "his", "she", "her", "it", "its", "they", "them", "their", "this", "that",
        "these", "those", "as", "also", "really", "got", "get", "one", "two", "even",
        "still", "bit", "well", "into", "after", "before", "about", "because", "though",
        "product", "item", "order", "ordered", "buy", "bought", "buying", "received",
    }
)

URL_RE = re.compile(r"https?://\S+|www\.\S+")
HTML_RE = re.compile(r"<[^>]+>")
MULTISPACE_RE = re.compile(r"\s+")
NON_ALPHA_RE = re.compile(r"[^a-z\s]+")


def clean_for_vader(text: str) -> str:
    """Lightly normalize text while preserving punctuation, caps, and negations for VADER."""
    cleaned = URL_RE.sub(" ", text or "")
    cleaned = HTML_RE.sub(" ", cleaned)
    cleaned = MULTISPACE_RE.sub(" ", cleaned).strip()
    return cleaned


def clean_for_keywords(text: str) -> str:
    """Normalize text aggressively for WordCloud and top-term frequency charts."""
    cleaned = clean_for_vader(text).lower()
    cleaned = NON_ALPHA_RE.sub(" ", cleaned)
    tokens = [tok for tok in cleaned.split() if len(tok) >= 3 and tok not in BASE_STOPWORDS]
    return " ".join(tokens)


def score_sentiment(text: str) -> dict[str, float | str]:
    """Return VADER polarity scores and Positive / Neutral / Negative label."""
    prepared = clean_for_vader(text)
    if not prepared:
        return {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0, "sentiment": "Neutral"}

    scores = _VADER.polarity_scores(prepared)
    compound = float(scores["compound"])
    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "compound": round(compound, 4),
        "pos": round(float(scores["pos"]), 4),
        "neu": round(float(scores["neu"]), 4),
        "neg": round(float(scores["neg"]), 4),
        "sentiment": label,
    }
