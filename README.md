# Sentify — E-Commerce Product Sentiment & Rating Analyzer

**Live App:** [sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app](https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/)

A URL-first **Streamlit** minor project (BGI Mandideep) that analyzes e-commerce product reviews across **Fashion & Apparel**, **Electronics**, **Home & Kitchen**, and **Beauty / General E-Commerce**.

## Pipeline
`Paste Product Link → Detect Platform → Fetch Reviews → Clean & Score (VADER) → Flag Mismatches → Tag Complaint Drivers → Visualize → Verdict (GOOD / AVERAGE / WASTE)`

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
copy .env.example .env
```

Add your optional free **Gemini API key** (from [Google AI Studio](https://aistudio.google.com/app/apikey)) into `.env` (or paste it in the Streamlit sidebar) to enable AI-generated verdict explanations, strengths/concerns, buying advice, and mismatch interpretation. Without a key, Sentify automatically uses a fast rule-based fallback.

## Run
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

## Run Tests
```powershell
.\.venv\Scripts\pytest.exe -v
```

## Important Reality Check
Amazon, Flipkart, and Meesho do **not** provide free public review-text APIs, and unauthorized scraping violates their terms. The **Gemini Free API** also cannot scrape blocked product pages directly. Therefore:
- Quantitative charts and verdicts are computed strictly from the **indexed local catalog** (`data/demo_catalog/catalog.json`) keyed by real-format product URLs (zero fabricated numbers).
- **`src/fetchers/live_api.py`** provides a clean adapter slot to plug in an approved/licensed review API later without changing the UI or NLP pipeline.
- **SQLite caching** (`data/sentify_cache.db`) keeps repeat analyses fast and preserves Gemini free-tier quota.

## Deploy Free & Install on Android (Streamlit Community Cloud)
1. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
2. Click **Create app** → select repository `satyamgonkar/Sentify`, branch `main`, main file `app.py`.
3. Open **Advanced settings → Secrets** and add:
   ```toml
   SERPAPI_KEY = "your_serpapi_key"
   GEMINI_API_KEY = "your_gemini_key"
   GEMINI_MODEL = "gemini-3.1-flash-lite"
   ```
4. Click **Deploy**.
5. Open your live `.streamlit.app` link in **Chrome on Android → ⋮ → Add to Home screen** to install it like an app!

## Downloadable Android APK (`Sentify.apk`)
Every push to `android/` or `.github/workflows/build-apk.yml` automatically builds an installable **`Sentify.apk`** via GitHub Actions and publishes it to **GitHub Releases**:
- Download page: `https://github.com/satyamgonkar/Sentify/releases/latest`
- No API keys are stored inside the APK (it securely wraps the live Streamlit Cloud app).
- Users tap `Sentify.apk`, allow **Install unknown apps** if prompted, and launch **Sentify**.

## Known Limitations
- Keyword-based aspect tagging may miss subtle phrasing compared to fine-tuned transformers.
- VADER is strongest on English reviews; sarcasm and Hinglish/non-English reviews can be misclassified.
- Live URL review fetching requires an approved commercial or seller API.
