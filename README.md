# v3.4 Railway startup repair

See [RAILWAY_SETUP.md](RAILWAY_SETUP.md) for the simplified MySQL URL setup and safe diagnostic logs. Existing UI and data models are unchanged.

# v3.3 — Railway deployment edition

**For Railway, follow [RAILWAY_SETUP.md](RAILWAY_SETUP.md).** It supersedes all earlier hosted deployment commands below. Local preview remains the same. The v3.2 design, photo assets and résumé remain unchanged.

# v3.2 — Formal portrait update

Home, About and Résumé now use the supplied suit-and-tie photo. The homepage uses a transparent bundled image with a soft CSS fade; About and Résumé use the database JPEG on a slate background. The one-time `formal-portrait-v3.2` update intentionally replaces the prior database portrait, but later owner edits and removals persist. Résumé fields and layout are untouched. Back up before upgrade. No new dependencies.

# Folio / Python v3.0 — Editorial Portfolio Edition

Inspired by the supplied 76-second video reference. The existing FastAPI, SQLAlchemy, SQLite preview, MySQL deployment, admin login, original résumé template and contact inbox remain in place.

## v3.0 update
- Floating monochrome navigation and full-size portrait with outlined animated name (pause control and reduced-motion support).
- Coverflow-style featured project gallery and searchable project archive. Project screenshots remain editable in admin; when none are supplied, the gallery displays title/technology artwork rather than another person's screenshot.
- Separate Skills and Trainings & Hackathons pages; training records have their own authenticated CRUD management at `/admin/trainings` and are unpublished by default.
- All three pages use the new formal portrait initially. Home remains independently bundled.
- Dark/light themes, responsive navigation, service worker cache v3.2 and offline fallback. PWA needs HTTPS or localhost and browser support.
- Existing projects, profile, photo, résumé, credentials and messages are retained when the existing v2.1 database is reused. `create_all` adds the new `trainings` table; do not reset the database. Older v1/v2 installs still apply the original v2.1 personalization migration once.

## Upgrade (Windows PowerShell)
1. Stop the server. Back up the existing folder and database. Extract this archive to Downloads.
2. Copy updated source files without overwriting Git, the virtual environment, secrets or database files:
```powershell
$source = "$env:USERPROFILE\Downloads\Folio_Python_PWA_v3.2\folio-python"
$repo = "$env:USERPROFILE\Downloads\Folio_Python_Fullstack_v1.0\folio-python"
robocopy "$source" "$repo" /E /XD .git .venv instance __pycache__ .pytest_cache /XF .env *.db *.db-wal *.db-shm /R:2 /W:1
cd "$repo"
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe manage.py preview
```
3. Open http://127.0.0.1:8000/. If old CSS is cached, hard refresh or unregister the previous service worker in browser developer tools, then reload.
4. After local verification, stop the server and run `git status`, inspect staged files after `git add .`, commit, and `git push origin main`. No new Git repository required. The bundled portrait is public if pushed to a public repo.

## Previous documentation (v2.1; screenshots and route lists may refer to the older layout)

# Folio / Python — Personal Developer Portfolio v2.1

A full-stack portfolio with a responsive public site and a private content-management workspace. Built with Python, FastAPI, Jinja2, SQLAlchemy, and MySQL. No Node.js or frontend build step is required.

## Features

- Public homepage, project cards, project category filters, about, skill groups, achievements and contact form.
- Dark/light themes, saved theme preference when browser storage is available, mobile navigation, keyboard focus styles, and reduced-motion support.
- Private owner dashboard for editing your identity, adding/updating/deleting projects and achievements, publishing drafts, changing order, adding skills, and reading/deleting contact messages.
- Editable GitHub, LinkedIn, repository, live demo, credential and project screenshot URLs. Screenshots are remote URLs, not uploaded files. A decorative project illustration appears when no image is supplied or the image fails to load.
- Database models, parameterized ORM queries, scrypt password hashing, CSRF tokens, signed session cookies, idle-session checks, request size limits, basic in-memory rate limiting, HTML escaping, and error pages.
- MySQL for normal use. SQLite is only for a separate, easy local preview and automated tests.

