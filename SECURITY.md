# Security and disclosure

Do not post secrets, personal claims, access tokens or exploitable private deployment details in public issues. Use GitHub private vulnerability reporting if enabled; otherwise contact a maintainer through an available private channel before disclosure. No private contact address or enabled reporting feature is invented here.

Use environment-managed secrets, HTTPS, exact APP_ORIGIN and trusted manifest-verified model artifacts. Never deserialize arbitrary user-uploaded joblib files. Keep the database private. Preserve authorization, input validation, transaction and idempotency tests. The current BFF refresh coordination and backend rate limiter are process-local: multi-instance production requires shared coordination. See deployment/README.md. Dataset redistribution rights remain unverified; raw and row-level files are excluded.
