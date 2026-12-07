# Project status

2026-12-07 · Verified milestone: synthetic catalog and native Windows operation.

Implemented and tested:
- PostgreSQL 17 schema managed by Alembic; readiness checks exact schema revision.
- Explicit transactional, idempotent demo seed: 100 products, 3 fictional retailers, 282 observations, 5 categories.
- Greek accent/case-insensitive product/brand search, category filter, pagination and product detail API.
- Integer-cent prices with source, sales channel and timezone-aware observation times.
- Append-only observation protection; latest offers and bounded history (300 rows, truncation metadata).
- Actual Next.js UI/API/DB integration, responsive catalog, comparison/detail/history, loading/empty/error states.
- Localhost-only native launcher, repeat Start, Stop, Restart and PostgreSQL backup/restore.

Verified locally:
- PostgreSQL migrations applied twice; repeated seed kept counts and original timestamps.
- Backend unit/integration suite passed. See TESTING.md for final count.
- TypeScript check and production build passed.
- 6 Playwright tests passed on desktop Chromium and mobile Chromium emulating an iPhone viewport.
- Desktop/mobile screenshots inspected; no horizontal page overflow.
- Native Windows PowerShell lifecycle tested; restart preserved exact product data/history/timestamps.
- Database outage produced readiness503, catalog503 and friendly UI error; recovery restored catalog100.
- Backup restored into a separate disposable database: all 5 public tables / 387 rows matched exactly.
- Backend pip-audit and frontend npm audit reported no known vulnerabilities.
- All runtime listeners verified at 127.0.0.1 only: 3000, 8000, 55432.

GitHub remains Public by owner instruction. Current milestone upload/check results are recorded in the chat; CI now includes real PostgreSQL and desktop/mobile browser tests.

Limits: synthetic data only. No real collector, general import, authentication/admin, shopping lists or optimizer. Docker Compose is configured but its application containers have not been built/run here. Mobile tests use Chromium emulation, not real iOS Safari. Full accessibility audit and automated update script remain pending.

Next authorized step: source feasibility, collect a permitted sample of real price observations separately from demo data, inspect coverage and information content before enabling a live source.