The profile name is John Gabriel Baguio. The bio, availability and skills are editable examples, not verified personal details. CvSU QueueWise and MindTrack are prefilled project examples. Confirm the descriptions, roles, tech stacks and links before publishing. No actual awards, GitHub username, email address, or certificate links have been invented. The contact form stores messages in the owner inbox; it does not send email notifications.

## What is new in v2.1

- The formal owner photo appears on About and Résumé; Home uses an independent bundled formal portrait. A one-time database update installs the photo (replacing an existing portrait if any), and changes the original default headline to `Computer Engineering student`. Later edits and photo removals are preserved across restarts. A custom headline is not overwritten; edit it in `/admin/profile` if necessary.
- The résumé follows the supplied two-column reference layout with a navy header, circular portrait, gray sidebar, and section headings. All seven résumé fields start empty; no example facts are included. Use `/admin/resume` to enter text later. All saved résumé fields are public, including any contact or reference information.
- The initial photo is included in `portfolio/assets/owner-portrait.jpg`, normalized with image metadata removed. If you push this version to a public repository, the photo is publicly downloadable from that repository, even after removing it from the admin dashboard. Only publish if you intend that.
- Backup first. Keep your `.git`, `.env`, `.venv`, and `instance/` directories. Startup creates two additional tables (`resumes`, `app_updates`) and applies the one-time update; existing projects, achievements, messages and accounts remain. The database user needs CREATE permission. PWA cache version bumped to v2.1. No new package requirements.

## What was new in v2.0

- Dedicated routes: `/`, `/projects`, `/about`, `/achievements`, `/resume`, `/contact`. Home dashboard cards and the navigation open the relevant page directly.
- John Gabriel Baguio is the default identity. Existing profiles named exactly `Your Name` are updated on startup; other edited names are preserved.
- Owner-only **Profile photo** section at `/admin/photo`. Upload one JPG, PNG or WebP (up to 8 MB, max 20 megapixels), then About and Résumé use the same formal photo. Home uses the bundled `portfolio/assets/owner-home.png` separately. Images are re-encoded as JPEG with metadata stripped and stored in the database, not on Railway's ephemeral filesystem. A JG placeholder appears on the formal-photo pages if the portrait is removed. To change or remove the homepage portrait, update the bundled image and redeploy. The uploaded portrait becomes public. The résumé starts with no additional personal résumé content.
- PWA manifest, icons, install button with browser-specific help, and service worker. Public pages require a connection; an offline fallback is provided. Private pages, form responses and photos are never cached by the service worker. Install support depends on the browser; use HTTPS for deployment or localhost for preview.
- Project search, category filters, interactive cards and frame, page transitions, keyboard focus and reduced-motion support.

## Upgrade from v1.0 without losing your data

Stop your local server. Back up your existing project and database. Copy the contents of this release's `folio-python` folder into your existing project folder (the one containing `manage.py`). Keep `.git`, `.env`, `.venv`, and `instance/` intact. Do not delete or reset your database. Install updated dependencies using `python -m pip install -r requirements.txt`. On startup or `python manage.py init-db`, SQLAlchemy creates the new `portraits` table if missing. Existing content and admin accounts remain; the database account must have CREATE permission. If already on Railway, commit the updated source, push to your existing GitHub repository, and redeploy. Existing variables and start command stay unchanged. Back up production before deployment. Verify `/health`, Home, Résumé, owner login, photo upload and the PWA install flow on a supported device. Local preview photos do not transfer to production automatically.

## 1. Run the preview (Windows / VS Code)

