# Frontend installation

From `frontend/`, run `npm ci`, configure the server-only `BACKEND_API_URL` and exact `APP_ORIGIN`, then use `npm run dev` for local work or `npm run build && npm start` for a production build. The browser talks to the same-origin proxy; backend tokens remain in HttpOnly cookies.

The frontend has explicit loading, error, empty, model-unavailable and reduced-motion states. It expects a running backend and real API responses rather than fixture data during normal use. See `frontend/README.md` for the complete command sequence.
