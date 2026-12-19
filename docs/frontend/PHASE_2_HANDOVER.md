# Phase 2 frontend handover

**PHASE_2_READY** — 10 unit tests and 12 browser tests passed; lint, strict type checking and the production build passed. This status covers the frontend phase, not production deployment.

Aurelia implements the ten requested screens with a consistent gold, white and ivory design, an original interactive procedural automobile/shield, scanning, actual-result animation, API-backed charts, metadata-driven claim entry, investigations, model information and secure server-mediated authentication.

Only the new frontend/ and docs/frontend/ trees were created for this phase. Previous backend and ML research files were preserved. The source is uncommitted and was not pushed. Exact file paths are listed in FILES_CHANGED.md.

Start and verification commands are in frontend/README.md. The backend must run with its existing PostgreSQL database and two verified packages. Configure BACKEND_API_URL and APP_ORIGIN in the server environment. The frontend does not need a database connection or access to model artifacts.

Known limitations are inherited backend capabilities or explicit implementation choices. ANN SHAP is unsupported. Live performance metrics require adjudicated labels. Notifications, password recovery and account editing have no backend contracts. Table filters apply to the loaded page. Some claim-scoped investigation and latest-prediction summaries require reading multiple pages until backend filtering is added. The 3D automobile is an original simplified procedural vehicle, not a photorealistic licensed asset. The branding and system-font/Georgia typography were chosen for this implementation.

Phase 3 should verify the deployed same-origin proxy, TLS cookies and exact APP_ORIGIN; choose shared session/refresh coordination for multiple Node workers; verify customer/investigator/operator accounts; validate full workflows, accessibility and mobile GPUs on target devices; and plan operational monitoring, retention and backups with the existing backend. No deployment provider accounts were configured and no production deployment was performed.

Read PHASE_2_TEST_REPORT.md for the final executed acceptance status, counts and evidence. Local API verification does not establish completed production integration.

A bounded read-after-create guard handles an observed transient 404 before inference. The saved claim is retained and prediction POSTs are not automatically retried. Investigate backend commit/visibility timing in Phase 3 without changing model behavior.
