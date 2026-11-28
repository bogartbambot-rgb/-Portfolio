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

## v3.6 interactive motion
- Regression suite: 42 passed, zero failed; Node syntax check passed.
- Offline Chromium, using actual FastAPI HTML and exact CSS/JS: verified visible loader then dismissal, one-direction marquee movement and offscreen start/end geometry, changing particle canvas, pointer-driven magnetic movement and reset, cursor halo, pause/resume, mobile width and coarse-pointer behavior, reduced-motion suppression. No JS page errors in the desktop check.
- Direct browser navigation is blocked in this environment. Session-based navigation/reload behavior and actual service worker installation have not been tested in live browser networking. No live Railway/MySQL or physical-device verification.

## v3.6.1 complete marquee name
- Python regression suite: 43 passed, including the full surname-first name and single-name profile case.
- Updated static cache version; no changes to animation timing or backend. Live Railway and browser animation not retested for this release.

## v3.6.2 native cursor
- Python regression suite: 44 passed (including absence of pointer halo across public pages and retention of particle and magnetic control code).
- Node syntax checks: app.js and sw.js passed.
- Live Railway deployment and actual browser pointer motion not retested for this change.

## v3.6.3 GitHub button polish
- Python regression suite: 45 passed, including GitHub pill markup, external-link safety attributes, and membership in the existing magnetic selector. The fixture explicitly sets a GitHub URL; profiles without a URL still hide the link.
- Node syntax checks: app.js and sw.js passed.
- No live Railway or browser pointer-motion test performed for this change.

## v3.6.4 Clean buttons and cards
- Python regression suite: 46 passed (8.48 seconds), including new public/admin template and route checks for decorative diagonal arrow removal and retention of functional gallery navigation.
- JavaScript and service-worker syntax: passed. Backend, database configuration and motion JavaScript unchanged.
- Live Railway deployment and visual browser checks were not performed for this release.


## v3.7.0 One-page portfolio
- Python automated regression suite: 48 passed, including section order, unique IDs, anchor links, legacy routes, one-page contact validation and successful redirect, and existing security checks.
- Node syntax checks for app.js and sw.js passed.
- Browser verification attempted, but Chromium navigation was blocked by the execution environment (ERR_BLOCKED_BY_ADMINISTRATOR). Smooth scrolling, sticky header positioning, active navigation, actual printing, mobile appearance and live Railway/MySQL deployment remain to be manually verified.

## v3.7.3 verification
- `python -m pytest -q`: 49 passed (including both previously failing regression tests and a new hero CTA regression test).
- `node --check portfolio/static/app.js` and `node --check portfolio/static/sw.js`: passed.
- Chromium browser navigation was blocked by the environment (`ERR_BLOCKED_BY_ADMINISTRATOR`); visual layout, physical mobile behavior, live Railway and service-worker installation remain unverified.

## v3.7.4 verification

- Python regression suite: 51 passed in 7.27 seconds (including two new checks for the contact modal and scroll reveals).
- Node syntax checks: app.js and sw.js passed.
- Isolated Chromium layout checks using server-rendered HTML and actual CSS/JS injected into a browser document: centered contact dialog at 1440×900 (dark), 390×844 (light), and 320×568 (dark); form fields editable and Escape closes the dialog. With motion enabled, the About heading becomes fully opaque with no filter when centered and fades outside the viewport. Motion-enabled mobile modal also centers correctly.
- Direct browser navigation was restricted in this environment, so the isolated browser checks do not establish live HTTP navigation, service worker installation or real-device behavior. Existing contact submission and proxy-asset checks pass in the Python suite. Verify the deployed site before release.

## v3.7.5 verification
- `python -m pytest -q`: 51 passed in 7.47 seconds.
- Node syntax checks for app.js and sw.js passed.
- Isolated Chromium checks using rendered HTML and actual CSS/JS at 1440x900 and 390x844: visible section opacity 1 and no blur, offscreen section opacity below 0.5 and soft blur, tall section remains fully visible while reading, centered message dialog and Escape dismissal pass.
- Live Railway deployment and physical mobile device not tested. The versioned static assets and cache are synchronized.

