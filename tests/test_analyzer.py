"""End-to-end tests for NLP scoring, multi-domain aspects, mismatches, verdicts & fallback."""

from src.analyzer import analyze_product
from src.aspects import detect_category, match_aspects
from src.fetchers.demo_catalog import IndexedCatalogAdapter
from src.gemini_insights import generate_gemini_insight
from src.url_parser import parse_product_url


def test_category_detection_fashion_and_general():
    assert detect_category("Men's Cotton Slim Fit Shirt") == "fashion"
    assert detect_category("Pro TWS Wireless Earbuds ANC 40H") == "electronics"
    assert detect_category("1200ml Vacuum Insulated Stainless Steel Flask") == "home_kitchen"
    assert detect_category("10% Vitamin C Brightening Face Serum") == "beauty"
    assert detect_category("Multi-purpose mystery gadget") == "general"


def test_domain_specific_aspects():
    fashion_hits = match_aspects("Tight size and colour faded after wash", "fashion")
    assert "Size / Fit" in fashion_hits
    assert "Colour Mismatch" in fashion_hits

    elec_hits = match_aspects("Battery drains fast and mic sounds muffled on calls", "electronics")
    assert "Battery & Charging" in elec_hits
    assert "Sound / Display" in elec_hits


def test_all_catalog_products_match_expected_verdicts():
    catalog = IndexedCatalogAdapter()
    products = catalog.list_products()
    assert len(products) >= 6

    total_mismatches = 0
    for entry in products:
        parsed = parse_product_url(entry["sample_url"])
        assert parsed.is_valid
        bundle = catalog.fetch(parsed)
        result = analyze_product(bundle)

        assert result.total_reviews == entry["review_count"]
        assert abs((result.positive_pct + result.neutral_pct + result.negative_pct) - 100.0) < 0.01
        assert result.verdict == entry["expected_verdict"], (
            f"{entry['product_id']}: expected {entry['expected_verdict']}, got {result.verdict} "
            f"(trust={result.trust_score:.1f}, neg={result.negative_pct:.1f}%)"
        )
        total_mismatches += len(result.mismatch_df)

        # Rule-based fallback works without any Gemini key.
        insight = generate_gemini_insight(result, api_key="")
        assert insight.source == "rule_based"
        assert insight.headline
        assert len(insight.strengths) >= 1
        assert len(insight.concerns) >= 1

    # Catalog includes clear rating-vs-text mismatch examples across domains.
    assert total_mismatches >= 5
