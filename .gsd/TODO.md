# TODO.md — Active Backlog

## High Priority
- [ ] Verify one live **Amazon** `/dp/<ASIN>` URL end-to-end on Render (`https://sentify-1qxm.onrender.com`).
- [ ] Confirm `Sentify.apk` (`v1.0.4`, `versionCode 7`) renders the native skeleton loader, venom animations, scroll-to-searching, scroll-to-results, and `ENTER THE LINK` placeholder on a physical Android phone.
- [ ] Check GitHub Actions `Sentify Tests` workflow runs green on `main`.

## Nice-to-Have / Future Upgrades
- [ ] Migrate `st.components.v1.html` inside `src/ui.py` to `st.iframe` (Streamlit deprecation after `2026-06-01`).
- [ ] Add CSV export button for analyzed reviews on the results dashboard.
- [ ] Move SQLite cache to persistent storage if scaling beyond single-instance free tier (Render disk resets on redeploy).
- [ ] Sync college presentation slides (`documentation/`) with final Amazon & Flipkart architecture, real screenshots on Slide 6, and Limitations list on Slide 9.

---

*Last updated: 2026-12-23*
