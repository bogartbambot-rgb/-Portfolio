# Folio v3.4 — Railway deployment

This release keeps the v3.2 UI, formal photographs, résumé and database schema. The Dockerfile specifies Python 3.13 and the production entry point. No Railway account IDs or credentials are embedded.

## 1. Update the existing GitHub repository

Stop your local server and back up the project and database. Extract the v3.4 ZIP. In Windows PowerShell:

```powershell
$source = "$env:USERPROFILE\Downloads\Folio_Python_PWA_v3.4_Railway_Fix\folio-python"
$repo = "$env:USERPROFILE\Downloads\Folio_Python_Fullstack_v1.0\folio-python"
if (!(Test-Path "$source\railway_start.py")) { throw "Check the extracted source folder." }
robocopy "$source" "$repo" /E /XD .git .venv instance __pycache__ .pytest_cache /XF .env *.db *.db-wal *.db-shm /R:2 /W:1
cd "$repo"
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Robocopy exit codes 0–7 are nonfatal, 8 or above indicate failure. Verify repository root and remote (`git rev-parse --show-toplevel`, `git remote -v`). Stage, review `git status`, commit and push. Never commit actual passwords, .env, database files or private keys. The bundled profile photos are public if committed to a public repository.

## 2. Create a project in your authorized Railway account

Use New > GitHub Repo, select your existing `bogartbambot-rgb/-Portfolio` repository on main. If it is not visible, authorize repository access through Railway/GitHub; do not disconnect another working deployment. Railway account verification, trial limits and billing apply. If GitHub deployment starts before configuration, a startup failure is expected.

Add a MySQL service in the same project and environment. Name it `MySQL` or adjust the service references below. Keep the database private. Generate a secret locally with `python manage.py generate-secret`. Choose a separate unique password of 12–128 characters (up to 256 UTF-8 bytes).

## 3. Application service variables (not the MySQL service)

Use the web service Variables > Raw Editor > JSON. Replace only the two placeholders with your private generated key and chosen password. Leave existing unrelated variables alone if needed. Remove DB_HOST, DB_PORT, DB_USER, DB_PASSWORD and DB_NAME when using this simplified configuration.

```json
{
  "DATABASE_URL": "${{MySQL.MYSQL_URL}}",
  "SECRET_KEY": "REPLACE_WITH_GENERATED_SECRET",
  "BOOTSTRAP_ADMIN_USERNAME": "admin",
  "BOOTSTRAP_ADMIN_PASSWORD": "REPLACE_WITH_YOUR_UNIQUE_PASSWORD",
  "DEMO_CONTENT": "1",
  "COOKIE_SECURE": "1"
}
```

The private MYSQL_URL reference is provided by the MySQL service. The startup script normalizes mysql:// to mysql+pymysql://. The original DB_* method remains supported and correctly escapes reserved password characters; DATABASE_URL takes precedence. Use a generated secret of at least 32 characters and a separate password of 12–128 characters, max 256 UTF-8 bytes. Never post either in chat or screenshots. The script now reports specific validation failures without echoing credentials. Do not add a manual PORT unless necessary. No production fallback to SQLite. Existing admin credentials are never reset automatically.

## 4. Deploy and expose the app

Railway detects the root Dockerfile. The included railway.toml sets the start command, /health check and restart policy. Leave build command blank. Set Custom Start Command to `python railway_start.py` if needed (same as Docker CMD). Set Healthcheck Path `/health`, timeout 300 seconds, one replica. Railway supplies PORT; do not hardcode it. Apply changes and deploy. The startup log should report database initialization and Uvicorn listening on 0.0.0.0. If the deployment fails, check configuration and the sanitized logs.

In application Settings > Networking > Public Networking > Generate Domain. Visit the actual domain and `/health` (expected JSON `{"status":"ok","database":"connected"}`). Open `/admin/login` and log in using the username and password you set. Once confirmed, remove `BOOTSTRAP_ADMIN_PASSWORD` and redeploy; the existing admin remains. Retain SECRET_KEY and DB_* variables. Never expose the database publicly merely to connect these services.

Check Home, Résumé, projects, contact form, admin and PWA installation. Back up production data regularly. Fresh MySQL starts with bundled profile and optional demo projects; existing local SQLite content is not transferred automatically. Actual Docker build, live MySQL and Railway deployment have not been tested here.

Official references: https://docs.railway.com/builds/dockerfiles ; https://docs.railway.com/databases/mysql ; https://docs.railway.com/variables ; https://docs.railway.com/networking/public-networking ; https://docs.railway.com/pricing/free-trial .
