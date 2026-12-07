# ADR 0002: A verified synthetic catalog before real collectors

Accepted 2026-12-07. The next development milestone is a searchable, read-only catalog with three fictional retailers and 100 synthetic products. No real market prices, availability or savings are claimed.

Use Alembic for the first domain schema. Price observations carry integer cents, timezone-aware observation times, source and sales channel; a missing offer is unknown, never a zero price. Retain historical observations instead of overwriting them. Imports run explicitly from a CLI, with deterministic keys, transactional writes and idempotence checks.

The UI fetches the actual API server-side. No public mutations or credentials are exposed to the browser. Authentication and actual source licensing remain future work.

Native Windows development is supported using an isolated PostgreSQL 17 cluster in ignored .local. The current computer is provisioned without Docker, system services, port forwarding or server deployment. Docker Compose remains an alternative path and requires its own runtime smoke test before it is considered verified.

Backup/restore must be verified against a newly created test database. Never restore over the user's working database as part of routine tests.
