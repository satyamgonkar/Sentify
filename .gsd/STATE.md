---
updated: 2026-12-21T15:43:00+05:30
---

# Project State

## Current Position

**Milestone:** Sentify v1.0 (Minor Project MVP)
**Phase:** 5 - Live Verification, Real Datasets & Deck Polish
**Status:** live (Deployed to Streamlit Community Cloud!)
**Live URL:** https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/
**Plan:** Ready for Android install & optional Plan 5.3 (real Kaggle dataset + slide polish)

## Last Action

User deployed Sentify live on **Streamlit Community Cloud** at `https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/`.

## Completed & Verified (Proof)

- **Live Cloud URL:** `https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/`
- **GitHub Repo:** `https://github.com/satyamgonkar/Sentify.git` (`main`, latest deploy commit `1a28325`)
- `.\.venv\Scripts\pytest.exe -v` → **16 passed in 1.30s**
- `AppTest` → **`CLOUD_READY_APPTEST_OK`** (0 exceptions)
- Live Flipkart SerpApi fetch (`RCTHC7G3GZGYQMNU`) → **`GOOD`**, `trust=86.1`, cached in SQLite
- Live Gemini Free API (`gemini-3.1-flash-lite`) → **`source=gemini_ai`**

## Next Steps

1. Open `https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/` on Android Chrome → **⋮ → Add to Home screen**.
2. Test a live Flipkart link (`RCTHC7G3GZGYQMNU`) and a live Amazon `/dp/<ASIN>` link on the cloud app to confirm Secrets are active.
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

- Waiting on user's `SERPAPI_KEY` to run an actual live Flipkart/Amazon fetch (mocked tests pass).
- External limit: Meesho is not natively supported by SerpApi.

## Concerns

- Live SerpApi response schemas can vary slightly across individual product pages (e.g., listings with zero text reviews or summary-only reviews); fallback parsers handle both `authors_reviews` and `summary.text`.
- Consider rotating your Gemini key later if `.env.example` was ever shared before being scrubbed.

## Session Context

- **Always read `.gsd/STATE.md`, `.gsd/ROADMAP.md`, and `.gsd/TODO.md` at session start before making changes.**
- Virtual environment: `p:\Sentify\.venv` (Python 3.13.9, Streamlit 1.68.0).
