---
updated: 2026-12-22T12:50:00+05:30
---

# Project State

## Current Position

**Milestone:** Sentify v1.0 (Minor Project MVP)
**Phase:** 7 - Badge-Free Container Hosting & v1.0.4 Release
**Status:** releasing (`v1.0.4`, `versionCode 7` pushed — triggering Render + GitHub Actions APK build!)
**Live URL:** https://sentify-1qxm.onrender.com
**APK Releases URL:** https://github.com/satyamgonkar/Sentify/releases/latest
**Plan:** Verify `v1.0.4` GitHub Actions APK build & Render deploy turn green

## Last Action

Shipped **`v1.0.4` (`versionCode 7`)** covering all 5 user requirements:
1. Removed Quick Demo Products from `app.py` runtime and Android skeleton loader.
2. Trimmed placeholder strictly to **`ENTER THE LINK`**.
3. Verified **0** Meesho references across the entire repo (Amazon & Flipkart only).
4. Added smooth `sentifyFadeUp`, `heroFlow`, card hover glow, and `z-index: 2` text layering paired with venom button animations.
5. Enabled SQLite WAL mode + `10s` timeout (`src/cache.py`) and cache-busting cold launch (`?_t=<ms>`, `LOAD_NO_CACHE`, `clearCache`, `clearHistory`, NO `SwipeRefreshLayout`) in `MainActivity.kt` so new users always see updated DB/server state immediately.

## Completed & Verified (Proof)

- **GitHub Actions APK Build:** **Green ✅** (`https://github.com/satyamgonkar/Sentify/actions`)
- **APK Release Download:** `https://github.com/satyamgonkar/Sentify/releases/latest` (`Sentify.apk`)
- **Live Cloud URL:** `https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/`
- **GitHub Repo:** `https://github.com/satyamgonkar/Sentify.git` (`main`)
- `.\.venv\Scripts\pytest.exe -v` → **16 passed in 1.30s**
- `AppTest` → **`CLOUD_READY_APPTEST_OK`** (0 exceptions)
- Live Flipkart SerpApi fetch (`RCTHC7G3GZGYQMNU`) → **`GOOD`**, `trust=86.1`, cached in SQLite
- Live Gemini Free API (`gemini-3.1-flash-lite`) → **`source=gemini_ai`**

## Next Steps

1. Download and install `Sentify.apk` from `https://github.com/satyamgonkar/Sentify/releases/latest` on your Android phone and verify it opens Sentify cleanly.
2. Share the Releases link (or QR code) with teammates/evaluators (note: SerpApi free tier is 250 live searches/month shared across users; demo buttons & cached products cost 0).
3. Optional (Plan 5.3): Add real Kaggle dataset reviews to `catalog.json`, update Slide 6 with real screenshots, and add Limitations list to Slide 9.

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

- Waiting on user's live browser verification for updated UI behaviors on Render.

## Concerns

- Live SerpApi response schemas can vary slightly across individual product pages (e.g., listings with zero text reviews or summary-only reviews); fallback parsers handle both `authors_reviews` and `summary.text`.
- Consider rotating your Gemini key later if `.env.example` was ever shared before being scrubbed.

## Session Context

- **Always read `.gsd/STATE.md`, `.gsd/ROADMAP.md`, and `.gsd/TODO.md` at session start before making changes.**
- Virtual environment: `p:\Sentify\.venv` (Python 3.13.9, Streamlit 1.68.0).
