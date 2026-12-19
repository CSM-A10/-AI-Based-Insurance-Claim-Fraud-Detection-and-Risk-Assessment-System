# Phase 4 final acceptance report

## Repository and publication

- Repository: CSM-A10/-AI-Based-Insurance-Claim-Fraud-Detection-and-Risk-Assessment-System
- URL: https://github.com/CSM-A10/-AI-Based-Insurance-Claim-Fraud-Detection-and-Risk-Assessment-System
- Existing local branch: work; intended destination: existing main branch through a normal fast-forward push.
- Source/base commit: 3f93213399d8b04792323134d382c88aaf0376f7.
- Requested author: Vishnuvardhan4238 <eaglekpbh2323@gmail.com>.
- Verified replacement commit: `024be358ae4f78e3a34b58f30c18683cb09e5df4`. Normal push to main succeeded; git ls-remote and a fresh fetch both matched this hash. GitHub returned200 for the commit tree, rendered the new README, and served a byte-identical raw README.
- This report records that verified replacement in a subsequent documentation-only commit. The current branch-tip hash is available through `git log -1 --format=fuller` and the final delivery report; a document cannot contain the hash of its own commit.
- Git author and committer metadata were verified as Vishnuvardhan4238 <eaglekpbh2323@gmail.com>; GitHub account/email association is not asserted.
- Repository visibility: GitHub anonymous HTML returned200 and identifies the exact repository as Public (isPrivate=false). No visibility change was performed.

## Research deliverables

The authoritative ZIP was inspected and extracted privately: 25,549,337 bytes, 474 entries, 448 files. The source inventory accounts for 345 included files, 91 excluded files and 12 exact-content deduplications. All eight notebook cell sources remain unchanged; outputs/execution counters were cleared for public release. Seven final experiment families, training configurations/histories, aggregate reports, calibrators, SHAP plots and two self-contained deployment packages are retained. Intermediate checkpoints and row-level files remain in the private original source.

The privately audited dataset is 15,420 × 33, with 14,497 genuine / 923 reported-fraud labels and 1994–1996 years. Redistribution rights remain unverified; raw data and per-record derivatives are excluded. Dataset acquisition cannot be represented as a verified public licence/download source.

The 28-section [research report](../../research/documentation/academic_research_report.md), five verified method references, eight notebooks, original aggregate evidence and 19 newly generated sourced figures are present. Seven latest test rows were independently reconciled with saved probabilities. Standard XGBoost is the overall model; cost-sensitive ANN is the research comparator. Latest ANN accuracy 82.23%, recall 50.00%, AP 0.1729 differs from older reports; the discrepancy is documented without overwriting original evidence. XGBoost original probabilities and ANN Platt calibration, version 2.0.0 and exact thresholds remain unchanged. Manifests verify 13 deployment files.

Reproducibility includes historical environment records, workspace reconstruction, notebook order, original packaging code, current inference requirements and aggregate-chart regeneration. Training was not rerun. A sanitized archive builder is provided; the raw original ZIP is not a public release asset.

## Application preservation

FastAPI backend, Next.js frontend, PostgreSQL models/migrations, shared ValidatedFraudInference, source tests and Phase 3 transaction/idempotency fixes are preserved. No source logic or model weights were changed. Forty-one application/test files were compared byte-for-byte against the prior working application. Deployment packages have a single canonical location at research/model_packages (each bundle keeps its own required preprocessor).

Ten screen families remain functional: auth, dashboard, claims, assessment, investigations, claim details/SHAP, history, comparison, model information and profile. Live browser tests use real synthetic database records and predictions. Gold/white/ivory styling, procedural vehicle/shield, scanning and responsive fallbacks remain. No photorealistic GLB claim is made.

Database migrations, ownership authorization, rotating/revoked sessions, claims/predictions, saved risk output, investigation history and analytics pass local tests. XGBoost TreeSHAP is real, in raw-margin log odds. ANN explanations return explicit 501. No live accuracy or confirmed-fraud analytics is invented.

## Quality evidence

