"""Platform detection, product ID extraction, and safe URL validation."""

from __future__ import annotations

import re
from urllib.parse import parse_qs, unquote, urlparse

from src.models import ParsedProductURL

AMAZON_HOSTS = (
    "amazon.in",
    "www.amazon.in",
    "amazon.com",
    "www.amazon.com",
    "amzn.in",
    "amzn.to",
    "m.amazon.in",
)
FLIPKART_HOSTS = (
    "flipkart.com",
    "www.flipkart.com",
    "dl.flipkart.com",
    "m.flipkart.com",
)
MEESHO_HOSTS = (
    "meesho.com",
    "www.meesho.com",
)

AMAZON_ASIN_PATTERNS = (
    re.compile(r"/dp/([A-Z0-9]{10})(?:[/?#]|$)", re.IGNORECASE),
    re.compile(r"/gp/product/([A-Z0-9]{10})(?:[/?#]|$)", re.IGNORECASE),
    re.compile(r"/gp/aw/d/([A-Z0-9]{10})(?:[/?#]|$)", re.IGNORECASE),
    re.compile(r"/product/([A-Z0-9]{10})(?:[/?#]|$)", re.IGNORECASE),
)
AMAZON_SHORT_PATTERN = re.compile(r"^/(?:d/)?([A-Za-z0-9_-]{5,14})(?:[/?#]|$)")
FLIPKART_ITEM_PATTERN = re.compile(r"/p/(itm[a-zA-Z0-9]+)", re.IGNORECASE)
MEESHO_PRODUCT_PATTERN = re.compile(r"/p/([a-zA-Z0-9]+)", re.IGNORECASE)


def _humanize_slug(slug: str) -> str | None:
    """Convert a URL path slug like 'cotton-kurta-set' to 'Cotton Kurta Set'."""
    cleaned = unquote(slug).replace("-", " ").replace("_", " ").strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned or len(cleaned) < 3:
        return None
    return cleaned.title()


def _extract_title_hint(platform: str, path: str) -> str | None:
    """Best-effort product title extraction from URL path without fetching the page."""
    parts = [p for p in path.split("/") if p]
    if not parts:
        return None

    if platform == "amazon":
        for idx, part in enumerate(parts):
            if part.lower() in {"dp", "gp", "product"} and idx > 0:
                return _humanize_slug(parts[idx - 1])
    elif platform in {"flipkart", "meesho"}:
        if "p" in parts:
            idx = parts.index("p")
            if idx > 0:
                return _humanize_slug(parts[idx - 1])
    return None


def parse_product_url(raw_url: str) -> ParsedProductURL:
    """Validate a pasted URL and extract platform + product identifier.

    Never makes any network request (safe against SSRF and arbitrary URLs).
    """
    text = (raw_url or "").strip()
    if not text:
        return ParsedProductURL(
            raw_url=text,
            is_valid=False,
            platform="invalid",
            error="Please paste a product link from Amazon, Flipkart, or Meesho.",
        )

    # Allow users who paste URLs without the scheme, e.g. amazon.in/dp/B0...
    normalized = text if "://" in text else f"https://{text}"
    parsed = urlparse(normalized)

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return ParsedProductURL(
            raw_url=text,
            is_valid=False,
            platform="invalid",
            error="That does not look like a valid web link (expected https://...).",
        )

    host = parsed.netloc.lower().split(":")[0]
    path = parsed.path or ""
    query = parse_qs(parsed.query)

    # --- Amazon ---
    if host in AMAZON_HOSTS:
        product_id = None
        for pattern in AMAZON_ASIN_PATTERNS:
            match = pattern.search(path)
            if match:
                product_id = match.group(1).upper()
                break

        if not product_id and host in {"amzn.in", "amzn.to"}:
            short_match = AMAZON_SHORT_PATTERN.match(path)
            if short_match:
                product_id = short_match.group(1).upper()

        if not product_id:
            return ParsedProductURL(
                raw_url=text,
                is_valid=False,
                platform="amazon",
                error="Amazon link detected, but no product ID (ASIN) was found. Paste a full product page URL containing /dp/<ASIN>.",
            )

        return ParsedProductURL(
            raw_url=normalized,
            is_valid=True,
            platform="amazon",
            product_id=product_id,
            title_hint=_extract_title_hint("amazon", path),
        )

    # --- Flipkart ---
    if host in FLIPKART_HOSTS:
        pid = query.get("pid", [None])[0]
        item_match = FLIPKART_ITEM_PATTERN.search(path)
        product_id = (pid or (item_match.group(1) if item_match else None))
        if product_id:
            product_id = product_id.upper()

        if not product_id:
            return ParsedProductURL(
                raw_url=text,
                is_valid=False,
                platform="flipkart",
                error="Flipkart link detected, but no product ID (/p/itm... or ?pid=...) was found.",
            )

        return ParsedProductURL(
            raw_url=normalized,
            is_valid=True,
            platform="flipkart",
            product_id=product_id,
            title_hint=_extract_title_hint("flipkart", path),
        )

    # --- Meesho ---
    if host in MEESHO_HOSTS:
        match = MEESHO_PRODUCT_PATTERN.search(path)
        if not match:
            return ParsedProductURL(
                raw_url=text,
                is_valid=False,
                platform="meesho",
                error="Meesho link detected, but no product ID (/p/<id>) was found.",
            )

        return ParsedProductURL(
            raw_url=normalized,
            is_valid=True,
            platform="meesho",
            product_id=match.group(1).upper(),
            title_hint=_extract_title_hint("meesho", path),
        )

    return ParsedProductURL(
        raw_url=text,
        is_valid=False,
        platform="unsupported",
        error=f"Unsupported platform '{host}'. Currently supported: Amazon, Flipkart, and Meesho.",
    )
