---
milestone: Sentify v1.0 (Minor Project MVP)
version: 1.0.0
updated: 2026-12-21T14:25:00+05:30
---

# Roadmap

> **Current Phase:** 7 - Badge-Free Container Hosting (Render / HF Spaces)
> **Status:** ready to deploy (`Dockerfile` + `render.yaml` pushed)

## Must-Haves (from SPEC)

- [x] URL-only input flow (Amazon, Flipkart, Meesho) with safe platform/ID parsing
- [x] Multi-domain support for both Fashion and General E-Commerce
- [x] Sentiment scoring, mismatch detection, complaint drivers, and `GOOD` / `AVERAGE` / `WASTE` verdict
- [x] Free Streamlit dashboard with 5 charts and word clouds
- [x] Gemini Free API integration with SQLite cache and rule-based offline fallback
- [x] Live Gemini API verification & browser visual screenshot verification
- [ ] Presentation slide updates (real numbers on Slide 6, Limitations on Slide 9)

---

## Phases

### Phase 1: Foundation & URL Parser
**Status:** ✅ Complete
**Objective:** Scaffold project structure, config files, core dataclasses, and safe Amazon/Flipkart/Meesho URL parser.
**Requirements:** REQ-01

**Plans:**
- [x] Plan 1.1: Project scaffold (`requirements.txt`, `.env.example`, `pytest.ini`, `src/models.py`)
- [x] Plan 1.2: Implement `src/url_parser.py` and `tests/test_url_parser.py` (7/7 tests passing)

---

### Phase 2: Fetch Layer, Cache & Multi-Domain Catalog
**Status:** ✅ Complete
**Objective:** Build pluggable `ReviewFetcher` adapters, SQLite cache, and 6-product multi-domain demo catalog.
**Requirements:** REQ-02

**Plans:**
- [x] Plan 2.1: Implement `src/cache.py`, `src/fetchers/base.py`, `src/fetchers/live_api.py`, `src/fetchers/demo_catalog.py`
- [x] Plan 2.2: Populate `data/demo_catalog/catalog.json` (Fashion, Electronics, Home & Kitchen, Beauty across Amazon, Flipkart, Meesho)

---

### Phase 3: NLP, Aspect Drivers & Verdict Engine
**Status:** ✅ Complete
**Objective:** Implement VADER sentiment scoring, multi-domain complaint drivers, mismatch flags, Trust Score verdict, and Gemini Free API layer.
**Requirements:** REQ-03, REQ-04, REQ-05

**Plans:**
- [x] Plan 3.1: Implement `src/aspects.py`, `src/nlp.py`, `src/analyzer.py`, and `tests/test_analyzer.py` (3/3 tests passing)
- [x] Plan 3.2: Implement `src/gemini_insights.py` (1 batched call + rule-based fallback)

---

### Phase 4: Streamlit UI & Visual Dashboard
**Status:** ✅ Complete
**Objective:** Build 5 Matplotlib/Seaborn/WordCloud visuals and zero-warning Streamlit URL-only dashboard with documentation.
**Requirements:** REQ-06

**Plans:**
- [x] Plan 4.1: Implement `src/visuals.py`, `app.py`, and `README.md`
- [x] Plan 4.2: Verify `pytest`, chart smoke test, SQLite cache round-trip, and Streamlit `AppTest` (migrated `use_container_width=True` -> `width="stretch"`)

---

### Phase 5: Live Verification, Real Datasets & Deck Polish
**Status:** 🔄 In Progress
**Objective:** Wire SerpApi live fetching (Amazon & Flipkart), run visual browser preview, verify live `SERPAPI_KEY` + `GEMINI_API_KEY`, optionally import Kaggle CSV datasets into `catalog.json`, and update presentation slides.
**Requirements:** REQ-07, REQ-08
**Depends on:** Phase 4

**Plans:**
- [x] Plan 5.0: Wire SerpApi (`amazon_product` & `flipkart_product`) in `src/fetchers/live_api.py`, `app.py`, `.env.example`, and `tests/test_live_api.py` (16/16 tests passing)
- [x] Plan 5.1: Prepare Streamlit Community Cloud config (`.streamlit/config.toml`, `st.secrets`, mobile CSS) & deploy guide
- [x] Plan 5.2: Verify live `SERPAPI_KEY` + `GEMINI_API_KEY` end-to-end & cache hit (Flipkart `RCTHC7G3GZGYQMNU` + `gemini-3.1-flash-lite` verified)
- [ ] Plan 5.3: Optional — import real Kaggle e-commerce review CSV dataset into `data/demo_catalog/catalog.json` and update Slide 6/9

---

### Phase 6: Android APK Distribution
**Status:** ✅ Complete
**Objective:** Ship a downloadable `Sentify.apk` built automatically via GitHub Actions so anyone can install Sentify on Android without Android Studio or exposing API keys.
**Depends on:** Phase 5

**Plans:**
- [x] Plan 6.1: Create `android/` Kotlin WebView wrapper (`minSdk 26`, `compileSdk 35`, adaptive Navy/Teal icon, offline retry UI)
- [x] Plan 6.2: Add `.github/workflows/build-apk.yml` publishing `Sentify.apk` to GitHub Releases (`v1.0.0`)
- [x] Plan 6.3: Verify GitHub Actions APK build completes green (confirmed by user 2026-12-21)

---

### Phase 7: Badge-Free Container Hosting
**Status:** 🔄 In Progress
**Objective:** Deploy Sentify inside our own Docker container (Render free tier / Hugging Face Spaces) so the external *"Hosted with Streamlit"* badge is completely gone, then point `Sentify.apk` to the new URL.
**Depends on:** Phase 6

**Plans:**
- [x] Plan 7.1: Add `Dockerfile`, `.dockerignore`, and `render.yaml` Blueprint (`region: singapore`, `healthCheckPath: /_stcore/health`)
- [ ] Plan 7.2: Deploy container on Render (enter `SERPAPI_KEY` + `GEMINI_API_KEY` privately), update `MainActivity.kt` URL, and rebuild `Sentify.apk`

---

## Progress Summary

| Phase | Status | Plans | Complete |
|-------|--------|-------|----------|
| 1 | ✅ | 2/2 | 100% |
| 2 | ✅ | 2/2 | 100% |
| 3 | ✅ | 2/2 | 100% |
| 4 | ✅ | 2/2 | 100% |
| 5 | 🔄 | 3/4 | 75% |
| 6 | ✅ | 3/3 | 100% |
| 7 | 🔄 | 1/2 | 50% |

---

## Timeline

| Phase | Started | Completed | Duration |
|-------|---------|-----------|----------|
| 1 | 2026-12-21 | 2026-12-21 | Session 1 |
| 2 | 2026-12-21 | 2026-12-21 | Session 1 |
| 3 | 2026-12-21 | 2026-12-21 | Session 1 |
| 4 | 2026-12-21 | 2026-12-21 | Session 1 |
| 5 | — | — | — |
