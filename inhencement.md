# Sentify — Version History & Enhancements

A complete record of what changed in every version of **Sentify** (newest first).

---

## `v1.0.5` — 2026-12-22 *(Latest)*
**Theme:** Scroll-to-Searching Feedback

### Enhancements
- **Instant Scroll to Searching (`app.py`):** Tapping **Analyze Product** now immediately scrolls smoothly down to the `#sentify-searching` anchor (right above the fetching/analyzing spinner), extracted into a shared `_scroll_to_element()` helper also used for `#sentify-results`.

---

## `v1.0.4` — 2026-12-22
**Theme:** Pure Live Link-Only App, Polished Venom Animations & Always-Fresh Data

### Changes
1. **Removed Quick Demo Products:** Removed demo product buttons, `IndexedCatalogAdapter` runtime wiring from `app.py`, and demo grid placeholders from the native Android skeleton loader (`activity_main.xml`).
2. **Clean Input Placeholder:** Set the product-link input placeholder strictly to **`ENTER THE LINK`**.
3. **Amazon & Flipkart Only:** Removed Meesho references everywhere across the codebase, docs, and catalog.
4. **Animations Paired with Venom Buttons:** Added flowing gradient hero (`heroFlow`), smooth card entrance (`sentifyFadeUp`), hover lift + teal glow on verdict/KPI/insight cards, and `z-index: 2` layering so button venom sheen sweeps cleanly behind button text.
5. **Always-Fresh Database & App Loads (No Swipe-to-Refresh):** Enabled SQLite `WAL` mode + `10s` timeout in `src/cache.py` (reads directly from DB on every request, zero in-memory row cache), plus Android `LOAD_NO_CACHE`, `clearCache(true)`, `clearHistory()`, and a cache-busting launch URL (`?_t=<timestamp>`) in `MainActivity.kt` (`versionCode 7`) so every new user immediately sees updates without refreshing or swipe-to-refresh.

---

## `v1.0.3` — 2026-12-22
**Theme:** Clean Android Scrolling & Standard Versioning

### Enhancements
- **Removed Pull-to-Refresh Wrapper (`MainActivity.kt`, `activity_main.xml`):** Removed `SwipeRefreshLayout` so scrolling inside charts, tables, and reviews stays completely smooth while preserving the `0ms` native skeleton loading screen and `LOAD_NO_CACHE` fresh startup loading (`versionCode 6`).
- **Versioning Protocol & Sync (`ae89289`):** Saved SemVer (`VERSION` `1.0.3`) and Android `versionCode` increment rules in `PROJECT_RULES.md`, `.gemini/GEMINI.md`, and `.gsd/DECISIONS.md` (`DEC-009`).

---

## `v1.0.2` — 2026-12-22
**Theme:** Reliable External Links, APK Downloads & Interactive Button Animations

### Enhancements
- **Native Android External Link & Fresh Cache Handling (`edbbda2`, `ad50ff7`):** Added Android 11+ `<queries>` intent visibility (`https`/`http`), `DownloadListener`, `onCreateWindow`, `LOAD_NO_CACHE` + `clearCache(true)`, and pull-down `SwipeRefreshLayout` in `MainActivity.kt` so APK downloads, social buttons, and latest server updates load immediately.
- **Native Skeleton Loading Screen (`MainActivity.kt`):** Shows a pulsing skeleton UI matching Sentify's hero, URL input, and demo grid immediately at 0ms on launch (with `"Waking up server..."` status after 4.5s) and cross-fades cleanly once Streamlit mounts.
- **Venom Button Animations (`ef3f3d3`):** Added glossy sheen sweep, dark-navy-to-teal hover/active ink morph, radial tap ripple pulse, and press-scale feedback across all buttons and modal links (with `prefers-reduced-motion` support).
- **Automatic Update Prompt (`42f1b2d`):** Detects users still opening the legacy `v1.0.0` app and displays a centered **Update Available** popup with a direct APK download button instead of the Welcome popup.
- **Focused Results UX:** Hides **Quick Demo Product Links** as soon as a product link is entered (with a `↩ Clear Link & Show Demo Products` reset button) and smoothly auto-scrolls directly to the results section once analysis completes.

