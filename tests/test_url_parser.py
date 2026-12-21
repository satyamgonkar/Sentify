"""Unit tests for URL validation, platform detection, and product ID extraction."""

from src.url_parser import parse_product_url


def test_amazon_standard_url():
    parsed = parse_product_url(
        "https://www.amazon.in/UrbanWeave-Mens-Slim-Fit-Cotton-Shirt/dp/B0CTSHIRT1/ref=sr_1_1"
    )
    assert parsed.is_valid
    assert parsed.platform == "amazon"
    assert parsed.product_id == "B0CTSHIRT1"
    assert parsed.title_hint == "Urbanweave Mens Slim Fit Cotton Shirt"


def test_amazon_without_scheme():
    parsed = parse_product_url("amazon.in/gp/product/B0PWRBNK20")
    assert parsed.is_valid
    assert parsed.platform == "amazon"
    assert parsed.product_id == "B0PWRBNK20"


def test_amazon_short_link():
    parsed = parse_product_url("https://amzn.in/d/ab12CD34")
    assert parsed.is_valid
    assert parsed.platform == "amazon"
    assert parsed.product_id == "AB12CD34"


def test_flipkart_url_with_pid():
    parsed = parse_product_url(
        "https://www.flipkart.com/novapulse-pro-tws-wireless-earbuds/p/ITMEARBUDS77?pid=ITMEARBUDS77"
    )
    assert parsed.is_valid
    assert parsed.platform == "flipkart"
    assert parsed.product_id == "ITMEARBUDS77"
    assert "Novapulse" in (parsed.title_hint or "")


def test_meesho_url():
    parsed = parse_product_url(
        "https://www.meesho.com/aarohi-womens-embroidered-rayon-anarkali-kurta-set/p/MSH8821K"
    )
    assert parsed.is_valid
    assert parsed.platform == "meesho"
    assert parsed.product_id == "MSH8821K"


def test_unsupported_platform():
    parsed = parse_product_url("https://www.example.com/product/12345")
    assert not parsed.is_valid
    assert parsed.platform == "unsupported"


def test_empty_and_missing_id():
    assert not parse_product_url("").is_valid
    bad_amz = parse_product_url("https://www.amazon.in/s?k=shirts")
    assert not bad_amz.is_valid
    assert bad_amz.platform == "amazon"
