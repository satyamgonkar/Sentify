# Architecture

> Synced to Sentify **`v1.0.5`** on 2026-12-23

## Overview

Sentify is a pure link-only **Streamlit** web application (deployed via Docker on Render at `https://sentify-1qxm.onrender.com` and wrapped by an Android WebView APK) backed by a modular Python NLP and analytics package (`src/`). End users enter only an **Amazon** or **Flipkart** product URL; all API keys live strictly server-side (`.env` locally or Render environment variables).

```
┌──────────────────────────────────────────────────────────────┐
│     USER (Web Browser / Android WebView APK v1.0.4)          │
│         Paste Amazon or Flipkart Product Link                │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│              src/url_parser.py (Safe URL Parser)             │
│    Allow-list host check → Platform + Product ID + Slug      │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│         Fetch Layer (src/cache.py + src/fetchers/)           │
│       SQLite WAL Cache → LiveAPIAdapter (SerpApi)            │
└──────────────────────────────┬───────────────────────────────┘
                               │ ProductBundle
                               ▼
┌──────────────────────────────────────────────────────────────┐
│  Analysis Engine (src/aspects.py, src/nlp.py, analyzer.py)   │
│  Category Detect → VADER → Mismatch → Drivers → Verdict      │
└──────────────────┬───────────────────────┬───────────────────┘
                   │                       │
                   ▼                       ▼
┌──────────────────────────────┐  ┌────────────────────────────┐
│  src/gemini_insights.py      │  │  src/visuals.py            │
│  1 Batched Gemini Call +     │  │  Donut, Bar, Heatmap,      │
│  Rule-Based Offline Fallback │  │  Drivers, Word Clouds      │
└──────────────────────────────┘  └────────────────────────────┘
```

## Components

| File | Purpose | Priority |
|------|---------|----------|
| `app.py` | Streamlit dashboard orchestration, modals, URL input, KPI/verdict cards, charts, review explorer | High |
| `src/ui.py` | Custom CSS, venom button animations, legacy host detector, hidden-URL Copy Link button, scroll helper | High |
| `src/models.py` | Dataclasses: `ParsedProductURL`, `Review`, `ProductBundle`, `GeminiInsight` | High |
| `src/url_parser.py` | Host allow-list validation, Amazon & Flipkart platform detection, ID & slug extraction | High |
| `src/cache.py` | SQLite WAL cache (`timeout=10.0`) for `ProductBundle`s and `GeminiInsight`s | High |
| `src/fetchers/base.py` | Abstract `ReviewFetcher` contract and `FetchError` | High |
| `src/fetchers/live_api.py` | SerpApi live adapter (`amazon_product`, `flipkart_product` using `user_reviews`) | High |
| `src/fetchers/demo_catalog.py` | Offline catalog adapter kept solely for automated unit tests (`data/demo_catalog/catalog.json`) | Low |
| `src/aspects.py` | Fashion, Electronics, Home & Kitchen, Beauty & General driver taxonomies | High |
| `src/nlp.py` | Text normalization + `vaderSentiment` polarity scoring + keyword cleaning | High |
| `src/analyzer.py` | Mismatch detection, driver counts, Trust Score & `GOOD`/`AVERAGE`/`WASTE` verdict | High |
| `src/gemini_insights.py` | Compact batched `gemini-3.1-flash-lite` summary + deterministic fallback | High |
| `src/visuals.py` | 5 Matplotlib/Seaborn/WordCloud chart builders | High |
| `android/` | Kotlin WebView APK (`minSdk 26`, `compileSdk 35`, `v1.0.4`, `versionCode 7`, native skeleton loader, `LOAD_NO_CACHE`, `DownloadListener`, `onCreateWindow`) | High |
| `.github/workflows/build-apk.yml` | Automated Android APK build & GitHub Release publisher | High |
| `.github/workflows/test.yml` | Automated `pytest -v` CI check on Python 3.12 | High |
| `tests/` | 25 unit & integration tests (`test_url_parser.py`, `test_live_api.py`, `test_analyzer.py`, `test_cache.py`, `test_nlp.py`) | Medium |

## Technical Debt

- [ ] Verify live Amazon `/dp/<ASIN>` SerpApi response end-to-end (currently mocked in tests).
- [ ] Migrate `st.components.v1.html` in `src/ui.py` to `st.iframe` (Streamlit deprecation after `2026-06-01`).
- [ ] Ephemeral SQLite filesystem on Render free tier resets cache on container redeploy/restart.
- [ ] Aspect matching is regex keyword-based (sarcasm and Hinglish reviews can be misclassified).

---

*Last updated: 2026-12-23*
