# AI-Based Insurance Claim Fraud Detection and Risk Assessment System

A research-oriented automobile-insurance decision-support project with **two complete components**: seven-model machine-learning research, and an integrated FastAPI/PostgreSQL + Next.js application. Predictions prioritize human investigation; they do not establish fraud or automatically reject claims.

## Contents

- [Research](#research)
- [Results](#results)
- [Calibration and deployment models](#calibration-and-deployment-models)
- [Application](#application)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Run locally](#run-locally)
- [Training and testing](#training-and-testing)
- [Limitations and deployment](#limitations-and-deployment)
- [Citation and licence](#citation-and-licence)
- [Repository presentation guide](#repository-presentation-guide)

## Research

The study compares Logistic Regression, Random Forest, Standard XGBoost, class-weighted XGBoost, baseline ANN, ANN + SMOTENC and cost-sensitive ANN. It examines minority-class capture, false-positive workload, probability quality and explanation. The contribution is comparative evaluation and a reproducible ML-to-application handover, not a newly invented learning algorithm.

The privately audited historical dataset contains **15,420 rows, 33 columns, 14,497 genuine and 923 reported-fraud labels**, spanning **1994–1996**. Raw dataset redistribution rights are unverified, so raw records and row-level derivatives are excluded. [Dataset access policy](research/dataset/README.md).

Read the [28-section research report](research/documentation/academic_research_report.md), [methodology](research/documentation/research_methodology.md), [metric reconciliation](research/documentation/METRIC_RECONCILIATION.md), [original notebooks](research/notebooks), and [verified references](research/documentation/references.md).

## Results

**Held-out test set: 2,313 records (138 reported fraud), using each model's validation-selected probability method and operating threshold.** Values were independently reconciled against the original saved test probabilities, without retraining. AP means average precision, not trapezoidal PR-AUC.

| Model | Accuracy | Fraud precision | Fraud recall | F1 | ROC-AUC | AP | Threshold |
|---|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 80.63% | 13.44% | 41.30% | 20.28% | 0.7729 | 0.1289 | 0.111677800 |
| Random Forest | 83.57% | 17.82% | 48.55% | 26.07% | 0.8079 | 0.2199 | 0.137715042 |
| Standard XGBoost | 83.61% | 20.39% | 60.14% | 30.46% | 0.8491 | 0.2632 | 0.116454770 |
| Class-weighted XGBoost | 83.53% | 19.85% | 57.97% | 29.57% | 0.8441 | 0.2623 | 0.133773681 |
| ANN baseline | 83.70% | 19.12% | 53.62% | 28.19% | 0.8180 | 0.2123 | 0.111452043 |
| ANN + SMOTENC | 82.62% | 17.80% | 52.90% | 26.64% | 0.7999 | 0.2042 | 0.106276417 |
| Cost-Sensitive ANN | 82.23% | 16.79% | 50.00% | 25.14% | 0.8050 | 0.1729 | 0.123409492 |

![Held-out fraud recall](research/results/verified/comparison_recall.png)

Different operating thresholds make these decision-system comparisons, not identical-threshold comparisons. High accuracy alone can conceal near-zero fraud recall. The cost-sensitive ANN is the central research comparator; Standard XGBoost is the validation-selected overall model. Older ANN reports contain other run results and are explicitly separated in the reconciliation document.

[19 figures with source captions and interpretations](research/results/verified/README.md) cover class balance, missingness, Age distribution, model comparisons, confusion matrices, PR/ROC curves, ANN histories, calibration, SHAP importance and risk distribution. [Exact metrics and error counts](research/results/verified/final_test_metrics.csv).

## Calibration and deployment models

XGBoost validation-selection results: original **Brier .047080 / log loss .166004 / ECE .020070**; Platt **.047200 / .165616 / .016925**; isotonic **.047380 / .174688 / .014338**. Each method wins a different metric; none is universally best.

| Role | Package | Probability | Exact threshold |
|---|---|---|---:|
| Overall selected | Standard XGBoost 2.0.0 | Original, uncalibrated | 0.11645477 |
| Research comparator | Cost-Sensitive ANN 2.0.0 | Platt scaling | 0.12340949170261721 |

Both self-contained [packages](research/model_packages/README.md) use 29 ordered raw fields and 157 transformed columns. The API's validated wrapper rejects extra/missing fields and unseen categories; fitted imputers handle explicit nulls. ClaimReportedSameNamedMonth is derived internally. Risk score = 100 × decision probability. Low/Medium/High/Critical bands use 30/60/80 boundaries; Review/Routine uses the separate saved model threshold.

The application provides real XGBoost TreeSHAP in raw-margin log-odds space. Online ANN SHAP remains explicitly unsupported. Historical offline ANN SHAP plots do not imply equivalent application support. Explanations show model associations, not causation.

## Application

Ten screen families: authentication, dashboard, guided claim submission, assessment, investigations, claim details/SHAP, prediction history, model comparison, model information and profile. The gold/white/ivory interface includes an original simplified procedural 3D automobile, shield, scanning, motion, responsive charts and WebGL fallback. It is not a photorealistic licensed vehicle asset.

![Actual application dashboard](docs/screenshots/desktop.png)

The backend supplies authenticated role-aware claims, persistent predictions, risk records, investigations/history, analytics and audit logs. Phase 3's commit-before-response fix and optional PostgreSQL-backed idempotency keys are preserved. The Next.js BFF keeps tokens in HttpOnly cookies and enforces exact Origin validation. Runtime data comes from the API, not fixtures.

**Stack:** Python 3.12, FastAPI, SQLAlchemy, Alembic, PostgreSQL, XGBoost, TensorFlow/Keras, scikit-learn **1.6.1**; Next.js, strict TypeScript, React, Tailwind, React Three Fiber/Three.js, Framer Motion, Recharts, React Hook Form and Zod. Exact application versions remain pinned in the existing manifests.

## Architecture

```mermaid
flowchart LR
  Browser[Next.js UI and 3D] --> BFF[Same-origin BFF / HttpOnly cookies]
  BFF --> API[FastAPI / authorization / validation]
  API --> DB[(PostgreSQL)]
  API --> Wrapper[ValidatedFraudInference]
  Wrapper --> XGB[Standard XGBoost]
  Wrapper --> ANN[Cost-Sensitive ANN / Platt]
  API --> SHAP[XGBoost TreeSHAP]
  API --> Human[Risk signals for human investigation]
```

[Detailed diagrams](docs/architecture/README.md), [API contracts](docs/api/README.md), [database](database/README.md), [security](SECURITY.md).

## Repository layout

```text
research/       notebooks, original evidence, verified figures, model packages, report
training/       historical environment and reproducibility/packaging scripts
backend/        FastAPI services, PostgreSQL migrations, tests
frontend/       complete Next.js application and tests
src/            verified shared inference-validation wrapper
tests/          original model validation tests
database/      database setup and schema documentation
deployment/    production options and local Docker configuration
docs/          architecture, API, installation, evidence and handover
scripts/       validation, packaging and temporary preview utilities
.github/       CI and contribution templates
```

## Run locally

Follow [installation](docs/installation/README.md) for PostgreSQL, private environment values and migrations. No production credentials are shipped. From backend/, install `requirements.txt`, set MODEL_ROOT to the repository's research/model_packages directory and run `alembic upgrade head`, then `uvicorn app.main:create_app --factory --host 127.0.0.1 --port 3000`. From frontend/, run `npm ci`, configure BACKEND_API_URL and APP_ORIGIN, then `npm run dev` (port 3100). Never use real customer records for development.

## Training and testing

[Training instructions](training/README.md) preserve the eight original notebook names and Colab execution order. The public workspace reconstruction script restores expected paths; lawful dataset acquisition remains required. The original training ZIP is preserved privately and not republished with restricted rows. A sanitized training-source archive can be generated from this repository.

[Current testing guide and Phase 4 results](docs/testing/README.md) distinguish rerun verification from historical Phase 1–3 counts. CI checks repository quality, frontend lint/types/unit/build and PostgreSQL-backed backend/model tests. Browser tests require a disposable running full stack and a synthetic investigator account. No coverage/deployment badges or unexecuted CI success claims are made.

## Limitations and deployment

Historical data, repeated experimental exposure, selection uncertainty, incomplete dataset provenance, potential group disparities and prevalence drift limit real-world generalization. There is no live accuracy measurement without adjudicated labels. General history/queue filters are page-scoped. ANN online SHAP is unavailable. Multi-instance production requires shared refresh/rate-limit coordination. Local functional 3D checks are not a physical-device performance certification.

[Deployment documentation](deployment/README.md) covers Vercel, Render and Supabase as **future options**. Production deployment has not been executed. Temporary owner-only Cloud previews are not advertised as permanent public websites. User approval of a prior preview is separate from externally verified production acceptance.

## Citation and licence

Use [CITATION.cff](CITATION.cff) for software citation and cite the [original methods](research/documentation/references.md). There is no claimed published research paper. The existing [MIT licence](LICENSE) and original attribution are preserved for project software. Dataset rights are separate and remain unverified; project-generated model artifacts are provided for research with provenance/limitations documented in their cards. [Contributing](CONTRIBUTING.md), [conduct](CODE_OF_CONDUCT.md), [security reporting](SECURITY.md).

## Repository presentation guide

The [repository presentation guide](docs/repository_presentation/README.md) provides focused explanations of the problem, architecture, experiments, deployment packages, installation paths and validation evidence. It is designed for reviewers who want a guided route through the project without replacing the authoritative research and application documentation.

### Project contributor

![AI-Based Insurance Claim Fraud Detection and Risk Assessment System profile artwork](docs/assets/project-profile-4k.png)

**Vishnuvardhan4238** — project contributor and maintainer for this repository presentation. This artwork is a repository profile asset; it does not replace the CSM-A10 organization avatar or any personal GitHub avatar.
