# Phase 2 model handover

**Status PHASE_2_READY following the input validation fix.** Both packaged models loaded and predicted on one synthetic record. The ZIP is the research source. The connected GitHub checkout contains only Week 1 EDA code and reports. No existing tracked file was replaced. Artifacts were extracted to `/tmp/phase2` for inspection, not copied into GitHub.

## Verified package settings

| Package | Version | Calibration | Threshold | Model |
|---|---|---|---|---|
| Overall_Selected_Model | 2.0.0 | original, uncalibrated | 0.11645477 | xgboost_standard.joblib |
| Research_Cost_Sensitive_ANN | 2.0.0 | platt | 0.12340949170261721 | ann_cost_sensitive.keras |

Both metadata files specify the same ordered 29 raw inputs. Both saved preprocessors produce 157 ordered transformed columns. Numeric fields use median imputation and standard scaling. Categorical fields use most frequent imputation and one hot encoding with `handle_unknown='ignore'`. The inference code derives `ClaimReportedSameNamedMonth` from `Month` and `MonthClaimed` before transformation. This derived field is not an API input.

## Raw input schema

Every field is required as a key. Values can be missing and are imputed by the preprocessor. Categories below are the fitted encoder's observed values. Numeric ranges are not documented in the packages.

| Order | Field | Type | Observed categories or range |
|---|---|---|---|
| 1 | `Age` | numeric | No range documented |
| 2 | `Deductible` | numeric | No range documented |
| 3 | `Month` | categorical | Apr, Aug, Dec, Feb, Jan, Jul, Jun, Mar, May, Nov, Oct, Sep |
| 4 | `WeekOfMonth` | categorical | 1, 2, 3, 4, 5 |
| 5 | `DayOfWeek` | categorical | Friday, Monday, Saturday, Sunday, Thursday, Tuesday, Wednesday |
| 6 | `Make` | categorical | Accura, BMW, Chevrolet, Dodge, Ferrari, Ford, Honda, Jaguar, Lexus, Mazda, Mecedes, Mercury, Nisson, Pontiac, Porche, Saab, Saturn, Toyota, VW |
| 7 | `AccidentArea` | categorical | Rural, Urban |
| 8 | `DayOfWeekClaimed` | categorical | 0, Friday, Monday, Saturday, Sunday, Thursday, Tuesday, Wednesday |
| 9 | `MonthClaimed` | categorical | 0, Apr, Aug, Dec, Feb, Jan, Jul, Jun, Mar, May, Nov, Oct, Sep |
| 10 | `WeekOfMonthClaimed` | categorical | 1, 2, 3, 4, 5 |
| 11 | `Sex` | categorical | Female, Male |
| 12 | `MaritalStatus` | categorical | Divorced, Married, Single, Widow |
| 13 | `Fault` | categorical | Policy Holder, Third Party |
| 14 | `PolicyType` | categorical | Sedan - All Perils, Sedan - Collision, Sedan - Liability, Sport - All Perils, Sport - Collision, Sport - Liability, Utility - All Perils, Utility - Collision, Utility - Liability |
| 15 | `VehicleCategory` | categorical | Sedan, Sport, Utility |
| 16 | `VehiclePrice` | categorical | 20000 to 29000, 30000 to 39000, 40000 to 59000, 60000 to 69000, less than 20000, more than 69000 |
| 17 | `DriverRating` | categorical | 1, 2, 3, 4 |
| 18 | `Days_Policy_Accident` | categorical | 1 to 7, 15 to 30, 8 to 15, more than 30, none |
| 19 | `Days_Policy_Claim` | categorical | 15 to 30, 8 to 15, more than 30, none |
| 20 | `PastNumberOfClaims` | categorical | 1, 2 to 4, more than 4, none |
| 21 | `AgeOfVehicle` | categorical | 2 years, 3 years, 4 years, 5 years, 6 years, 7 years, more than 7, new |
| 22 | `AgeOfPolicyHolder` | categorical | 16 to 17, 18 to 20, 21 to 25, 26 to 30, 31 to 35, 36 to 40, 41 to 50, 51 to 65, over 65 |
| 23 | `PoliceReportFiled` | categorical | No, Yes |
| 24 | `WitnessPresent` | categorical | No, Yes |
| 25 | `AgentType` | categorical | External, Internal |
| 26 | `AddressChange_Claim` | categorical | 1 year, 2 to 3 years, 4 to 8 years, no change, under 6 months |
| 27 | `NumberOfCars` | categorical | 1 vehicle, 2 vehicles, 3 to 4, 5 to 8, more than 8 |
| 28 | `Year` | categorical | 1994, 1995, 1996 |
| 29 | `BasePolicy` | categorical | All Perils, Collision, Liability |

No claim amount belongs in model input. Additional claim details belong in application records. Unknown categories are encoded as all zero for that field by the fitted encoder. A future API should reject unsupported values before calling the package, since silent acceptance can produce unreliable predictions. Numeric conversion uses `errors='coerce'`, so the future API must reject invalid numeric strings. The package currently ignores extra fields.

## Decision logic

Decision probability is the original XGBoost probability or Platt calibrated ANN probability. Risk score equals 100 times decision probability. Score under 30 is Low, under 60 Medium, under 80 High, otherwise Critical. Priority is Review when decision probability reaches the saved threshold, otherwise Routine. These scores support human review.

## Warnings

The packages list unpinned dependencies. Local verification required scikit-learn 1.6.1 because a newer release could not deserialize the saved preprocessor. API boundary validation, application generated prediction IDs, deployment storage and clean restore from published artifacts remain for Phase 3. The synthetic input exercises software behavior, not predictive quality.

## Earlier validation failure

Direct calls to the original package inference class accepted an invalid numeric string and an unseen category. The new validation wrapper rejects both cases before calling the unchanged inference class.

## Validation follow-up

`src/phase2_input_validation.py` now validates records using each fitted encoder before calling the unchanged package inference code. Both packages passed the new automated tests. See `PHASE_2_INPUT_VALIDATION_REPORT.md` and the updated test results.
