# Data preprocessing

The final packages accept 29 ordered raw fields. `ClaimReportedSameNamedMonth` is derived internally. Numeric inputs use fitted median imputation and scaling; categorical inputs use fitted most-frequent imputation and one-hot encoding, producing 157 transformed model features.

The API validates exact field names, finite numeric values and categories learned by each fitted encoder before invoking the original inference pipeline. Nulls remain available to the fitted imputers. It does not add claim amount, `PolicyNumber` or the target label. The generated schema is available at [`docs/api/model_input_schema.json`](../api/model_input_schema.json).
