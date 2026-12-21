"""Multi-domain aspect / complaint driver taxonomies (Fashion + General E-Commerce)."""

from __future__ import annotations

import re

CATEGORY_LABELS: dict[str, str] = {
    "fashion": "Fashion & Apparel",
    "electronics": "Electronics & Audio",
    "home_kitchen": "Home & Kitchen",
    "beauty": "Beauty & Personal Care",
    "general": "General E-Commerce",
}

CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "fashion": (
        "shirt", "kurta", "dress", "jeans", "tshirt", "t-shirt", "saree", "top",
        "hoodie", "jacket", "trouser", "pants", "shoes", "sneakers", "sandal",
        "fabric", "cotton", "rayon", "apparel", "wear", "anarkali", "dupatta",
    ),
    "electronics": (
        "earbuds", "tws", "headphone", "speaker", "phone", "smartphone", "laptop",
        "tablet", "charger", "power bank", "powerbank", "watch", "smartwatch",
        "keyboard", "mouse", "usb", "cable", "bluetooth", "anc", "battery", "mah",
    ),
    "home_kitchen": (
        "bottle", "flask", "mixer", "grinder", "pan", "cookware", "kettle",
        "container", "bedsheet", "pillow", "curtain", "lamp", "chair", "table",
        "organizer", "stainless", "steel", "vacuum", "insulated", "kitchen", "mug",
    ),
    "beauty": (
        "serum", "cream", "moisturizer", "sunscreen", "shampoo", "conditioner",
        "face wash", "cleanser", "lotion", "lipstick", "foundation", "perfume",
        "vitamin c", "skincare", "hair", "skin", "makeup", "cosmetic", "gel",
    ),
}

