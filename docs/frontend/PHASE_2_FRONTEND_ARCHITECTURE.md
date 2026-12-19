# Frontend architecture

The frontend is a new `frontend/` directory inside the existing project. The backend, research code, model artifacts and previous tests are preserved. Aurelia is the presentation brand chosen for the application.

Next.js App Router serves the workspace through `src/app/[[...route]]/page.tsx`. `Application.tsx` maps the documented UI paths to client screens, establishes the authenticated user context and renders the responsive shell. Authentication remains available at `/login`. Workspace screens and the WebGL vehicle are loaded through dynamic imports. React context owns the current user; React Hook Form owns form state; component state owns transient filters and dialogs. No additional state library or animation engine was necessary.

`Screens.tsx` implements dashboard, dossier, prediction results/history, investigations, comparison, model information and profile views. `ClaimForm.tsx` handles the metadata-driven six-step claim flow. `ui.tsx` contains shared controls, status states, pagination, request lifecycle handling and animated numbers. `Charts.tsx` wraps Recharts with a consistent visual grammar. `Scene.tsx` owns visibility, fallback and accessibility controls; `Vehicle.tsx` owns the original procedural Three.js scene.

`lib/types.ts` defines the inspected backend response contracts. `lib/api.ts` centralizes endpoint calls and status errors. `lib/forms.ts` constructs strict Zod schemas from actual metadata. All 29 raw feature keys are preserved in metadata order. Categories come from the API's fitted encoder values. A small metadata snapshot used by unit tests was read from the actual saved preprocessor, not invented.

The Next.js server route `api/backend/[...path]` is a same-origin proxy with an endpoint allowlist, mutation Origin check, timeouts and private session cookies. It forwards bearer credentials to FastAPI and keeps both tokens out of client JavaScript. Loading, empty, permission, unavailable-model and network errors have separate UI states. No application runtime uses fixture data.

Dependencies are pinned in package.json and package-lock.json. Tailwind CSS provides the utility pipeline, while CSS design tokens and semantic classes define the visual system. GSAP was omitted because the interface does not need a separate animation timeline engine. Framer Motion handles interface motion and React Three Fiber handles scene animation.