### Fixes
- **Iframe Sandbox Link Compatibility (`77b955c`, `75615d1`, `2bf28bd`):** Tested `target="_self"` / `target="_top"` / `target="_blank"` behavior inside sandboxed mobile WebViews and settled on real HTML `<a target="_blank" rel="noopener noreferrer">` links pointing to direct `v1.0.1` release assets.
- **Cleaner Update Modal (`75615d1`):** Replaced the visible release link/copy box with a hidden-URL **`📋 Copy Link`** button (with venom animation + Clipboard API / `execCommand` fallback) that switches to **`✅ Copied! Paste it in your browser`** once copied successfully.

---

## `v1.0.1` — 2026-12-22
**Theme:** End-User UI Polish & Clean Container Deployment (No Hosting Badge)

### Enhancements
- **Containerized Deployment (`414bd5a`, `be991eb`):** Added `Dockerfile` (non-root `uid 1000`, dynamic port, `/_stcore/health` check), `.dockerignore`, and `render.yaml` (`region: singapore`) to run Sentify independently without the bottom-right *"Hosted with Streamlit"* badge.
- **Android App Switched to New Server (`f8fed1c`, `f195e9a`):** Updated `MainActivity.kt` (`versionCode 2`, `v1.0.1`) to load `https://sentify-1qxm.onrender.com/`.
- **Clean Consumer UI (`b39cd61`):** Removed the API-key sidebar so end users only see the single product-link input; all configuration now lives strictly server-side.
- **Welcome & Support Popup (`20f1c84`, `c36d86b`, `c671ed6`):**
  - Added a once-per-session popup with **Instagram**, **GitHub**, and **LinkedIn** links plus a **`💙 Support Us`** button to reopen it anytime.
  - Centered vertically & horizontally with wider mobile edge padding.
  - Rewrote copy to warmly greet arriving users (*"Welcome to Sentify"* / *"Hey, welcome aboard! 👋"* / *"Get Started →"*).
- **Focused Documentation & Clean Chrome (`b77145a`, `b2578f4`):** Rewrote `README.md` to focus strictly on Sentify, removed hosting mentions from release notes, and hid default header/menu/footer chrome via CSS.

---

## `v1.0.0` — 2026-12-21
**Theme:** Initial Release — URL-Only Analyzer, Live Fetching & Android APK

### Core Features (`cc9819f`, `4046510`)
- **URL-Only Analysis Pipeline:** Paste an Amazon or Flipkart product link → detect platform & product ID → fetch reviews → clean text → score sentiment → flag rating-vs-text mismatches → tag complaint drivers → generate **`GOOD` / `AVERAGE` / `WASTE`** verdict with Trust Score (`0–100`).
- **Multi-Domain Support:** Automatic category detection & tailored complaint/praise drivers for **Fashion & Apparel**, **Electronics & Audio**, **Home & Kitchen**, **Beauty & Personal Care**, and **General E-Commerce**.
- **Interactive Dashboard:** Sentiment share donut chart, `1★–5★` rating distribution bar chart, rating-vs-sentiment mismatch heatmap, top complaint drivers chart, positive/negative word clouds, mismatch explorer, and filterable review table.
- **Offline Demo Catalog & Caching:** 6 pre-indexed products spanning `GOOD`, `AVERAGE`, and `WASTE` verdicts plus local SQLite caching.
- **Automated Test Suite:** 16 unit & integration tests covering URL parsing, multi-domain aspects, verdicts, live API parsing, and error handling.

### Fixes & Deployment (`e6ef702`, `1a28325`, `1730fd2`, `06319e0`, `171ddce`)
- **Flipkart Review Parsing Fix (`e6ef702`):** Read real customer review objects from top-level `user_reviews` (avoiding the `int` review count in `product_results.reviews`) and added `iso_date` + category hint support.
- **Active AI Model Update (`e6ef702`):** Updated default summary model to `gemini-3.1-flash-lite` after `gemini-2.5-flash` returned `404` for new keys.
- **Mobile & Cloud Readiness (`1a28325`, `1730fd2`):** Added light-mode theme config (`.streamlit/config.toml`), secrets loading, and mobile-responsive CSS.
- **Android APK Wrapper (`06319e0`, `171ddce`):** Created the Kotlin Android WebView app (`minSdk 26`, `compileSdk 35`) with adaptive launcher icon, offline retry UI, and automated cloud APK builds.
