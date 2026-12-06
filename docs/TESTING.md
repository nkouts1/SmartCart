# Testing

Verified 2026-12-07: backend pytest: 4 passed, one upstream deprecation warning. Frontend tsc --noEmit and production build passed. npm audit --omit=dev: 0 vulnerabilities.

Run backend tests: `docker compose run --rm api pytest -q`. Frontend: `docker compose run --rm web npm run typecheck`. These unit tests mock the database; a real PostgreSQL integration test is still required.

Run `docker compose up --build --wait` after configuring .env, then inspect UI and /readyz. Stop/start and confirm persistence once the first migration is implemented. Docker integration and browser QA have not been executed.
