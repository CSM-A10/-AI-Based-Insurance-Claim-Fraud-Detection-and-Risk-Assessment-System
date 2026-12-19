# Phase 3 troubleshooting

## External preview cannot be verified from Cloud

The configured HTTP portal is port 3100. Requests from this runtime to its exact HTTPS hostname return `CONNECT tunnel failed, response 403` at the managed outbound proxy. This is not an application HTTP 403 and occurs before the request reaches Next.js. Runtime status reports no custom outbound domain grants. The user reported that the current editor does not expose an allowed-domains control. No proxy bypass or unapproved tunnel was attempted. Use the configured owner preview from the user's browser and report its actual result; local tests do not establish external accessibility.

A platform sign-in wall requires the environment owner's platform session, in addition to the application's own login. The portal is an authenticated temporary owner preview, not public hosting for unrelated visitors. No external workflow is marked passed without observing it.

## App returns 403 for a mutation

Check exact APP_ORIGIN, including scheme and port, against the browser's Origin header. Do not disable the Origin check or permit `*`. The local browser test instance uses its own localhost origin; the hosted instance uses the configured HTTPS origin. Secure cookies intentionally cannot be reused on a non-HTTPS hostname.

## App or database stops after environment wake

There is no `/run/codex/preview.py` restart-on-wake launcher in this runtime. Follow the manual startup command in PHASE_3_HANDOVER.md. It restarts only the existing private PostgreSQL container, applies migrations and starts both application servers. It refuses to replace existing listeners. Logs and service PIDs are under /workspace/phase3-runtime; never paste private configuration values into logs or tickets. Do not create a duplicate database to work around a stopped service.

## Successful creation followed by 404

Fixed at the database boundary: all yielded database dependencies use FastAPI function scope, committing before response emission. The ASGI regression observed no row from another connection before this fix and observes the committed row afterward. Commit failures return an error instead of a success. The frontend now performs at most one read, with no visibility polling. Keep this regression test when changing transaction lifecycle.

## Duplicate claim or prediction submissions

The guided form sends stable Idempotency-Key values. The backend serializes keys using a PostgreSQL transaction advisory lock and stores the resource reference in the same transaction. Reusing a key and payload returns the original resource; a different payload returns 409. Separate keys intentionally create separate prediction history records. There is no automatic prediction POST retry. Keys are optional for compatibility; clients that need duplicate protection must supply them. If claim data was already saved, a prediction retry uses the saved record.

## Model or explanation unavailable

Verify MODEL_ROOT and trusted file hashes, Python 3.12 and scikit-learn 1.6.1. Do not replace models or adjust thresholds. Both package states must be ready. ANN explanation 501 is expected and shown honestly. XGBoost SHAP 503 is an error, not an empty/fabricated explanation.

## Refresh and rate limits

One Next.js runtime coalesces overlapping refreshes; transient refresh-service failures preserve cookies and return 503. Logout revokes the database session. Do not run independent BFF workers without shared refresh coordination. Authentication attempts share the backend proxy address in this preview and can hit the 20/minute process-local limit; wait for the window rather than disabling it.
