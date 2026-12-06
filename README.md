# SmartCart

Shop smarter. Spend less.

Phase 1 foundation: Next.js frontend, FastAPI backend and PostgreSQL. Local Windows development only. No live price collectors, authentication or shopping features are implemented yet.

## Run

Install Docker Desktop with the Compose plugin. In PowerShell, from this directory:

```powershell
Copy-Item .env.example .env
# Set POSTGRES_PASSWORD in .env to a unique local password.
docker compose up --build --wait
Start-Process http://localhost:3000
```

UI: http://localhost:3000 ; API docs: http://localhost:8000/docs

Stop safely: `docker compose stop`. Persistent database volume is retained.
Never run `docker compose down -v` unless you intend to delete the database.

Backend checks: `docker compose run --rm api pytest -q`
Frontend checks: `docker compose run --rm web npm run typecheck`

See docs/PROJECT_STATUS.md for verified status. Repository: https://github.com/nkouts1/SmartCart (Public by owner instruction).
