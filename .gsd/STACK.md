# Technology Stack

> Synced to Sentify **`v1.0.5`** on 2026-12-23

## Runtime

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.13.9 (local `.venv`) / 3.12 (Docker & CI) | Core runtime |
| Streamlit | 1.68.0 | Web UI framework (uses `width="stretch"`) |
| SQLite | stdlib `sqlite3` (WAL mode) | Local product & AI insight cache (`data/sentify_cache.db`) |
| Android / Kotlin | `minSdk 26`, `compileSdk 35`, Gradle `8.10.2` | Native WebView wrapper APK (`v1.0.4`, `versionCode 7`) |

## Core Dependencies (`requirements.txt`)

| Package | Constraint | Purpose |
|---------|------------|---------|
| `streamlit` | `>=1.40.0` | Dashboard UI |
| `pandas` | `>=2.2.0` | Review dataframe & crosstabs |
| `numpy` | `>=1.26.0` | Numerical utilities |
| `vaderSentiment` | `>=3.3.2` | Offline-safe polarity scoring |
| `matplotlib` | `>=3.9.0` | Base charting engine (`Agg` backend) |
| `seaborn` | `>=0.13.0` | Rating-vs-sentiment heatmap |
| `wordcloud` | `>=1.9.4` | Positive/negative word clouds |
| `python-dotenv` | `>=1.0.1` | `.env` loading |
| `requests` | `>=2.31.0` | SerpApi HTTP client |
| `google-genai` | `>=1.0.0` | Gemini Free API SDK (`gemini-3.1-flash-lite`) |
| `pytest` | `>=8.0.0` | Automated unit & integration test suite (25 tests) |

*(Note: Unused `nltk` dependency was removed in `ad50ff7` for faster container builds.)*

## Configuration

| Variable | Purpose | Location |
|----------|---------|----------|
| `SERPAPI_KEY` | Live Amazon & Flipkart review fetching (server-side only) | `.env` / Render env vars |
| `GEMINI_API_KEY` | Optional free Gemini key for AI summaries (server-side only) | `.env` / Render env vars |
| `GEMINI_MODEL` | Default `gemini-3.1-flash-lite` | `.env` / `render.yaml` |
| `SENTIFY_CACHE_DB` | SQLite cache path (default `data/sentify_cache.db`) | `.env` |

## Hosting & CI/CD

- **Web Server:** Docker (`Dockerfile`, non-root `uid 1000`) on Render (`render.yaml`, `region: singapore`, `autoDeployTrigger: commit`).
- **APK Releases:** `.github/workflows/build-apk.yml` (publishes `Sentify.apk` to GitHub Releases).
- **CI Tests:** `.github/workflows/test.yml` (runs `pytest -v` on push/PR to `main`).

## Commands (Windows PowerShell)

- Run app: `.\.venv\Scripts\streamlit.exe run app.py`
- Run tests: `.\.venv\Scripts\pytest.exe -v`

---

*Last updated: 2026-12-23*
