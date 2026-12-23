---
updated: 2026-12-23T22:52:00+05:30
---

# Project State

## Current Position

**Milestone:** Sentify v1.0 (Minor Project MVP)
**Version:** `1.0.5` (Web) / `1.0.4` (`versionCode 7`, Android APK)
**Phase:** 7 - Badge-Free Container Hosting & Polish
**Status:** live & maintained (Render auto-deploy `commit`, GitHub Actions CI + APK release workflows active)
**Live URL:** https://sentify-1qxm.onrender.com
**APK Releases URL:** https://github.com/satyamgonkar/Sentify/releases/latest
**Plan:** Verify live Amazon URL, CI workflow run, and physical Android APK behavior

## Last Action

Completed 5-commit quality & CI sprint on `main`:
1. Added SQLite WAL cache unit tests (`tests/test_cache.py`, `63de160`).
2. Added NLP & analyzer edge-case tests (`tests/test_nlp.py`, `c166429`).
3. Extracted CSS, host check, Copy Link JS, and scroll helpers into `src/ui.py` (`f3d7b9a`).
4. Added GitHub Actions `pytest` CI workflow (`.github/workflows/test.yml`, `97e9f45`).
5. Restored `.gsd/TODO.md` and synced `.gsd/ARCHITECTURE.md`, `.gsd/STACK.md`, and `.gsd/STATE.md`.

## Completed & Verified (Proof)

- `.\.venv\Scripts\pytest.exe -v` → **25 passed in 2.18s** (`test_url_parser`: 6, `test_live_api`: 6, `test_analyzer`: 3, `test_cache`: 5, `test_nlp`: 5)
- `AppTest` after `src/ui.py` refactor → **`REFACTOR_APPTEST_OK placeholder= 'ENTER THE LINK' buttons= 3`** (0 exceptions)
- Live Render server (`https://sentify-1qxm.onrender.com/_stcore/health`) → **`HTTP 200 ok`**
- Live Flipkart SerpApi fetch (`RCTHC7G3GZGYQMNU`) + `gemini-3.1-flash-lite` summary previously verified end-to-end
- GitHub Repo: `https://github.com/satyamgonkar/Sentify.git` (`main`, zero secrets tracked)

## Next Steps

1. Confirm GitHub Actions `Sentify Tests` workflow runs green on `main`.
2. Test one live Amazon `/dp/<ASIN>` link on Render to verify live Amazon schema parity.
3. Verify `v1.0.4` Android APK on physical device (skeleton loader, venom buttons, scroll-to-searching, scroll-to-results).
4. Optional: sync college presentation files in `documentation/` (untracked locally).

## Active Decisions

| Decision | Choice | Made | Affects |
|----------|--------|------|---------|
| DEC-001 | URL-only input flow (Amazon & Flipkart only) | 2026-12-21 | `app.py`, `src/url_parser.py` |
| DEC-002 | Pluggable `ReviewFetcher` (no unauthorized scraping) | 2026-12-21 | `src/fetchers/` |
| DEC-003 | Free Streamlit UI + Gemini Free API (`gemini-3.1-flash-lite` + fallback) | 2026-12-21 | `app.py`, `src/gemini_insights.py` |
| DEC-004 | Multi-domain aspect taxonomies (Fashion + General E-Commerce) | 2026-12-21 | `src/aspects.py` |
| DEC-005 | `vaderSentiment` (zero-download offline safe; unused `nltk` removed) | 2026-12-21 | `src/nlp.py`, `requirements.txt` |
| DEC-006 | SerpApi free tier (250/mo) for live Amazon & Flipkart + SQLite WAL cache | 2026-12-21 | `src/fetchers/live_api.py`, `src/cache.py` |
| DEC-007 | Android WebView APK built via GitHub Actions | 2026-12-21 | `android/`, `.github/workflows/build-apk.yml` |
| DEC-008 | Remove end-user API key sidebar (server-side secrets only) | 2026-12-22 | `app.py`, `src/ui.py` |
| DEC-009 | SemVer (`VERSION`) + Android `versionCode` increment protocol | 2026-12-22 | `PROJECT_RULES.md`, `.gemini/GEMINI.md` |

## Blockers

- None for local development or automated tests.

## Concerns

- Render free tier uses an ephemeral disk (cache resets on container restart/redeploy) and sleeps after 15 min idle (~30–50s wake).
- `st.components.v1.html` in `src/ui.py` is deprecated after `2026-06-01` (migrate to `st.iframe`).
- Live Amazon `/dp/<ASIN>` endpoint has not yet been tested against a live SerpApi call (mocked tests pass).

## Session Context

- **Always read `.gsd/STATE.md`, `.gsd/ROADMAP.md`, and `.gsd/TODO.md` at session start before making changes.**
- Follow the **Versioning & Release Protocol** in `PROJECT_RULES.md` (no bump needed for tests/CI/docs-only commits).
- Virtual environment: `p:\Sentify\.venv` (Python 3.13.9, Streamlit 1.68.0).