Install Python 3.11–3.13, then extract the ZIP and open the `folio-python` folder in VS Code. Open **Terminal → New Terminal** (PowerShell). Copy only the commands, not the terminal prompt.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py preview
```

If `py` is unavailable, try `python -m venv .venv`. Use the virtual environment's Python path in the remaining commands. No activation is necessary.

On first preview run, enter your own admin password twice (12–128 characters, max 256 UTF-8 bytes). The terminal hides password input; this is normal. Username: `admin`.

- Portfolio: http://127.0.0.1:8000/
- Admin login: http://127.0.0.1:8000/admin/login
- Health endpoint: http://127.0.0.1:8000/health

Stop the server with Ctrl+C. Run `manage.py preview` again to reuse the local preview database and password. If port 8000 is busy:

```powershell
.\.venv\Scripts\python.exe manage.py preview --port 8001
```

The preview saves data in `instance/preview.db`. It overrides the configured connection **only for that process** and does not alter MySQL. Preview edits do not automatically transfer to MySQL. To reset the preview, back up the `instance` folder, stop the server, and remove the preview database and key; the next preview creates a new database and owner account.

## 2. Use MySQL (normal setup)

Install and start MySQL Server (8.x recommended); MySQL Workbench is the optional graphical client, not the server itself. Open Workbench with a privileged local connection. Edit the example password in `schema.sql` to your own strong password, then execute that SQL. The SQL creates `portfolio_db` and a dedicated user. If the user already exists, configure its password separately using MySQL administration tools. Do not use the root account for the website.

Copy the environment template:

```powershell
Copy-Item .env.example .env
.\.venv\Scripts\python.exe manage.py generate-secret
```

Open `.env` and set the database URL with the password you chose and the generated secret. Example (replace placeholders; do not commit this file):

```dotenv
DATABASE_URL=mysql+pymysql://portfolio_user:YOUR_URL_ENCODED_PASSWORD@127.0.0.1:3306/portfolio_db?charset=utf8mb4
SECRET_KEY=YOUR_GENERATED_SECRET
DEMO_CONTENT=1
COOKIE_SECURE=0
PORT=8000
```

URL-encode special characters in passwords: for example, `@` becomes `%40` and `#` becomes `%23`. If MySQL reports an access error, verify the MySQL user, host account matching, port and password. For a hosted MySQL database, use the provider's host, credentials and required TLS settings.

Run the following from the project folder (with the preview server stopped):

```powershell
.\.venv\Scripts\python.exe manage.py init-db
.\.venv\Scripts\python.exe manage.py create-admin --username admin
.\.venv\Scripts\python.exe manage.py run
```

`init-db` creates the tables and seeds demo content only when the profile does not exist. `DEMO_CONTENT=0` on a fresh database skips sample projects and skills. Changing it on an existing database does not remove content. The app uses `create_all` for initial schema creation; future schema changes should use migrations rather than deleting your production database.

Reset an existing MySQL admin password:

```powershell
.\.venv\Scripts\python.exe manage.py reset-password --username admin
```

## 3. Personalize the portfolio

1. Sign in to `/admin/login` using the username and password you created.
2. Open **Profile**: verify John Gabriel Baguio, bio, headline and about text. Add your verified GitHub profile URL, public email (optional) and location.
3. Open **Projects**: edit or remove the starter projects, upload screenshots to a trusted HTTPS host if desired and paste their direct image URLs. Add repository and demo links. Check **Publish on portfolio** to display a project. Smaller display-order numbers appear first.
4. Open **Achievements**: add your real awards, certificates, school milestones, issuer and date. Publish when ready.
5. Open **Skills** and update the example skill list.
6. Open **Inbox** to read messages submitted via the contact form. It shows the latest 500 messages; delete messages you no longer need.
7. View the public site and sign out.

## 4. Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

The tests create temporary SQLite files and do not touch your configured MySQL database. See `TEST_REPORT.md` for what was actually verified.

## 5. Deployment notes

