# Deployment guidance

The documented production options are Vercel for Next.js, Render or a compatible host for FastAPI, and managed PostgreSQL such as Supabase. These are deployment instructions, not a claim that production has been completed.

Before launch, provide private secrets, HTTPS, exact CORS and origin settings, model artifacts with verified hashes, database backups, health checks, monitoring and rollback procedures. Resolve shared refresh coordination and rate limiting before horizontal scaling. Follow [`deployment/README.md`](../../deployment/README.md) and its acceptance checklist.
