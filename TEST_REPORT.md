# Folio v3.2 test report

- 24 automated pytest tests passed on temporary SQLite databases, including a new regression test for one-time replacement of the stored formal portrait while preserving other data and subsequent owner edits.
- Python compilation and service worker JavaScript syntax checks passed.
- Chromium offline rendering of actual FastAPI responses: Home at 1440, 768 and 390px, Résumé at 1440px; image loading and horizontal overflow checked. CSS and photo responses embedded for these previews; not a live server browser test.
- Original supplied transparent portrait used; disconnected alpha noise cleaned, CV photo composited on slate background. No generated mockup used. Existing résumé layout and content remain unchanged. No new dependencies or database tables.
- Not tested: live MySQL, actual deployment, service worker lifecycle, or PWA installation on physical devices. Cache bumped to v3.2.
