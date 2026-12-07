# SmartCart

Shop smarter. Spend less.

A local Greek grocery comparison application under active development. The current milestone is a searchable synthetic catalog, not real market intelligence. No live collectors, real retailer prices, shopping lists or optimizer are enabled.

Repository: https://github.com/nkouts1/SmartCart (Public by explicit owner instruction).

## On the current Windows computer

The development environment is provisioned in this checkout, without Docker:
- PostgreSQL 17.12 binaries and persistent cluster in ignored `.local/`, listening only on 127.0.0.1:55432.
- Backend Python environment in `backend/.venv/`.
- Frontend dependencies in `frontend/node_modules/`.
- Unique local credentials in ignored `.env`; these files are not on GitHub.

Double-click **Start SmartCart.bat**. It starts the database, applies migrations, starts the API/UI, waits for readiness and opens http://localhost:3000. No data collection or demo import runs on startup.

Use **Stop SmartCart.bat**, **Restart SmartCart.bat** or **Backup SmartCart.bat**. Stopping retains database files. Backups are custom-format PostgreSQL archives in ignored `backups/`. Back up before changing dependencies or migrations.

Logs are in ignored `.local/`. The batch launchers use RemoteSigned for their own PowerShell process only; they do not change the system execution policy. The launcher records process IDs, start times and executable paths and only stops matching processes it started. If another program occupies port 3000/8000, startup stops with an error.

## Fresh checkout: native prerequisites

The ignored local environment is not distributed with the repository. Install Node.js 24 LTS, Python 3.12 and PostgreSQL 17 from their official sources. Create a local database/user, copy `.env.example` to `.env` and set DB_HOST, DB_PORT, DB_USER, DB_NAME and a unique DB_PASSWORD. For a standard PostgreSQL installation the port is usually 5432. No router changes or public exposure are required.

From PowerShell in the repository root:

```powershell
py -3.12 -m venv backend/.venv
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.lock
npm --prefix frontend ci
npm --prefix frontend run build
. ./scripts/Env.ps1
Push-Location backend
../backend/.venv/Scripts/python.exe -m alembic upgrade head
# Optional: 100 synthetic products and 3 fictional retailers.
../backend/.venv/Scripts/python.exe -m app.seed
Pop-Location
```

With a separately installed PostgreSQL instance, ensure it is running before using the launcher. The launcher auto-starts only the project-owned cluster at `.local/pgdata`. The backup button currently requires the project-owned pg_dump binary; alternatively use your installed PostgreSQL 17 pg_dump tool.

## Alternative: Docker Compose

This path remains available, but has not been runtime-tested on the current computer because Docker Desktop is absent.

Set POSTGRES_PASSWORD in `.env` to a unique password for the Compose database, then:

```powershell
docker compose up --build --wait
docker compose exec api python -m app.seed
Start-Process http://localhost:3000
```

Compose has its own persistent volume, separate from the native cluster. UI/API ports bind only to 127.0.0.1; the database has no published host port. Stop safely with `docker compose stop`. Never use `docker compose down -v` unless you intend to delete that database.

## Development and verification

```powershell
. ./scripts/Env.ps1
Push-Location backend
.venv/Scripts/python.exe -m pytest -q
Pop-Location
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

Real PostgreSQL integration tests also require SMARTCART_TEST_DATABASE_URL pointing to a dedicated test database. Never point it at a database containing personal or production data. See docs/TESTING.md.

The Playwright tests start isolated API/UI listeners on localhost ports 18000/3100. Migrate and seed the database first, then run `npm --prefix frontend run test:e2e`. Install test browsers once with `cd frontend; npx playwright install chromium`.

See docs/PROJECT_STATUS.md for verified results and limitations. Authentication, real source review, shopping lists and optimization are future milestones.
