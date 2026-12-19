# Architecture of the preserved system

These diagrams describe inspected implementation and research records. Production services are not represented as already deployed.

## 1. System architecture

```mermaid
flowchart LR
 UI[Next.js UI] --> BFF[Same-origin BFF]
 BFF --> API[FastAPI]
 API --> DB[(PostgreSQL)]
 API --> V[ValidatedFraudInference]
 V --> X[XGBoost original]
 V --> A[ANN and Platt]
 API --> S[TreeSHAP]
```

The browser uses HttpOnly cookies; the BFF forwards bearer tokens server-side. Neither model is substituted for the other.

## 2. Research methodology

```mermaid
flowchart LR
 D[Historical dataset audit] --> Split[Stratified 70 / 15 / 15]
 Split --> Train[Training experiments]
 Train --> Val[Validation selection]
 Val --> Cal[Calibration and threshold selection]
 Cal --> Test[Held-out test evaluation]
 Test --> P[Packaging and application verification]
```

This represents the recorded workflow, not a claim that training was rerun during consolidation. Repeated historical experiments are a validity limitation.

## 3. Fitted preprocessing

```mermaid
flowchart LR
 Input[29 raw fields] --> Validate[Exact keys and fitted categories]
 Validate --> Derive[Internal same-named-month flag]
 Derive --> N[Age and Deductible: median then scaling]
 Derive --> C[Categorical: mode then one-hot encoding]
 N --> Out[157 ordered transformed features]
 C --> Out
```

Imputers/encoders were fitted on training data; the application preserves them unchanged.

## 4. Seven experiments

```mermaid
flowchart TD
 T[Common training split] --> LR[Logistic regression / balanced]
 T --> RF[Random forest / balanced]
 T --> X[Standard XGBoost]
 T --> W[Weighted XGBoost]
 T --> B[Baseline ANN]
 T --> S[Training-only SMOTENC / ANN]
 T --> C[Cost-sensitive ANN]
 LR --> E[Validation selection and final test comparison]
 RF --> E
 X --> E
 W --> E
 B --> E
 S --> E
 C --> E
```

Standard XGBoost is the overall selected model. Cost-sensitive ANN is the research comparator; the seven rows use model-specific selected operating points.

## 5. Calibration workflow

```mermaid
flowchart LR
 V[Validation split] --> F[Calibration fit subset 1156]
 V --> S[Selection subset 1157]
 F --> P[Platt and isotonic candidates]
 O[Original probabilities] --> Compare[Brier / log loss / ECE]
 P --> Compare
 S --> Compare
 Compare --> X[XGBoost: retain original]
 Compare --> A[Cost ANN: select Platt]
 X --> T[Threshold configuration and untouched test evaluation]
 A --> T
```

Calibration method selection precedes final test measurement. The saved XGBoost package is not post-hoc calibrated.

## 6. Risk assessment

```mermaid
flowchart LR
 I[Claim features] --> P[Preprocess]
 P --> M[Selected model]
 M --> D[Decision probability]
 D --> R[Score = 100 times probability]
 R --> B[Low / Medium / High / Critical]
 D --> T[Compare with saved model threshold]
 T --> Q[Routine or Review]
 B --> H[Human investigation]
 Q --> H
```

Risk category and threshold-based priority are independent summaries. No automatic claim rejection or proof of fraud is implied.

## 7. SHAP explanation

```mermaid
flowchart LR
 P[Stored prediction feature snapshot] --> V[Validate and transform]
 V --> Choice{Model}
 Choice -->|XGBoost| Tree[TreeSHAP raw log odds]
 Tree --> Top[Top ten signed transformed contributions]
 Top --> DB[Store and show explanation]
 Choice -->|ANN| U[501 unsupported: approved background absent]
```

Offline research ANN plots are retained separately. Their existence does not make online ANN explanation supported.

## 8. Backend modules

```mermaid
flowchart LR
 Request[HTTP request] --> Main[main.py routes and dependencies]
 Main --> Schemas[Pydantic request schemas]
 Main --> Security[security.py and role checks]
 Main --> Services[services.py business operations]
 Services --> ML[ml.py / validated wrapper]
 Services --> Explain[explain.py]
 Services --> DB[db.py / SQLAlchemy]
 Main --> Keys[idempotency.py]
 DB --> Commit[Commit before success response]
```

Synchronous handlers run outside the event loop. Model operations use per-model locks and a startup registry.

## 9. Frontend modules

```mermaid
flowchart LR
 R[App Router catch-all] --> Shell[Sidebar / header / responsive shell]
 Shell --> Screens[Ten screen families]
 Screens --> Form[React Hook Form / Zod]
 Screens --> Charts[Recharts]
 Screens --> Scene[Lazy R3F car / shield / scan]
 Scene --> Fall[Static and reduced-motion fallback]
 Screens --> Client[Typed API client]
 Client --> Proxy[Same-origin route handler]
```

The application uses real backend responses. Endpoint fixtures are isolated to tests; no live accuracy is invented.

## 10. Database relationships

```mermaid
erDiagram
 ROLES ||--o{ USERS : grants
 USERS ||--o{ SESSIONS : owns
 USERS ||--o{ CLAIMS : submits
 CLAIMS ||--o{ PREDICTIONS : assessed
 MODEL_METADATA ||--o{ PREDICTIONS : identifies
 PREDICTIONS ||--o| RISK_ASSESSMENTS : records
 PREDICTIONS ||--o| EXPLANATIONS : explains
 CLAIMS ||--o{ INVESTIGATIONS : reviewed
 USERS ||--o{ INVESTIGATIONS : assigned
 INVESTIGATIONS ||--o{ INVESTIGATION_HISTORY : tracks
 USERS ||--o{ AUDIT_LOGS : acts
 USERS ||--o{ IDEMPOTENCY_KEYS : scopes
```

See database/README.md and migrations for exact keys, indexes, JSON payloads and soft deletion.

## 11. Actual temporary execution topology

```mermaid
flowchart LR
 Owner[Owner browser] --> Preview[Authenticated Cloud HTTP preview]
 Preview --> Next[Next.js port 3100]
 Next --> API[Private FastAPI port 3000]
 API --> PG[Docker PostgreSQL / loopback 55432]
 API --> Files[Local verified model packages]
```

This is the Phase 3 local topology, not production hosting. Phase 4 reruns isolated browser tests on ports3102/3002. External preview reachability was not established by local tests; future Vercel/Render/Supabase options are documented separately.

## 12. Complete user journey

```mermaid
flowchart TD
 Login[Register / login] --> Role{Role}
 Role -->|Customer| Claim[29-field claim form and review]
 Claim --> Save[Persist claim]
 Save --> Select[Choose model]
 Select --> Predict[Persist assessment and risk]
 Predict --> Detail[History and explanation]
 Role -->|Staff| Queue[Investigation queue]
 Queue --> Review[Status / notes / history]
 Review --> Analytics[Database-backed analytics]
 Detail --> Human[Human decision support]
 Analytics --> Human
```

Customers see their own records. Investigator/admin permissions are enforced server-side. No self-service role escalation exists.
