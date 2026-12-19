# Security

Argon2 hashes passwords. Registration always grants customer permission. A local operator CLI grants investigator/admin permission and audits the change. Customers can access only their own claims and predictions. Investigator and admin roles can manage investigations and view aggregate analytics. Role values are constrained through a roles foreign key.

JWT access tokens expire after 15 minutes, constrain issuer/audience/algorithm and reference a revocable database session. Refresh secrets use cryptographic randomness and are stored as SHA256 hashes, rotated under a row lock, and expire seven days after session creation. Logout revokes the session and existing access tokens. Keep the signing secret outside source control. CORS origins are explicit environment settings.

Sensitive auth endpoints allow 20 requests per client address per minute within one process. Do not trust arbitrary forwarded IP headers. For multiple replicas or workers configure a shared gateway limiter, HTTPS and request body limits. SQLAlchemy bound queries prevent SQL injection. Errors omit claim payloads and stack traces. Structured application logs contain event names and safe context. Audit tables intentionally retain sensitive history and need the same access controls as claim records.

JWT refresh tokens are returned in JSON. The frontend must choose and document secure token storage before implementation, preferably a same-origin server session layer. Do not place long-lived tokens in localStorage by default.
