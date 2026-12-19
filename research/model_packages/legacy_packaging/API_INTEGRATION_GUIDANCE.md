# API integration guidance

Generated from the inspected final model package.
Package validation status: **PASSED WITH CALIBRATION WARNING**.

## Loading and initialization

Install the packages listed in `dependencies.txt`.
Import `FraudInference` from `inference_pipeline.py`.
Initializer signature: `(self, package_dir)`
Selected model file: `xgboost_standard.joblib`
The initializer loads the saved model and fitted preprocessor.

## Required input fields

- `Age`: numeric
- `Deductible`: numeric
- `Month`: categorical
- `WeekOfMonth`: categorical
- `DayOfWeek`: categorical
- `Make`: categorical
- `AccidentArea`: categorical
- `DayOfWeekClaimed`: categorical
- `MonthClaimed`: categorical
- `WeekOfMonthClaimed`: categorical
- `Sex`: categorical
- `MaritalStatus`: categorical
- `Fault`: categorical
- `PolicyType`: categorical
- `VehicleCategory`: categorical
- `VehiclePrice`: categorical
- `DriverRating`: categorical
- `Days_Policy_Accident`: categorical
- `Days_Policy_Claim`: categorical
- `PastNumberOfClaims`: categorical
- `AgeOfVehicle`: categorical
- `AgeOfPolicyHolder`: categorical
- `PoliceReportFiled`: categorical
- `WitnessPresent`: categorical
- `AgentType`: categorical
- `AddressChange_Claim`: categorical
- `NumberOfCars`: categorical
- `Year`: categorical
- `BasePolicy`: categorical

Supply one record as a Python dictionary or multiple records as a pandas DataFrame.
Every required column must be present. The trained preprocessor handles
missing values within supplied columns. Extra columns are ignored.
Prediction signature: `(self, records)`

## Synthetic software-test input

The following dictionary is synthetic. It is not a real claim:

{'Age': 0.0, 'Deductible': 0.0, 'Month': 'Jan', 'WeekOfMonth': 'Unknown', 'DayOfWeek': 'Unknown', 'Make': 'Unknown', 'AccidentArea': 'Unknown', 'DayOfWeekClaimed': 'Unknown', 'MonthClaimed': 'Jan', 'WeekOfMonthClaimed': 'Unknown', 'Sex': 'Unknown', 'MaritalStatus': 'Unknown', 'Fault': 'Unknown', 'PolicyType': 'Unknown', 'VehicleCategory': 'Unknown', 'VehiclePrice': 'Unknown', 'DriverRating': 'Unknown', 'Days_Policy_Accident': 'Unknown', 'Days_Policy_Claim': 'Unknown', 'PastNumberOfClaims': 'Unknown', 'AgeOfVehicle': 'Unknown', 'AgeOfPolicyHolder': 'Unknown', 'PoliceReportFiled': 'Unknown', 'WitnessPresent': 'Unknown', 'AgentType': 'Unknown', 'AddressChange_Claim': 'Unknown', 'NumberOfCars': 'Unknown', 'Year': 'Unknown', 'BasePolicy': 'Unknown'}

## Output structure

The `predict` method returns a pandas DataFrame with:

- `fraud_probability`: original model probability
- `calibrated_probability`: calibrated value when available; otherwise missing
- `probability_for_decision`: probability used for the decision
- `risk_score`: decision probability multiplied by 100
- `risk_category`: proposed operational category
- `selected_decision_threshold`: saved validation-selected threshold
- `model_identifier`: packaged model ID
- `investigation_priority`: Review or Routine
- `calibration_method`: selected method

Verified calibration status: **NOT CALIBRATED**.
Selected calibration method: `original`.
Selected decision threshold: `0.11645477`.

## Error handling and intended use

Missing required fields raise `ValueError`. Model or artifact loading
errors should stop API startup. Do not refit preprocessing or change
feature order in the application. Risk scores support human investigation;
they do not prove fraud or justify automatic claim rejection.
