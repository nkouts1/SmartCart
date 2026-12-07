# Known issues and limits

- All current catalog values are synthetic; retailers are fictional.
- Real data collection, matching/import review, authentication/admin and shopping lists are not implemented.
- Search uses literal normalized substrings, not fuzzy matching.
- Product detail shows at most300 history rows and labels truncation.
- Native backup launcher/restore verification currently require project-owned PostgreSQL tools; fresh checkout may use installed pg_dump manually.
- Native environment binaries/credentials are ignored and are not shipped on GitHub. See README for fresh checkout prerequisites.
- Docker application builds/runtime have not been verified locally. CI tests PostgreSQL and app processes directly.
- Mobile browser checks emulate an iPhone viewport in Chromium; Safari is not tested.
- One upstream Starlette TestClient deprecation warning remains.
- English UI, explicit theme switch, full accessibility audit and safe automated update workflow remain future work.
- The complete original specification has not been recovered; the prior SmartCart project instructions were retrieved and the current milestone follows them.
