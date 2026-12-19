# Technology stack

The backend uses Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.x, Alembic and PostgreSQL. Model inference uses XGBoost, TensorFlow/Keras, scikit-learn 1.6.1, NumPy, pandas and joblib. Argon2 password hashing and JWT sessions provide the authentication boundary.

The frontend uses Next.js App Router, strict TypeScript, React, Tailwind CSS, React Hook Form, Zod, Recharts, Framer Motion, React Three Fiber and Three.js. The procedural vehicle, shield, scan effect and static fallback are kept in the existing frontend implementation.

Exact application pins are recorded in `backend/requirements.txt` and `frontend/package-lock.json`; this page is a readable summary rather than a second dependency specification.