A Procfile is included for platforms that support it, with the server binding to `0.0.0.0` and the environment `PORT`. Set `DATABASE_URL`, `SECRET_KEY` (stable secret), `COOKIE_SECURE=1` and `DEMO_CONTENT=0` (or deliberately enable sample content). Initialize the database and create the admin through a secure shell or one-off command before exposing the website. Enable HTTPS and configure trusted reverse-proxy headers appropriately. Confirm `/health` returns status `ok`. The project is not deployed by default.

Use a single application process for the included rate limiter (it is not shared across workers or restarts). For a public production site, use a trusted reverse proxy with rate limiting, database TLS where required, backups, monitoring, dependency audits, a shared rate-limit store for multiple instances, and an appropriate contact-message retention/privacy policy. The initial schema creator is not a production migration system. Admin logout and password reset revoke previously issued admin sessions for that account. Sessions expire after 30 minutes of admin inactivity; the server checks expiry on the next admin request, rather than showing a live countdown. Public visitors do not need an account.

## Structure

```text
folio-python/
├── portfolio/
│   ├── app.py          # Routes, request validation, access control
│   ├── database.py     # Engine, sessions, initialization
│   ├── models.py       # Six ORM database models
│   ├── security.py     # Passwords, CSRF, URL and email validation
│   ├── templates/      # Public site, admin UI, error pages
│   └── static/         # Responsive CSS, JavaScript, favicon
├── tests/              # Automated integration/security tests
├── manage.py           # Preview, admin and server CLI
├── schema.sql          # MySQL database/user setup
├── .env.example        # Environment configuration template
├── requirements.txt
├── requirements-dev.txt
├── Procfile
└── TEST_REPORT.md
```

## Troubleshooting

| Problem | What to do |
|---|---|
| Python not recognized | Install Python, restart VS Code, try `py` or `python`. |
| ModuleNotFoundError | Install requirements using the same virtual environment Python. |
| MySQL connection refused | Start MySQL Server and check its host and port. |
| Access denied | Verify credentials, grants, and URL-encoded password. |
| Database unavailable | Check database service and `/health`; restart app after correcting configuration. |
| Secret key error | Generate and set a secret at least 32 characters long. |
| Login loops locally | Set `COOKIE_SECURE=0` only for local HTTP; use HTTPS and `1` in production. |
| Invalid or expired form | Reload the page, then retry. |
| Missing project on homepage | Check its Publish checkbox and save. |
| Local port already in use | Stop other servers or run `manage.py run --port 8001`. |

No application can guarantee zero errors in every environment. The test suite is a starting point; verify your actual database, hosting and browser configuration before public use.

### v3.4.1 — HTTPS static assets hotfix

The shared HTML layout now uses same-origin root-relative CSS, JavaScript and favicon URLs rather than absolute URLs generated from the backend request scheme. This prevents insecure asset links when HTTPS is terminated by a reverse proxy. CSS and JS use a v3.4.1 cache-busting query, and the service worker uses a new versioned cache. No database or environment variable changes are required. Redeploy the updated commit and hard-refresh the browser; clear site data only if necessary (this signs you out locally).

## v3.5 — Editorial experience upgrade

- Work Gallery: previous/next, slide indicators, keyboard navigation, and touch swipe; project detail dialogs retain the existing repository and live-demo links. Archive filters include All, Technical, Digital, list/grid layout, and search.
- To show a project under Digital, set its Category to `Digital` in the admin project editor. All other categories are classified as Technical. No sample digital projects or awards have been invented.
- Achievements: optional HTTPS award photo URL in the existing admin editor; published award images form a gallery with an enlarge control. Existing award data remains unchanged. The separate `award_images` table is created on startup; production database credentials need CREATE permission. Training photos also support enlargement.
- Contact: optional configured email/GitHub/LinkedIn cards, a native message drawer, and existing server-side form submission; form stays inline after validation errors or success, and works inline without JavaScript.
- Résumé: Print / Save as PDF uses the browser print dialog. Existing content and formal portrait are preserved.
- Public UI keeps its separate pages, monochrome themes, name animation, original portrait and PWA. Static asset paths remain same-origin; cache version is `folio-public-v3.5`.
- Railway: retain the v3.4.1 `DATABASE_URL`, `SECRET_KEY`, `BOOTSTRAP_ADMIN_USERNAME`, `BOOTSTRAP_ADMIN_PASSWORD` (only needed for first admin), `DEMO_CONTENT` and `COOKIE_SECURE` configuration. No new variables are necessary. Back up the production database before upgrading. Existing admin credentials are not reset. No deployment was executed in the development environment.

