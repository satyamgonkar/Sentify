---
updated: 2026-12-21T15:15:30+05:30
---

# Project State

## Current Position

**Milestone:** Sentify v1.0 (Minor Project MVP)
**Phase:** 5 - Live Verification, Real Datasets & Deck Polish
**Status:** executing (Live SerpApi Flipkart fetch + Gemini AI summary verified end-to-end!)
**Plan:** Plan 5.1 / 5.3 remaining (Visual browser screenshot + optional Kaggle dataset / slide polish)

## Last Action

Fixed two real-world live bugs discovered against real APIs:
1. SerpApi `flipkart_product` returns `product_results.reviews` as an `int` count (1736), while review objects live in top-level `user_reviews` (`title`, `text`, `rating`, `author`, `iso_date`). Added `_pick_review_list()` type guard and `iso_date` support in `src/fetchers/live_api.py`.
2. `gemini-2.5-flash` returned `404 NOT_FOUND` for new keys; switched default model to verified active `gemini-3.1-flash-lite` across `src/gemini_insights.py`, `app.py`, `.env`, and `.env.example`.

## Completed & Verified (Proof)

- Live Flipkart SerpApi fetch (`RCTHC7G3GZGYQMNU`) → **`LIVE_OK: Toyco Rock Crawler 1:16 Offroad Monster RC Car | reviews=3 | verdict=GOOD | trust=86.1`** (cached in SQLite)
- Live Gemini Free API (`gemini-3.1-flash-lite`) → **`source=gemini_ai`** (*"The Toyco Rock Crawler is a well-received, budget-friendly RC car..."*)
- `.\.venv\Scripts\pytest.exe -v` → **16 passed** (updated Flipkart schema test matches real `user_reviews` response)
- GitHub push → `https://github.com/satyamgonkar/Sentify.git` (`main`, zero secrets tracked)

## Next Steps

1. Refresh/restart Streamlit and inspect the live `RCTHC7G3GZGYQMNU` dashboard in the browser (Plan 5.1).
2. Test one live Amazon `/dp/<ASIN>` URL as well to verify Amazon's live SerpApi schema end-to-end.
3. Optional: import Kaggle CSV datasets into `data/demo_catalog/catalog.json` and update Slide 6/9 (Plan 5.3).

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
