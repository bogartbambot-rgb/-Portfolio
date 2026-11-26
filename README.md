# Folio / Python — Personal Developer Portfolio v2.0

A full-stack portfolio with a responsive public site and a private content-management workspace. Built with Python, FastAPI, Jinja2, SQLAlchemy, and MySQL. No Node.js or frontend build step is required.

## Features

- Public homepage, project cards, project category filters, about, skill groups, achievements and contact form.
- Dark/light themes, saved theme preference when browser storage is available, mobile navigation, keyboard focus styles, and reduced-motion support.
- Private owner dashboard for editing your identity, adding/updating/deleting projects and achievements, publishing drafts, changing order, adding skills, and reading/deleting contact messages.
- Editable GitHub, LinkedIn, repository, live demo, credential and project screenshot URLs. Screenshots are remote URLs, not uploaded files. A decorative project illustration appears when no image is supplied or the image fails to load.
- Database models, parameterized ORM queries, scrypt password hashing, CSRF tokens, signed session cookies, idle-session checks, request size limits, basic in-memory rate limiting, HTML escaping, and error pages.
- MySQL for normal use. SQLite is only for a separate, easy local preview and automated tests.

The profile name is John Gabriel Baguio. The bio, availability and skills are editable examples, not verified personal details. CvSU QueueWise and MindTrack are prefilled project examples. Confirm the descriptions, roles, tech stacks and links before publishing. No actual awards, GitHub username, email address, or certificate links have been invented. The contact form stores messages in the owner inbox; it does not send email notifications.

## What is new in v2.0

- Dedicated routes: `/`, `/projects`, `/about`, `/achievements`, `/resume`, `/contact`. Home dashboard cards and the navigation open the relevant page directly.
- John Gabriel Baguio is the default identity. Existing profiles named exactly `Your Name` are updated on startup; other edited names are preserved.
- Owner-only **Profile photo** section at `/admin/photo`. Upload one JPG, PNG or WebP (up to 8 MB, max 20 megapixels), then Home and Résumé use the same photo. Images are re-encoded as JPEG with metadata stripped and stored in the database, not on Railway's ephemeral filesystem. No personal picture was supplied, so the JG placeholder remains until you upload yours. The uploaded portrait becomes public. The résumé deliberately contains no personal résumé content yet.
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
