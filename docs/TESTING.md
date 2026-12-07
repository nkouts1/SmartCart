# Testing

## Verified locally on 2026-12-07

- Backend pytest against real PostgreSQL17.12: 21 unit + isolated-schema integration tests passed.
- Ruff basic correctness checks and formatting passed.
- Frontend TypeScript check and Next.js16.5 production build passed.
- Playwright: 6 tests passed, covering catalog/API consistency, search, categories, pagination, comparison/details, empty results and no horizontal page overflow on desktop/mobile.
- Native Windows PowerShell5 launcher: Start, repeated Start, Stop, Restart, persistence and backup passed.
- Backup restored into a fresh generated database; all 5 public tables and 387 rows matched exactly. Only that generated restore database was dropped.
- Simulated database outage: /readyz503, catalog503, friendly UI error; recovery returned catalog100.
- pip-audit backend and npm audit frontend: no known vulnerabilities at check time.

One upstream Starlette warning remains: httpx TestClient transport is deprecated in favor of httpx2. Tests still pass.

## Reproduce

From repository root in PowerShell, load configuration without printing secrets:

```powershell
. ./scripts/Env.ps1
$env:SMARTCART_TEST_DATABASE_URL = backend/.venv/Scripts/python.exe -c "import os; from sqlalchemy import URL; print(URL.create('postgresql+psycopg', username=os.environ['DB_USER'], password=os.environ['DB_PASSWORD'], host=os.environ['DB_HOST'], port=int(os.environ['DB_PORT']), database='smartcart_test').render_as_string(hide_password=False))"
Push-Location backend
.venv/Scripts/python.exe -m pytest -q
Pop-Location
npm --prefix frontend run typecheck
npm --prefix frontend run build
npm --prefix frontend run test:e2e
```

Create the dedicated smartcart_test database before running these tests. Integration tests create randomly named schemas and drop only their own schemas; they never truncate application tables. Without the test URL they are skipped, not passed.

Browser tests auto-start isolated listeners on127.0.0.1:18000 and3100. They require a migrated, seeded database and Playwright Chromium installed. Native application can remain running on3000/8000.

After Backup SmartCart.bat, verify the newest backup explicitly:

```powershell
. ./scripts/Env.ps1
backend/.venv/Scripts/python.exe scripts/verify_restore.py backups/<backup>.dump
```

Do not restore over the working database during routine testing. Docker containers, actual iOS Safari, a full WCAG audit and real-source integration remain unverified.