### v3.5.1 — Motion polish

Visible hero entrance, staggered introduction, faster outlined-name movement, desktop pointer parallax, below-fold reveal, smoother manually controlled gallery and dialog entrance. Reduced-motion preferences and the name pause button remain supported. Public asset URLs and the service-worker cache are versioned together. No database, backend or Railway variable changes are needed. Existing 42 tests passed; offline Chromium checks exercised actual animation movement, pause/resume, parallax, scroll reveal and reduced motion. Live Railway/device testing remains required.

## v3.6 — Interactive motion

- Public pages include a lightweight canvas particle background, with mouse repulsion on fine-pointer devices. The particle count and pixel ratio are capped; rendering stops in a hidden tab.
- The homepage outlined name moves right to left in one direction, completely exits the hero, and resets offscreen (8-second desktop / 6-second mobile cycle). The existing pause control also stops ambient particles and magnetic hover.
- Magnetic controls and a subtle cursor halo are desktop-only. Native cursor, keyboard focus and touch actions remain available.
- A branded two-second JG intro appears on first public entry per browser tab and on explicit reload; normal navigation does not add a two-second delay. Escape or Tab can dismiss it early. The intro is skipped under reduced-motion preferences and absent from the admin UI and printed résumé.
- Static assets and the PWA cache are versioned 3.6.0. No database, server or Railway environment changes are required.

## v3.6.1 — Complete animated name
- The homepage marquee now displays the surname followed by every given name from the profile, e.g. BAGUIO JOHN GABRIEL. The existing one-way animation and all other effects are unchanged.
- Static asset and service-worker cache version: 3.6.1. No database or Railway settings changes.

## v3.6.2 — Native cursor
- Removed the custom pointer halo from every public page, including its markup, styling and JavaScript. Native cursor, magnetic controls, reactive particles, marquee and loading intro remain.
- Static asset and service-worker cache version: 3.6.2. No backend, database or Railway settings changes.

## v3.6.3 — GitHub button polish
- The homepage GitHub link now uses the same secondary pill button class as Résumé and participates in the existing magnetic hover effect. The external link still opens securely in a new tab.
- Static asset and service-worker cache version: 3.6.3. No backend, database or Railway settings changes.

## v3.6.4 — Clean buttons and cards
- Removed decorative diagonal up-right arrows from public and admin templates, project artwork and offline fallback. Functional navigation arrows remain.
- Updated static asset and service-worker cache version to 3.6.4. No backend or Railway configuration changes.


## v3.7.0 — One-page portfolio
- The homepage renders Home, Work, What I can do, About, Awards, Trainings, Résumé and Contact in navigation order, using the existing database-backed templates.
- Header links use native section anchors; CSS smooth scrolling honors reduced-motion preferences. The sticky navigation highlights the section in view. No page reload is required when navigating between homepage sections.
- Existing standalone routes are retained for old bookmarks and direct access. Contact submissions from the homepage return to its contact section; standalone contact forms retain their original behavior. Print styling isolates the résumé.
- Existing admin, data models and Railway environment configuration are unchanged. Static asset and service-worker versions are updated to 3.7.0.


