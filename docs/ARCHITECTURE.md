# Architecture

Browser -> Next.js server components -> FastAPI -> PostgreSQL. Modular monolith, read-only public API. Only UI/API ports bind to127.0.0.1. PostgreSQL native cluster binds127.0.0.1:55432; Compose database has no host port.

The catalog schema has products (separate packaging variants), fictional retailers, synthetic source provenance, and append-only price observations. Each observation has integer cents, timestamp with time zone, retailer, source and sales channel. Source/external observation uniqueness supports idempotence; imports are transactional and use an advisory lock.

Latest prices are selected per product/retailer/channel with a deterministic window ordering. A missing observation yields null best price. Detail history returns at most300 observations and explicitly reports whether more exist. No continuous historical series is fabricated.

Search normalizes Unicode case/accents and matches literal substrings of product/brand/packaging text. Category filtering is separate. SQL values are bound parameters; wildcard characters are escaped.

Migrations live in backend/migrations. The initial source constraint permits only synthetic data. Real observations must be staged separately and reviewed before a future migration enables additional source kinds. No real collector is silently activated.

Configuration comes from process environment. Native scripts load ignored root .env without evaluating it as code; Docker sets variables explicitly. Credentials never reach browser code. Authentication is deferred while this local-only read-only milestone has no user data or mutation endpoints.
