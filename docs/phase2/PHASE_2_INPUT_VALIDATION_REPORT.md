# Phase 2 input validation report

**PHASE_2_READY** for backend integration through `ValidatedFraudInference`. Both packaged models and fitted preprocessors loaded. Validation runs before the unchanged package inference code. The full FastAPI backend remains future work.

## Files created or modified

- Created `src/phase2_input_validation.py`.
- Created `tests/test_phase2_input_validation.py`.
- Created `docs/phase2/PHASE_2_INPUT_VALIDATION_REPORT.md`.
- Updated `docs/phase2/PHASE_2_TEST_RESULTS.md`.
- Updated `docs/phase2/PHASE_2_MODEL_HANDOVER_REPORT.md` to reflect this verification.

## Rules

The wrapper requires exactly the 29 fields listed in each package metadata file. It rejects missing and extra names. `Age` and `Deductible` must be finite real numbers or null. Numeric strings, booleans, infinities and NaN are rejected. Categorical values must belong to the categories read from that package’s fitted `OneHotEncoder`, or be null. Null values pass through to the existing fitted imputers. `ClaimReportedSameNamedMonth` remains derived by the original inference module and is not an input field. No model weights, thresholds, calibrators or preprocessors were changed.

## Actual fitted categorical values

| Field | XGBoost fitted values | ANN fitted values |
|---|---|---|
| `Month` | `Apr`, `Aug`, `Dec`, `Feb`, `Jan`, `Jul`, `Jun`, `Mar`, `May`, `Nov`, `Oct`, `Sep` | `Apr`, `Aug`, `Dec`, `Feb`, `Jan`, `Jul`, `Jun`, `Mar`, `May`, `Nov`, `Oct`, `Sep` |
| `WeekOfMonth` | `1`, `2`, `3`, `4`, `5` | `1`, `2`, `3`, `4`, `5` |
| `DayOfWeek` | `Friday`, `Monday`, `Saturday`, `Sunday`, `Thursday`, `Tuesday`, `Wednesday` | `Friday`, `Monday`, `Saturday`, `Sunday`, `Thursday`, `Tuesday`, `Wednesday` |
| `Make` | `Accura`, `BMW`, `Chevrolet`, `Dodge`, `Ferrari`, `Ford`, `Honda`, `Jaguar`, `Lexus`, `Mazda`, `Mecedes`, `Mercury`, `Nisson`, `Pontiac`, `Porche`, `Saab`, `Saturn`, `Toyota`, `VW` | `Accura`, `BMW`, `Chevrolet`, `Dodge`, `Ferrari`, `Ford`, `Honda`, `Jaguar`, `Lexus`, `Mazda`, `Mecedes`, `Mercury`, `Nisson`, `Pontiac`, `Porche`, `Saab`, `Saturn`, `Toyota`, `VW` |
| `AccidentArea` | `Rural`, `Urban` | `Rural`, `Urban` |
| `DayOfWeekClaimed` | `0`, `Friday`, `Monday`, `Saturday`, `Sunday`, `Thursday`, `Tuesday`, `Wednesday` | `0`, `Friday`, `Monday`, `Saturday`, `Sunday`, `Thursday`, `Tuesday`, `Wednesday` |
| `MonthClaimed` | `0`, `Apr`, `Aug`, `Dec`, `Feb`, `Jan`, `Jul`, `Jun`, `Mar`, `May`, `Nov`, `Oct`, `Sep` | `0`, `Apr`, `Aug`, `Dec`, `Feb`, `Jan`, `Jul`, `Jun`, `Mar`, `May`, `Nov`, `Oct`, `Sep` |
| `WeekOfMonthClaimed` | `1`, `2`, `3`, `4`, `5` | `1`, `2`, `3`, `4`, `5` |
| `Sex` | `Female`, `Male` | `Female`, `Male` |
| `MaritalStatus` | `Divorced`, `Married`, `Single`, `Widow` | `Divorced`, `Married`, `Single`, `Widow` |
| `Fault` | `Policy Holder`, `Third Party` | `Policy Holder`, `Third Party` |
| `PolicyType` | `Sedan - All Perils`, `Sedan - Collision`, `Sedan - Liability`, `Sport - All Perils`, `Sport - Collision`, `Sport - Liability`, `Utility - All Perils`, `Utility - Collision`, `Utility - Liability` | `Sedan - All Perils`, `Sedan - Collision`, `Sedan - Liability`, `Sport - All Perils`, `Sport - Collision`, `Sport - Liability`, `Utility - All Perils`, `Utility - Collision`, `Utility - Liability` |
| `VehicleCategory` | `Sedan`, `Sport`, `Utility` | `Sedan`, `Sport`, `Utility` |
| `VehiclePrice` | `20000 to 29000`, `30000 to 39000`, `40000 to 59000`, `60000 to 69000`, `less than 20000`, `more than 69000` | `20000 to 29000`, `30000 to 39000`, `40000 to 59000`, `60000 to 69000`, `less than 20000`, `more than 69000` |
| `DriverRating` | `1`, `2`, `3`, `4` | `1`, `2`, `3`, `4` |
| `Days_Policy_Accident` | `1 to 7`, `15 to 30`, `8 to 15`, `more than 30`, `none` | `1 to 7`, `15 to 30`, `8 to 15`, `more than 30`, `none` |
| `Days_Policy_Claim` | `15 to 30`, `8 to 15`, `more than 30`, `none` | `15 to 30`, `8 to 15`, `more than 30`, `none` |
| `PastNumberOfClaims` | `1`, `2 to 4`, `more than 4`, `none` | `1`, `2 to 4`, `more than 4`, `none` |
| `AgeOfVehicle` | `2 years`, `3 years`, `4 years`, `5 years`, `6 years`, `7 years`, `more than 7`, `new` | `2 years`, `3 years`, `4 years`, `5 years`, `6 years`, `7 years`, `more than 7`, `new` |
| `AgeOfPolicyHolder` | `16 to 17`, `18 to 20`, `21 to 25`, `26 to 30`, `31 to 35`, `36 to 40`, `41 to 50`, `51 to 65`, `over 65` | `16 to 17`, `18 to 20`, `21 to 25`, `26 to 30`, `31 to 35`, `36 to 40`, `41 to 50`, `51 to 65`, `over 65` |
| `PoliceReportFiled` | `No`, `Yes` | `No`, `Yes` |
| `WitnessPresent` | `No`, `Yes` | `No`, `Yes` |
| `AgentType` | `External`, `Internal` | `External`, `Internal` |
| `AddressChange_Claim` | `1 year`, `2 to 3 years`, `4 to 8 years`, `no change`, `under 6 months` | `1 year`, `2 to 3 years`, `4 to 8 years`, `no change`, `under 6 months` |
| `NumberOfCars` | `1 vehicle`, `2 vehicles`, `3 to 4`, `5 to 8`, `more than 8` | `1 vehicle`, `2 vehicles`, `3 to 4`, `5 to 8`, `more than 8` |
| `Year` | `1994`, `1995`, `1996` | `1994`, `1995`, `1996` |
| `BasePolicy` | `All Perils`, `Collision`, `Liability` | `All Perils`, `Collision`, `Liability` |

## Dependency and test evidence

Local environment used Python 3.12.14, scikit-learn 1.6.1, XGBoost 3.4.1, TensorFlow 2.22.0, NumPy 2.5.5, pandas 3.1.2 and joblib 1.6.0. The test command and per-model results appear in `PHASE_2_TEST_RESULTS.md`. No required check remains failing. The validated wrapper must be used by the future backend because direct calls to the original inference class still have its original permissive input behavior. Model packages remain in the supplied ZIP and temporary verification directory, so deployment still needs the storage handover described in `MODEL_STORAGE_AND_HANDOVER_GUIDE.md`.