## v3.7.3 — regression and cache correction
- Restored the full marquee name in a single, unwrapped span.
- Unified the HTML asset versions and service-worker cache at v3.7.3.
- Contact CTA uses the primary theme-aware pill button, with an envelope SVG. Restored the motion pause control.
- White/black outline only; transparent interior and no shadow. Mobile contact CTA is in normal flow.
- Database, credentials and production deployment settings are unchanged.

## v3.7.4 — centered contact modal and refined scroll motion

- Centered native contact dialog on desktop and mobile, with viewport-bounded height and internal scrolling for short screens.
- Replaced whole-section blur with scroll-linked, reversible fade and glide on individual content blocks. Content at the center of the viewport remains crisp and fully opaque; keyboard focus, reduced-motion preferences, pause controls and printing are respected.
- Updated the static asset URLs and service worker cache together. No backend schema or deployment configuration changes.

## v3.7.5 — classic section fade

Restores the v3.7.3 whole-section fade-in/fade-out, soft blur and 22px rise. Uses a viewport-relative active band so long sections stay clear while being read. Centered contact modal, previous UI changes and backend remain intact. Pause/reduced-motion settings and print output remain supported.

## v3.8.1 — Classic background restoration and mobile name fix

Restores the v3.7.5 monochrome wave background, original moving particle field, portrait spotlight, and whole-section fade. On small screens, the original behind-portrait marquee is preserved; its letters use individual SVG vector contours rather than native text stroke. The desktop marquee remains unchanged. Light-mode particles have slightly larger radii and higher-contrast dark-gray color; the original particle count and movement are preserved. All themes, motion controls, contact modal, and database settings remain unchanged. The vector contours support the current Latin uppercase name and other basic Latin letters, digits, spaces, hyphens and apostrophes; unsupported characters fall back to the original text with safer mobile spacing. Vector artwork derived from Arimo Bold (Copyright 2010 Google Inc., SIL Open Font License 1.1); no font software bundled.

## v3.8.2 — Circular theme reveal

The light/dark toggle now reveals the new theme in an expanding circle originating at the button, in either direction. Native View Transitions provide the full-page reveal on compatible browsers; a temporary circular color overlay is used as a graceful fallback on older browsers with Web Animations and clip-path support. Reduced-motion preferences bypass animation. The theme choice is saved as before, and the browser theme-color follows it. The classic background, portrait, SVG mobile name, particle contrast, section fades, contact modal and backend remain unchanged.

## v3.8.3 — Full-width home and About-first navigation

- Public navigation and home hero now span the viewport edge to edge on desktop, tablet and phone. Small internal padding keeps controls and text readable.
- The marquee travels across the full hero, with mobile SVG contours still behind the portrait. Its edges are clipped only at the actual viewport boundary as part of the animation.
- About follows Home immediately, with the original introduction/bio and quick links retained inside About. The navigation and hero down-arrow follow this order: Home, About, Work, What I can do, Awards, Trainings, Résumé, Contact.
- Other reading sections retain their original comfortable content width. Existing theme transitions, classic background, motion effects and backend remain unchanged.


## v3.8.5 — synchronized suit reveal
- Larger responsive foreground name below the marquee, with no change to mobile SVG lettering.
- The dark-mode jacket is a registered recolor of the original transparent hero portrait. The face, tie and alpha channel are preserved; the full-page circular view transition reveals the new jacket at its boundary.
- Both images are loaded eagerly; a missing dark variant falls back to the original. Older browsers use a circular color overlay with an aligned portrait and then reveal the remaining UI.
- Database, admin, classic background, scroll fade, and About-first navigation are retained.

## v3.8.6 — Synchronized eyes and suit

The dark-mode hero portrait now has closed eyes; light mode retains the original open eyes. Only the eyelid regions of the previous registered dark portrait were edited, preserving the original jacket, tie, pose and alpha mask. The existing circular reveal and fallback reveal the combined portrait state, with both images loaded eagerly. No changes to other sections or database.
