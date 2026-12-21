# Technology Stack

> Generated during GSD Mission Control onboarding on 2026-12-21

## Runtime

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.13.9 (`.venv`) | Core runtime |
| Streamlit | 1.68.0 | Web UI framework (uses `width="stretch"`) |
| SQLite | stdlib `sqlite3` | Local product & AI insight cache (`data/sentify_cache.db`) |

## Core Dependencies (`requirements.txt`)

| Package | Installed Version | Purpose |
|---------|-------------------|---------|
| `streamlit` | 1.68.0 | Dashboard UI |
| `pandas` | 3.1.2 | Review dataframe & crosstabs |
| `numpy` | 2.5.5 | Numerical utilities |
| `vaderSentiment` | 3.3.2 | Offline-safe polarity scoring |
| `nltk` | 3.10.4 | Optional NLP ecosystem dependency |
| `matplotlib` | 3.11.2 | Base charting engine (`Agg` backend) |
| `seaborn` | 0.13.2 | Rating-vs-sentiment heatmap |
| `wordcloud` | 1.9.6 | Positive/negative word clouds |
| `python-dotenv` | 1.2.4 | `.env` loading |
| `google-genai` | 3.12.0 | Gemini Free API SDK |
| `pytest` | 9.2.0 | Unit & integration tests |

## Configuration

| Variable | Purpose | Location |
|----------|---------|----------|
| `GEMINI_API_KEY` | Optional free Google AI Studio API key for AI summaries | `.env` or Streamlit sidebar |
| `GEMINI_MODEL` | Model selector (default `gemini-2.5-flash`) | `.env` or Streamlit sidebar |
| `SENTIFY_CACHE_DB` | SQLite cache path (default `data/sentify_cache.db`) | `.env` |

## Commands (Windows PowerShell)

- Run app: `.\.venv\Scripts\streamlit.exe run app.py`
- Run tests: `.\.venv\Scripts\pytest.exe -v`

---

*Last updated: 2026-12-21*
