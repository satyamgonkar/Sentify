# JOURNAL.md — Session Log

## 2026-12-21 — Session 1: Initial MVP Build & GSD Onboarding

### Accomplished
- Analyzed 10-slide minor project deck (*E-Commerce Product Sentiment & Rating Analyzer*, BGI Mandideep).
- Finalized URL-only, Streamlit, Gemini Free API, multi-domain plan (`Fashion` + `Electronics` + `Home & Kitchen` + `Beauty` + `General`).
- Built complete application across `app.py`, `src/` (11 modules), `data/demo_catalog/catalog.json` (6 products), `tests/` (10 tests), `README.md`, `requirements.txt`, `.env.example`, `pytest.ini`.
- Installed `.venv` (Python 3.13.9, Streamlit 1.68.0, `google-genai` 3.12.0, `pandas`, `vaderSentiment`, `matplotlib`, `seaborn`, `wordcloud`, `pytest`).
- Migrated deprecated `use_container_width=True` to `width="stretch"` in `app.py`.
- Verified empirically:
  - `.\.venv\Scripts\pytest.exe -v` → `10 passed in 2.29s`
  - Chart + SQLite cache smoke test → `SMOKE_OK` across all 6 products
  - Streamlit `AppTest` → `STREAMLIT_CLEAN_OK dataframes= 2` (0 exceptions, 0 warnings)
- Onboarded project into GSD Mission Control (`.gsd/` state files + updated `.gemini/GEMINI.md` resume protocol + `.gitignore`).

### Next Session Starting Point
Read `.gsd/STATE.md` and `.gsd/TODO.md`, then proceed with Phase 5 (live preview/screenshot, real `GEMINI_API_KEY` test, optional Kaggle CSV import, and slide updates).

## 2026-12-21 — Session 1 (continued): Wired SerpApi Live Fetching
- Implemented `LiveAPIAdapter` with SerpApi (`engine=amazon_product` and `engine=flipkart_product`) in `src/fetchers/live_api.py`.
- Added `SERPAPI_KEY` input and `Refetch live reviews` option in `app.py` sidebar, plus `SERPAPI_KEY=` in `.env.example`.
- Added 6 mocked HTTP tests in `tests/test_live_api.py`.
- Verified `pytest -v` (`16 passed in 1.62s`) and Streamlit `AppTest` (`STREAMLIT_SERPAPI_OK errors= 1`).
- Logged `DEC-006` and updated `.gsd/STATE.md` and `.gsd/ROADMAP.md`.

## 2026-12-21 — Session 1 (final): Live Deploy on Streamlit Community Cloud
- Fixed live Flipkart `user_reviews` parsing bug + switched default Gemini model to `gemini-3.1-flash-lite` (`e6ef702`).
- Added `.streamlit/config.toml`, `st.secrets` support, mobile CSS, and deploy guide (`1a28325`).
- Deployed live at `https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/`.
- Built Kotlin Android WebView wrapper (`android/`) + GitHub Actions workflow (`06319e0`); **Build Sentify Android APK** succeeded green on first run and published `Sentify.apk` to `https://github.com/satyamgonkar/Sentify/releases/latest`.

## 2026-12-22 — Session 2: End-User Polish & Badge-Free Render Migration
- Rewrote `README.md` focused solely on Sentify (no third-party tool mentions or hosting URLs).
- Removed API-key sidebar from `app.py` (`DEC-008`), added centered mobile-spaced *"Welcome to Sentify"* popup with Instagram, GitHub & LinkedIn links.
- Added `Dockerfile`, `.dockerignore`, and `render.yaml` Blueprint (`region: singapore`).
- Deployed live badge-free container at `https://sentify-1qxm.onrender.com` (`/_stcore/health` → `HTTP 200 ok`).
- Updated `MainActivity.kt` & workflow to **`v1.0.1` (`versionCode 2`)**; GitHub Actions APK build succeeded **green ✅**.
