# Screen specification

| Screen | Route | Implemented behavior |
|---|---|---|
| Authentication | /login | Login, registration, show/hide password, validation, loading and error states, procedural vehicle/shield |
| Dashboard | / | Role-aware API statistics, recent claims and predictions, interactive risk, trend, investigation and model-usage charts |
| New claim | /claims/new | Five information sections, review step, exact metadata categories, explicit null handling, confirmation and real prediction |
| Assessment result | /predictions/{id} | Animated risk gauge and score, exact probabilities, threshold, calibration, version, human-review notice and SHAP |
| Investigation queue | /investigations | Role protection, claim search, risk/priority/status filters, sorting, pagination, latest recorded claim assessment, review dialog and history |
| Claim dossier | /claims/{id} | Grouped driver/accident/vehicle/policy/claim information, prediction history, selected assessment/SHAP, new inference and investigation status/actions |
| Prediction history | /predictions | Distinct prediction records, claim links, model/risk filters, search, sorting and pagination |
| Model comparison | /comparison | Both actual model configurations and recorded predictions for a supplied claim |
| Model information | /models | Availability, versions, saved thresholds, calibration, input categories, preprocessing and SHAP support |
| Account/profile | /settings | Actual account information, role, application information and logout |

Dashboard analytics are investigator-only in the backend. Customer views show recent accessible records and clearly label their scope. The backend has no total-claims endpoint or adjudicated live-performance metrics. The UI does not substitute invented totals or research metrics. Model usage is explicitly labeled as a count within the latest loaded predictions.

Search, risk/model filters and sorting in paginated prediction/investigation tables apply to the loaded page and are labeled accordingly. The backend provides no equivalent server-side filters. Investigation risk and priority come from the latest timestamped prediction after reading the documented claim prediction pages. The claim investigation section reads the available investigation pages and selects matching claim IDs because a claim-scoped endpoint does not exist.

Unsupported notification, remember-me, password-reset, password-change and profile-edit controls are omitted. Customers cannot manage investigations. No UI automatically rejects claims or calls a model signal proof of fraud.
