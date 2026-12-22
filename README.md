# Sentify — E-Commerce Product Sentiment & Rating Analyzer

> Turn thousands of misleading star ratings and product reviews into one clear **`GOOD` / `AVERAGE` / `WASTE`** verdict.

**Try Sentify:**
- **Web App:** [Open Sentify](https://sentify-5f4hyb5urgz9b5mjtyjcfn.streamlit.app/)
- **Android App:** [Download `Sentify.apk`](https://github.com/satyamgonkar/Sentify/releases/latest)

---

## Why Sentify?

Shoppers cannot read thousands of reviews before buying a product, and **star ratings alone can mislead** — a `4.2★` product may still hide serious complaints about size, fabric quality, battery drain, leakage, or late delivery.

**Sentify** analyzes both **review text** and **star ratings** together to expose hidden issues, highlight what buyers actually praise or complain about, and produce a simple, explainable recommendation.

---

## Key Features

- **Single Product-Link Input** — Paste an Amazon, Flipkart, or Meesho product URL to detect the platform and product ID automatically.
- **Sentiment Classification** — Labels every review as **Positive**, **Neutral**, or **Negative** with polarity scoring.
- **Rating vs. Text Mismatch Detection** — Flags suspicious or contradictory reviews (e.g., a `5★` rating with negative review text, or a `1★` rating praising the product).
- **Multi-Domain Complaint Drivers** — Automatically detects the product category and tracks domain-specific dissatisfaction themes across both **Fashion** and **General E-Commerce**.
- **Explainable Verdict & Trust Score** — Combines text sentiment (`60%`) and star rating (`40%`) into a `0–100` Trust Score and assigns a clear **`GOOD`**, **`AVERAGE`**, or **`WASTE`** verdict with plain-English reasoning.
- **Visual Analytics Dashboard** — Sentiment share donut chart, `1★–5★` rating distribution bar chart, rating-vs-sentiment mismatch heatmap, complaint drivers breakdown, and positive/negative word clouds.
- **Web & Android Ready** — Accessible on desktop/mobile browsers and installable on Android via `Sentify.apk`.
- **Smart Local Caching** — Stores analyzed results locally for fast repeat lookups.

---

## How Sentify Works

```text
Paste Product Link
   → 1. Validate URL & detect platform / product ID
   → 2. Load product review data
   → 3. Clean & preprocess review text
   → 4. Score sentiment & classify (Positive / Neutral / Negative)
   → 5. Compare text sentiment against star ratings (mismatch check)
   → 6. Tag complaint & praise drivers by category
   → 7. Visualize distributions, heatmap, drivers & word clouds
   → 8. Compute Trust Score & Verdict (GOOD / AVERAGE / WASTE)
```

---

## Supported Categories

| Category | Key Drivers Tracked |
|---|---|
| **Fashion & Apparel** | Size / Fit, Quality & Fabric, Colour Mismatch, Stitching & Durability, Delivery & Packaging |
| **Electronics & Audio** | Battery & Charging, Performance & Bugs, Sound / Display, Build Quality, Delivery & Packaging, Value for Money |
| **Home & Kitchen** | Build & Material, Leakage & Insulation, Durability & Ease of Use, Size / Capacity, Delivery & Packaging |
| **Beauty & Personal Care** | Effectiveness / Results, Skin Reaction & Safety, Texture & Fragrance, Packaging & Authenticity, Delivery & Transit |
| **General E-Commerce** | Quality & Build, Performance & Usability, Accuracy vs Description, Delivery & Packaging, Price & Value, Customer Support |

---

## Verdict System

| Verdict | Criteria | Meaning |
|---|---|---|
| **GOOD** | Trust Score ≥ 65 and Negative share < 25% | Positive sentiment aligns strongly with ratings. |
| **AVERAGE** | Trust Score 45–64 (or higher score with notable negative share) | Decent stars, but recurring complaints worth reviewing. |
| **WASTE** | Trust Score < 45 or Negative share ≥ 45% | High buyer dissatisfaction; risky purchase. |

---

## Project Structure

```text
Sentify/
├── app.py                   # Web dashboard UI & analysis workflow
├── src/
│   ├── models.py            # Core data models
│   ├── url_parser.py        # Platform detection & product ID extraction
│   ├── cache.py             # Local SQLite caching layer
│   ├── fetchers/            # Pluggable review data adapters & sample catalog
│   ├── aspects.py           # Multi-domain complaint & praise taxonomies
│   ├── nlp.py               # Text preprocessing & sentiment scoring
│   ├── analyzer.py          # Mismatch detection, drivers & verdict engine
│   ├── gemini_insights.py   # Executive summary & recommendation builder
│   └── visuals.py           # Charts, heatmap & word cloud generators
├── data/demo_catalog/       # Sample multi-domain product catalog
├── android/                 # Android mobile app wrapper
└── tests/                   # Automated unit & integration tests
```

---

## Run Locally

```bash
git clone https://github.com/satyamgonkar/Sentify.git
cd Sentify
python -m venv .venv
```

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\streamlit.exe run app.py
```

**Run Tests:**
```powershell
.\.venv\Scripts\pytest.exe -v
```

---

## Limitations & Future Scope

**Current Limitations**
- Sarcasm, slang, and mixed-language (e.g., Hinglish) reviews can reduce sentiment accuracy.
- Keyword-based aspect tagging may miss subtle phrasing compared to context-aware language models.
- Automated review access depends on each platform's availability and terms.

**Future Scope**
- Multilingual review analysis
- Complaint trend prediction over time
- Automated periodic product feedback reports
- Interactive feedback assistant

---

## Team — Minor Project (BGI Mandideep)

- **Satyam Gonkar**
- **Pratham Thakur**
- **Priya Lowanshi**
- **Rajnandani Rajput**
