# Folio v3.5 — Verification report

- Python pytest: 42 passed, 0 failed (SQLite temporary databases).
- Node syntax check: passed for app.js.
- MySQL DDL compilation: passed for all SQLAlchemy models, including the new award_images table.
- Regression coverage includes v3.4.1 proxy-safe asset paths, startup configuration, auth/CSRF, CRUD, contact submission, existing database upgrade, portrait and résumé preservation.
- New coverage includes award photo CRUD, draft visibility, deletion cleanup, digital classification, markup for the contact drawer and print action, and non-destructive creation of the new table.
- Offline Chromium rendering: actual HTML from FastAPI TestClient, with CSS/JS and local images embedded for browser rendering because the environment blocks browser HTTP navigation. Tested gallery next/dot buttons, project details modal and Escape, archive filtering/search/list-grid, contact drawer opening/fields, theme toggle, mobile navigation and width. No JavaScript page errors in those checks. Screenshots are from this rendering, not generated mockups.
- Limits: no live MySQL, Docker engine or Railway deployment test. Actual PWA installation/service-worker behavior, touch gesture on physical devices, external award photos, and printed PDF output were not verified. Contact POST verified in server-side tests rather than browser network navigation.

## v3.5.1 motion update
- Python regression suite: 42 passed.
- JavaScript syntax: Node.js check passed.
- Offline Chromium: verified changing computed transform, portrait entrance, name pause/resume, pointer response, below-fold project reveal and reduced-motion suppression.
- Direct browser navigation to the local test server was blocked by the environment; rendered backend HTML with the exact CSS and JavaScript in Chromium instead. No live Railway/MySQL or physical-device testing performed.