## v3.8.1 verification
- Python regression suite: 52 passed in 7.95 seconds. Node syntax checks passed for app.js and sw.js.
- Isolated Chromium with server-rendered HTML and the actual CSS and JavaScript, at 390×844, 320×700 (mobile emulation) and 1440×900: the mobile vector contains 17 separate glyph paths, uses transparent fill and switches between white and black strokes via the actual theme control. The mobile marquee is positioned within the portrait's vertical bounds, behind the image, and the desktop continues to use its existing text rendering. No horizontal document overflow or JavaScript page errors in these checks. Classic wave backdrop restored. Screenshots visually checked at 390px in both themes.
- Light-mode particle contrast and radius increased; original dark-mode particle styling and count retained. Physical Android/Messenger WebView and live Railway deployment not tested. Browser checks used injected rendered content rather than live HTTP navigation, so actual service worker installation was not verified.

## v3.8.2 verification
- `python -m pytest -q`: 53 passed in 7.77 seconds, including a new theme-transition asset check and synchronized cache version checks.
- Node syntax checks passed for app.js and sw.js.
- Isolated Chromium using server-rendered HTML and injected actual CSS/JS: native circular clip-path observed while changing themes at 1440x900 and 390x844. Both directions, updated labels and storage writes (mock storage in isolated document), fallback with native API disabled, reduced-motion bypass, and cleanup passed without JavaScript page errors.
- Direct HTTP browser navigation blocked by environment; actual service-worker installation, persistence across real page reloads, physical phone/Messenger WebView, and live Railway deployment not verified.

## v3.8.3 verification

- `python -m pytest -q`: 53 passed in 8.47s. The order/anchor regression test now checks the requested About-first sequence, navigation order and the hero down-arrow.
- Isolated Chromium rendering of TestClient HTML, actual CSS/JS and embedded local images: 1920x1080, 1440x900, 768x1024, 390x844, 320x700. All five passed viewport-width hero and navigation bounds, no horizontal document overflow, controls within viewport, immediate About section and active navigation after scrolling. Both mobile widths retained the vector marquee behind the portrait. Theme switching checked at 1440 and 390 pixels; no JavaScript page errors observed.
- Physical phones, Messenger WebView and the live Railway deployment were not tested. Test data is a demo profile; user data is not included or modified.


## v3.8.5 verification
- 54 automated tests passed (7.99 s); JavaScript syntax checked with Node.
- New test verifies both PNG endpoints, identical face/tie/alpha and brighter jacket.
- Isolated Chromium rendering of actual response HTML, CSS, JS and embedded PNGs: 1440, 1024, 768, 390 and 320 CSS-pixel widths; both theme states; no horizontal overflow or foreground name/marquee vertical overlap.
- Native circular reveal captured mid-animation, showing the jacket changing at the boundary. Legacy overlay checked on 390px. Direct browser navigation was blocked by the environment, so these are isolated rendering checks, not a live-server or physical-phone test.

## v3.8.6 verification
- `python -m pytest -q`: 54 passed in 7.98 seconds. Updated the portrait invariant test to require identical facial pixels outside both eyelid regions, identical alpha and tie, and a bright dark-mode jacket.
- Node syntax checks passed for app.js and sw.js. Versioned assets and service worker cache synchronized.
- Isolated Chromium with actual rendered HTML, CSS, JS and embedded images: 1440x900 and 390x844, both theme directions; legacy fallback tested at 390x844. Both portrait layers decoded, correct visibility, no horizontal overflow or JavaScript page errors. Screenshots visually checked in dark mode.
- Physical devices, Messenger WebView, live Railway deployment and real service worker installation not tested.
