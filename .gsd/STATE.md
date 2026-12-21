---
updated: 2026-12-21T15:48:00+05:30
---

# Project State

## Current Position

**Milestone:** Sentify v1.0 (Minor Project MVP)
**Phase:** 6 - Android APK Distribution
**Status:** executing (Android WebView wrapper & GitHub Actions workflow created and pushed!)
**Live URL:** https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/
**APK Releases URL:** https://github.com/satyamgonkar/Sentify/releases/latest
**Plan:** Verify GitHub Actions cloud APK build finishes green

## Last Action

Created lightweight Kotlin Android WebView wrapper (`android/`) + adaptive Navy/Teal launcher icon + offline retry screen + `.github/workflows/build-apk.yml` to build and publish `Sentify.apk` to GitHub Releases automatically (`DEC-007`).

## Completed & Verified (Proof)

- **Live Cloud URL:** `https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/`
- **GitHub Repo:** `https://github.com/satyamgonkar/Sentify.git` (`main`)
- `.\.venv\Scripts\pytest.exe -v` → **16 passed in 1.30s**
- `AppTest` → **`CLOUD_READY_APPTEST_OK`** (0 exceptions)
- Live Flipkart SerpApi fetch (`RCTHC7G3GZGYQMNU`) → **`GOOD`**, `trust=86.1`, cached in SQLite
- Live Gemini Free API (`gemini-3.1-flash-lite`) → **`source=gemini_ai`**

## Next Steps

1. Check GitHub **Actions → Build Sentify Android APK** run completes green (~2–3 mins after push).
2. Share `https://github.com/satyamgonkar/Sentify/releases/latest` (or a QR code) so anyone on Android can download and install `Sentify.apk`.
3. Optional: add real Kaggle dataset reviews to `catalog.json` and update Slide 6/9 (Plan 5.3).

## Active Decisions

| Decision | Choice | Made | Affects |
|----------|--------|------|---------|
| DEC-001 | URL-only input flow (no CSV/paste UI) | 2026-12-21 | `app.py`, `src/url_parser.py` |
| DEC-002 | Pluggable `ReviewFetcher` (Indexed demo catalog + `LiveAPIAdapter`, no scraping) | 2026-12-21 | `src/fetchers/` |
| DEC-003 | Free Streamlit UI + Gemini Free API (1 batched call + offline fallback) | 2026-12-21 | `app.py`, `src/gemini_insights.py` |
| DEC-004 | Multi-domain aspect taxonomies (Fashion + Electronics + Home & Kitchen + Beauty + General) | 2026-12-21 | `src/aspects.py`, `catalog.json` |
| DEC-005 | Python 3.13 `.venv` + `vaderSentiment` (zero-download offline safe) | 2026-12-21 | `src/nlp.py`, `requirements.txt` |
| DEC-006 | SerpApi free tier (250/mo) for live Amazon & Flipkart URL fetching + SQLite cache | 2026-12-21 | `src/fetchers/live_api.py`, `app.py` |

## Blockers

- Waiting on user's `SERPAPI_KEY` to run an actual live Flipkart/Amazon fetch (mocked tests pass).
- External limit: Meesho is not natively supported by SerpApi.

## Concerns

- Live SerpApi response schemas can vary slightly across individual product pages (e.g., listings with zero text reviews or summary-only reviews); fallback parsers handle both `authors_reviews` and `summary.text`.
- Consider rotating your Gemini key later if `.env.example` was ever shared before being scrubbed.

## Session Context

- **Always read `.gsd/STATE.md`, `.gsd/ROADMAP.md`, and `.gsd/TODO.md` at session start before making changes.**
- Virtual environment: `p:\Sentify\.venv` (Python 3.13.9, Streamlit 1.68.0).
