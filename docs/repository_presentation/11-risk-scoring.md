# Fraud risk scoring

The application calculates `risk_score = probability × 100`. Categories are Low below 30, Medium from 30 to below 60, High from 60 to below 80, and Critical from 80 to 100.

Investigation priority is separate: Review applies when the model-specific decision probability meets its saved threshold; otherwise the signal is Routine. These outputs support human review. They do not establish fraud, deny a claim or replace an investigator’s decision.
