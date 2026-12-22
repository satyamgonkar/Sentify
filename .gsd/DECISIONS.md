# DECISIONS.md — Architecture Decision Records

## [DEC-001] URL-Only Input Flow
**Date**: 2026-12-21
**Status**: Accepted
- **Context**: Slide 8 showed CSV upload / paste reviews for prototype and URL paste for future scope; user requested implementing only the URL-paste flow.
- **Decision**: Build a single `Paste Product Link` input bar with platform/ID detection and one-click demo product links.
- **Consequences**: Cleaner UX matching final product vision; requires an indexed catalog for offline demos when no paid review API is available.

## [DEC-002] Compliant Pluggable ReviewFetcher (No Unauthorized Scraping)
**Date**: 2026-12-21
**Status**: Accepted
- **Context**: Amazon and Flipkart lack free public review-text APIs; scraping violates their ToS.
- **Decision**: Use abstract `ReviewFetcher` with `IndexedCatalogAdapter` (default), SQLite cache, and `LiveAPIAdapter` extension slot. Reject arbitrary URL fetching to avoid SSRF.
- **Consequences**: Zero ToS risk, 100% deterministic academic demos, honest UI messaging on unknown live URLs.

## [DEC-003] Free Streamlit UI + Optional Gemini Free API with Fallback
**Date**: 2026-12-21
**Status**: Accepted
- **Context**: User only has a Gemini Free API key and prefers a free Streamlit UI.
- **Decision**: Use Streamlit (`width="stretch"`) and reserve Gemini Free API for **one compact batched call** per product (executive summary, strengths/concerns, buyer guidance, mismatch note), cached in SQLite, with deterministic rule-based fallback.
- **Consequences**: Never fabricates review counts or star distributions; stays well within free-tier quotas and works completely offline without a key.

## [DEC-004] Multi-Domain Aspect Taxonomies (Fashion + General E-Commerce)
**Date**: 2026-12-21
**Status**: Accepted
- **Context**: Slide 7 focused on fashion complaints; user asked not to restrict Sentify to fashion only.
- **Decision**: Add auto-detected aspect dictionaries for `fashion`, `electronics`, `home_kitchen`, `beauty`, and `general` fallback.
- **Consequences**: Applicable across all major e-commerce categories.

## [DEC-005] Use `vaderSentiment` Instead of Corpus-Dependent Downloads
**Date**: 2026-12-21
**Status**: Accepted
- **Context**: NLTK VADER/stopwords require external downloads that can fail offline or on restricted networks.
- **Decision**: Use standalone `vaderSentiment` package + built-in stopword set in `src/nlp.py`.
- **Consequences**: Zero-setup offline execution on Windows Python 3.13.

## [DEC-006] Wire SerpApi Free Tier for Live Amazon & Flipkart Fetching
**Date**: 2026-12-21
**Status**: Accepted
- **Context**: User wants a real end-user URL-only flow with ~100+ free live lookups/month; Amazon and Flipkart have no free public review-text APIs.
- **Decision**: Implement SerpApi (`engine=amazon_product` and `engine=flipkart_product`) inside `src/fetchers/live_api.py` (250 free searches/month, no card), backed by SQLite cache so repeat checks cost 0 quota.
- **Consequences**: Live Amazon & Flipkart URLs work once `SERPAPI_KEY` is added in `.env` or the Streamlit sidebar; unauthorized scraping remains strictly excluded.

## [DEC-007] Android WebView APK Built via GitHub Actions
**Date**: 2026-12-21
**Status**: Accepted
- **Context**: User wants anyone to install Sentify on Android without Android Studio locally or exposing API keys inside an APK.
- **Decision**: Add lightweight Kotlin WebView wrapper (`android/`, `minSdk 26`, `compileSdk 35`) pointing to `https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/`, built automatically by `.github/workflows/build-apk.yml` and published to GitHub Releases as `Sentify.apk`.
- **Consequences**: Free cloud APK builds, zero secrets inside the APK, one-tap download link for Android users.

## [DEC-008] Remove End-User API Key Sidebar
**Date**: 2026-12-22
**Status**: Accepted
- **Context**: User does not want end users asked for API keys inside Sentify.
- **Decision**: Remove the entire Streamlit sidebar, hide sidebar chrome via CSS, and load keys strictly from server-side `.env` / `st.secrets`. Clean user-facing labels to `Live` / `Cached` / `Demo Catalog` and `AI Summary` / `Instant Summary`.
- **Consequences**: Clean consumer-ready URL-only UI on both Web and Android APK.

## [DEC-009] SemVer & Android `versionCode` Versioning Rule
**Date**: 2026-12-22
**Status**: Accepted
- **Context**: `VERSION` held stale starter value `1.6.0` while Android, workflow tags, `app.py`, `inhencement.md`, and `.gsd/` tracked versions separately.
- **Decision**: Standardize `MAJOR.MINOR.PATCH` in `VERSION` (synced to `1.0.2`), increment Android `versionCode` strictly by `+1` per APK build, skip bumps for docs/GSD-only edits, and enforce a multi-file sync checklist in `PROJECT_RULES.md` + `.gemini/GEMINI.md`.
- **Consequences**: Consistent version numbers across codebase, APK releases, changelog, and GSD state.

---

*Last updated: 2026-12-21*
