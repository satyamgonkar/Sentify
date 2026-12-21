# Architecture

> Generated during GSD Mission Control onboarding on 2026-12-21

## Overview

Sentify is a URL-first single-page **Streamlit** application backed by a modular Python NLP and analytics package (`src/`). All review sources conform to the `ProductBundle` dataclass via the abstract `ReviewFetcher` contract so the NLP, visualization, and AI summary layers remain completely independent of how reviews are retrieved.

```
┌──────────────────────────────────────────────────────────────┐
│                 USER (Streamlit Web UI: app.py)              │
│       Paste Amazon / Flipkart / Meesho Product Link          │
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
│   SQLite Cache → IndexedCatalogAdapter → LiveAPIAdapter stub │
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
| `app.py` | Streamlit UI, hero banner, URL input, demo chips, verdict/KPIs, charts, tables | High |
| `src/models.py` | Dataclasses: `ParsedProductURL`, `Review`, `ProductBundle`, `GeminiInsight` | High |
| `src/url_parser.py` | Host allow-list validation, platform detection, ID & slug extraction | High |
| `src/cache.py` | SQLite cache for fetched `ProductBundle`s and `GeminiInsight`s | High |
| `src/fetchers/base.py` | Abstract `ReviewFetcher` contract and `FetchError` | High |
| `src/fetchers/demo_catalog.py` | Local indexed catalog reader (`data/demo_catalog/catalog.json`) | High |
| `src/fetchers/live_api.py` | Future adapter slot for approved commercial/seller review APIs | Medium |
| `src/aspects.py` | Fashion, Electronics, Home & Kitchen, Beauty & General driver taxonomies | High |
| `src/nlp.py` | Text normalization + `vaderSentiment` polarity scoring + keyword cleaning | High |
| `src/analyzer.py` | Mismatch detection, driver counts, Trust Score & `GOOD`/`AVERAGE`/`WASTE` verdict | High |
| `src/gemini_insights.py` | Compact batched Gemini Free API summary + deterministic fallback | High |
| `src/visuals.py` | 5 Matplotlib/Seaborn/WordCloud chart builders | High |
| `data/demo_catalog/catalog.json` | 6 multi-domain products (20–25 reviews each) across Amazon/Flipkart/Meesho | High |
| `tests/test_url_parser.py` | 7 URL parsing unit tests | Medium |
| `tests/test_analyzer.py` | 3 category/aspect/verdict/fallback integration tests | Medium |

## Technical Debt

- [ ] No live `GEMINI_API_KEY` test captured yet.
- [ ] Demo catalog uses curated representative reviews; swap/expand with public Kaggle CSV datasets for final college presentation figures.
- [ ] Aspect matching is regex keyword-based (misses complex phrasing, sarcasm, and Hinglish).
- [ ] Visual browser screenshot verification pending (only headless `AppTest` completed so far).

---

*Last updated: 2026-12-21*
