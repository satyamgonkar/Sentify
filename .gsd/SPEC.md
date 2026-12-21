# SPEC.md — Project Specification

> **Status**: `FINALIZED`
>
> ⚠️ **Planning Lock**: No code may be written until this spec is marked `FINALIZED`.

## Vision
**Sentify** (*E-Commerce Product Sentiment & Rating Analyzer*) is a URL-first Streamlit web application built as a BGI Mandideep minor project. It accepts an Amazon, Flipkart, or Meesho product link, detects the platform and product ID, analyzes product reviews and star ratings across both **Fashion** and **General E-Commerce**, flags rating-vs-text mismatches and top complaint drivers, visualizes distributions and word clouds, and outputs a clear **`GOOD` / `AVERAGE` / `WASTE`** verdict with optional Gemini Free API summaries.

## Goals
1. **URL-Only Workflow** — Deliver a single product-link input flow (`Paste Link → Detect Platform → Fetch Reviews → Clean & Score → Verdict`) with no CSV upload or raw text box in the UI.
2. **Multi-Domain Sentiment & Aspect Diagnostics** — Support both **Fashion & Apparel** and **General E-Commerce** (Electronics, Home & Kitchen, Beauty, General fallback) using VADER sentiment scoring and domain-specific complaint drivers.
3. **Mismatch & Verdict Transparency** — Detect star-rating vs. review-text mismatches (e.g., 5★ rating with negative text) and compute an explainable Trust Score and `GOOD` / `AVERAGE` / `WASTE` verdict.
4. **Free Stack with Compliant Fetching** — Use free **Streamlit** UI and optional **Gemini Free API** (with rule-based fallback), never unauthorized scraping or paid review-scraping APIs.

## Non-Goals (Out of Scope)
- Unauthorized scraping, headless-browser evasion, or CAPTCHA bypassing of Amazon, Flipkart, or Meesho.
- Paid third-party scraping APIs or fake/fabricated live review counts when an unknown URL is pasted.
- CSV upload or manual multi-review paste UI (intentionally excluded per user decision to focus on URL-only flow).
- Production user auth, billing, AI chatbot, automated monthly reports, or complaint forecasting (future scope from Slide 9).

## Constraints
- Only external API available: **Gemini Free API** (`google-genai`, `gemini-2.5-flash` / `gemini-2.0-flash`).
- UI framework: **Streamlit** (free, local/community deployment).
- Windows PowerShell environment using project `.venv`.
- Honest compliance with Slide 8 Reality Check: Amazon, Flipkart, and Meesho lack free public review-text APIs; quantitative analytics run strictly on indexed catalog data (`data/demo_catalog/catalog.json`) until an approved API is wired into `src/fetchers/live_api.py`.

## Success Criteria
- [x] URL parser validates and extracts platform + product ID for Amazon, Flipkart, and Meesho (standard, short, invalid, unsupported).
- [x] Pluggable `ReviewFetcher` architecture supports indexed multi-domain catalog, SQLite cache, and future `LiveAPIAdapter`.
- [x] All 6 catalog products spanning Fashion, Electronics, Home & Kitchen, and Beauty produce accurate `GOOD` / `AVERAGE` / `WASTE` verdicts and mismatch flags.
- [x] Streamlit dashboard renders 5 visualizations (donut, rating bar, mismatch heatmap, complaint drivers, positive/negative word clouds) with zero exceptions and zero deprecation warnings.
- [x] Gemini Free API integration uses 1 compact batched call with SQLite caching and verified rule-based offline fallback.
- [ ] Verify live Gemini Free API call with a real `GEMINI_API_KEY`.
- [ ] Optional: swap or expand `catalog.json` with Kaggle public e-commerce review datasets and update presentation slides with real results.

## Technical Requirements

| Requirement | Priority | Notes |
|-------------|----------|-------|
| URL platform detection & safe parsing (no SSRF) | Must-have | `src/url_parser.py` |
| Multi-domain aspect taxonomies (Fashion + General) | Must-have | `src/aspects.py` |
| VADER scoring + rating mismatch detection | Must-have | `src/nlp.py`, `src/analyzer.py` |
| SQLite cache for product bundles & AI summaries | Must-have | `src/cache.py` |
| Batched Gemini Free API + offline fallback | Must-have | `src/gemini_insights.py` |
| Streamlit dashboard & 5 Matplotlib/Seaborn/WordCloud visuals | Must-have | `app.py`, `src/visuals.py` |
| Live approved review API adapter slot | Should-have | `src/fetchers/live_api.py` |

---

*Last updated: 2026-12-21*
