# Architecture

Modular monolith. Browser -> Next.js -> FastAPI -> PostgreSQL. Only UI/API ports bind to 127.0.0.1; database has no host port. No external providers called. Database connection credentials are read from .env and never committed.

No product tables exist yet. Alembic will be introduced with the first domain schema, before data is stored. Future money fields must use integer cents or Decimal. Preserve observation timestamps and provenance.
