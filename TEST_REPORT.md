# Folio v2.0 verification

- Python pytest: **17 passed**, including existing authentication, CRUD, CSRF, input validation, contact, session revocation tests adapted to dedicated public routes, plus new route/manifest and portrait upload/share/removal tests.
- MySQL dialect: 7 table definitions compiled successfully, including MEDIUMBLOB for the portrait. No live MySQL database was available.
- Chromium offline rendering from actual server-rendered HTML: desktop home, project and résumé pages, admin photo page, and mobile home; project filtering/search, theme switching, mobile menu, install-help dialog and horizontal overflow checks passed. Direct browser network navigation was blocked by the test environment, so these are offline rendering and interaction checks rather than end-to-end live browser checks.
- PWA: manifest, icon and service worker endpoints verified by HTTP tests; JavaScript syntax checked. Actual service worker lifecycle, offline navigation and native installation on a real device must be tested after deploying to HTTPS or localhost.
- Deployment: not performed in the user's Railway account.
- No actual profile photo or résumé content was supplied. Portrait tests used a generated solid-color test image only; it is not included in the release.
