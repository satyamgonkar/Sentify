# REQUIREMENTS.md

| ID | Requirement | Source | Status |
|----|-------------|--------|--------|
| REQ-01 | Parse & validate Amazon, Flipkart, and Meesho URLs into platform, product ID, and title hint without fetching arbitrary URLs | SPEC Goal 1 | Complete |
| REQ-02 | Pluggable `ReviewFetcher` interface with `IndexedCatalogAdapter` (6 products), `LiveAPIAdapter` stub, and SQLite cache | SPEC Goal 1 & 4 | Complete |
| REQ-03 | Multi-domain aspect taxonomies covering Fashion, Electronics, Home & Kitchen, Beauty, and General fallback | SPEC Goal 2 | Complete |
| REQ-04 | VADER sentiment scoring (`Positive` / `Neutral` / `Negative`), rating-vs-text mismatch detection, and Trust Score verdict (`GOOD` / `AVERAGE` / `WASTE`) | SPEC Goal 2 & 3 | Complete |
| REQ-05 | Single batched Gemini Free API summary with SQLite caching and deterministic rule-based fallback | SPEC Goal 4 | Complete (offline fallback verified; live key pending) |
| REQ-06 | Free Streamlit UI with URL-only input, demo product chips, KPI cards, AI guidance, 5 charts, mismatch explorer, and review table | SPEC Goal 1 & 4 | Complete |
| REQ-07 | Live smoke test with real `GEMINI_API_KEY` and visual browser preview | SPEC Success Criteria | Pending |
| REQ-08 | Expand catalog with Kaggle real product-review CSVs & update Slide 6 results + Slide 9 Limitations | SPEC Success Criteria | Pending |