ASPECT_TAXONOMIES: dict[str, dict[str, tuple[str, ...]]] = {
    "fashion": {
        "Size / Fit": (
            "size", "sizing", "fit", "fitting", "tight", "loose", "small", "large",
            "short", "long", "snug", "length", "shoulder", "chest", "waist", "shrink", "shrank",
        ),
        "Quality & Fabric": (
            "quality", "fabric", "cloth", "material", "thin", "thick", "cheap", "rough",
            "transparent", "see-through", "soft", "breathable", "cotton", "rayon",
        ),
        "Colour Mismatch": (
            "color", "colour", "shade", "fade", "faded", "fading", "bleed", "bled",
            "photo", "picture", "different", "dull", "bright", "dark", "tone", "dye",
        ),
        "Stitching & Durability": (
            "stitch", "stitching", "seam", "thread", "button", "zipper", "torn",
            "embroidery", "finish", "finishing", "durable", "collar", "cuff",
        ),
        "Delivery & Packaging": (
            "delivery", "delivered", "late", "delay", "delayed", "package", "packaging",
            "parcel", "box", "bag", "ripped", "damaged", "missing", "return", "pickup",
        ),
    },
    "electronics": {
        "Battery & Charging": (
            "battery", "charge", "charging", "charger", "recharge", "backup", "drain",
            "drains", "dead", "mah", "watt", "power", "adapter", "hours", "cable",
        ),
        "Performance & Bugs": (
            "lag", "slow", "fast", "disconnect", "drop", "drops", "bug", "pairing",
            "bluetooth", "touch", "heating", "heat", "warm", "overheating", "freeze",
        ),
        "Sound / Display": (
            "sound", "audio", "bass", "treble", "vocal", "mic", "microphone", "call",
            "calls", "volume", "muffled", "robotic", "anc", "noise", "screen", "display",
        ),
        "Build Quality": (
            "build", "plastic", "hinge", "lid", "flimsy", "sturdy", "solid", "matte",
            "scratch", "heavy", "bulky", "compact", "durable", "durability", "port", "ports",
        ),
        "Delivery & Packaging": (
            "delivery", "delivered", "late", "delay", "delayed", "package", "packaging",
            "box", "dented", "damaged", "missing", "sealed", "warranty", "support",
        ),
        "Value for Money": (
            "value", "money", "price", "budget", "worth", "waste", "overpriced", "rupee", "penny",
        ),
    },
    "home_kitchen": {
        "Build & Material": (
            "material", "steel", "stainless", "plastic", "paint", "coating", "chipping",
            "peeling", "rust", "body", "dent", "dented", "scratched", "sturdy", "finish",
        ),
        "Leakage & Insulation": (
            "leak", "leaks", "leaking", "seal", "rubber", "cap", "lid", "sweat", "sweats",
            "vacuum", "insulation", "cold", "hot", "warm", "ice", "chilled", "temperature",
        ),
        "Durability & Ease of Use": (
            "durable", "durability", "cracked", "broke", "handle", "grip", "clean", "cleaning",
            "wide mouth", "stiff", "open", "tilt", "tilted", "drop",
        ),
        "Size / Capacity": (
            "size", "capacity", "ml", "big", "wide", "cup holder", "backpack", "bag", "desk",
        ),
        "Delivery & Packaging": (
            "delivery", "delivered", "late", "delay", "delayed", "package", "packaging",
            "box", "damaged", "dented", "safely", "transit",
        ),
    },
    "beauty": {
        "Effectiveness / Results": (
            "result", "results", "glow", "brightening", "effective", "dark spots", "hydrating",
            "absorb", "absorbs", "works", "worked", "nothing", "zero", "dull",
        ),
        "Skin Reaction & Safety": (
            "skin", "redness", "rash", "burning", "itch", "itching", "irritated", "irritation",
            "pimple", "pimples", "breakout", "breakouts", "stinging", "flaky", "dry", "sensitive",
        ),
        "Texture & Fragrance": (
            "texture", "sticky", "oily", "greasy", "watery", "runny", "consistency", "smell",
            "fragrance", "perfume", "odor", "sour", "oxidized", "orange", "yellowed", "tacky",
        ),
        "Packaging & Authenticity": (
            "seal", "unsealed", "broken", "leak", "leaked", "leaking", "dropper", "cap",
            "label", "expired", "authentic", "unauthentic", "fake", "box", "packaging", "bottle",
        ),
        "Delivery & Transit": (
            "delivery", "delivered", "late", "delay", "transit", "damaged", "cracked",
        ),
    },
    "general": {
        "Quality & Build": (
            "quality", "material", "build", "cheap", "sturdy", "solid", "finish",
            "durable", "durability", "broken", "damaged", "flimsy",
        ),
        "Performance & Usability": (
            "work", "works", "working", "performance", "easy", "hard", "use", "issue",
            "problem", "bug", "defect", "defective", "useless", "reliable",
        ),
        "Accuracy vs Description": (
            "photo", "picture", "shown", "advertised", "fake", "different", "mismatch",
            "description", "color", "colour", "size", "expectation",
        ),
        "Delivery & Packaging": (
            "delivery", "delivered", "late", "delay", "delayed", "package", "packaging",
            "parcel", "box", "seal", "missing", "return", "transit",
        ),
        "Price & Value": (
            "price", "value", "money", "worth", "budget", "waste", "expensive", "cost", "overpriced",
        ),
        "Customer Support": (
            "support", "warranty", "service", "refund", "replacement", "return", "pickup",
        ),
    },
}


def detect_category(text: str, explicit_category: str | None = None) -> str:
    """Resolve product category from explicit metadata or title/URL keywords."""
    if explicit_category and explicit_category.lower() in ASPECT_TAXONOMIES:
        return explicit_category.lower()

    haystack = (text or "").lower()
    best_cat = "general"
    best_hits = 0
    for cat, words in CATEGORY_KEYWORDS.items():
        hits = sum(1 for word in words if word in haystack)
        if hits > best_hits:
            best_hits = hits
            best_cat = cat
    return best_cat


def get_aspect_dictionary(category: str) -> dict[str, tuple[str, ...]]:
    """Return the complaint/praise driver taxonomy for a product category."""
    return ASPECT_TAXONOMIES.get(category.lower(), ASPECT_TAXONOMIES["general"])


def match_aspects(text: str, category: str) -> list[str]:
    """Identify which aspect drivers are mentioned in a review string."""
    lowered = (text or "").lower()
    aspects = get_aspect_dictionary(category)
    matched: list[str] = []
    for aspect_name, keywords in aspects.items():
        for kw in keywords:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, lowered):
                matched.append(aspect_name)
                break
    return matched