- Backend and original model suite: 50 tests passed  + 14 subtests; 1 dependency warning.
- Frontend: 15 unit tests passed; lint, strict type check and production build passed.
- Chromium: 17 tests passed, including actual model flows and six responsive widths.
- Fresh PostgreSQL schema upgrade/downgrade/reupgrade:passed, revision 002 and 13 tables including migration tracking.
- pip check:passed; scikit-learn 1.6.1 preserved.
- Notebook source, artifact integrity and application preservation checks:passed.
- Exact private runtime credential scan:passed, with no secret values printed.
- Current relative Markdown links and required public structure are checked by scripts/validation/repository_quality.py.

See [commands, counts and evidence](../testing/README.md). CI workflows are supplied; remote execution is not presumed from local success.

## Security, licensing and exclusions

No .env secrets, runtime credential files, database dumps, logs containing private tokens, original insurance CSV, split rows, per-record predictions/errors or intermediate training checkpoints are intended for publication. Notebook outputs and local waterfall examples are withheld because they can reveal rows. The old ABSTRACT.pdf is excluded because it contains student registration identifiers and proposal-only capabilities; it remains in the private backup and existing history. All exclusions and deduplication destinations are in [the inventory](RESEARCH_SOURCE_INVENTORY.csv). Full original ZIP and checkout backup are retained privately in the Cloud workspace. Caches/build outputs stay ignored. Existing MIT attribution is preserved; it does not grant dataset rights. Git history is preserved rather than rewritten; this audit covers the replacement tree, not a guarantee about every historical commit.

## Deployment status

**Deployment configured but not executed.** Documentation covers Vercel/Render/Supabase options, environment secrets, pooling, migrations, HTTPS/cookies, health, backups, monitoring, rollback and acceptance. The temporary local PostgreSQL stack is not Supabase. No permanent public production URL is advertised. Earlier external Cloud-preview requests were blocked by outbound CONNECT 403; local browser tests do not establish external production acceptance.

## Remaining limitations

Dataset licensing/provenance is incomplete. Historical 1994–1996 data needs contemporary external validation; strict one-shot test independence is limited by previous experimentation. ANN online SHAP lacks an approved background artifact. Page-scoped search filters are documented. Cross-instance BFF refresh coordination and shared gateway rate limiting must be addressed before horizontally scaled/serverless production. Managed PostgreSQL pool compatibility, Docker image builds, hosted CI and external production workflows require their own execution evidence. No training rerun or fabricated results are claimed.

## Changed-file review

[Exact changed paths](CHANGED_FILES.tsv) list new files, removals and moves against the preserved base commit. [Old content disposition](OLD_CONTENT_DISPOSITION.csv) records why earlier scaffold files were replaced or excluded. The working-tree move preserved .git, the work branch and every historical commit. All application suites were rerun from the final repository root after replacement and passed with the same counts. A clean Git-index export also passed repository checks, preventing ignored local files from concealing missing public artifacts.

## Publication result

**Replacement successfully published and remotely verified.** The target remains public, main contains the consolidated tree, and the preserved base is an ancestor. No force push, history rewrite, repository recreation or visibility change occurred. [Machine-readable publication evidence](PUBLICATION_VERIFICATION.json) records the verified replacement commit and checks. A following documentation-only commit records these results; the application/research content is unchanged.

The local sanitized research archive contains400 files and is14,815,764 bytes; [its manifest](SANITIZED_ARCHIVE_MANIFEST.json) gives SHA256. ZIP integrity and every archived source byte were checked against the repository. It was not uploaded as a GitHub Release asset. Source is available through the public repository and the archive builder; the raw original training ZIP remains private because redistribution permission is unresolved.

Final checks: backend50 +14 subtests; frontend15 unit; Chromium17; lint/type/build/pip check passed. The public-tree audit passed3,962 checks before the replacement commit, and a clean index-only export passed independently. Fresh migration roundtrip and all13 deployment hashes passed. No GitHub-hosted workflow execution or Docker image build success is claimed.
