import numpy as np
from fastapi import HTTPException
class Explanations:
    def __init__(self,models): self.models=models
    def explain(self,key,features):
        wrapper=self.models.get(key)
        self.models.validate(key,features)
        if key!='overall_selected':
            raise HTTPException(501,'ANN explanation requires an approved representative background artifact')
        try:
            import shap
            with self.models.locks[key]:
                pipeline=wrapper.inference
                data=np.asarray(pipeline.preprocessor.transform(pipeline._prepare(features)),dtype=np.float32)
                explainer=shap.TreeExplainer(pipeline.model,model_output='raw')
                values=explainer(data)
                contributions=values.values[0]
                order=np.argsort(np.abs(contributions))[::-1][:10]
                return {'method':'TreeSHAP','output_space':'raw_margin_log_odds','base_value':float(np.asarray(values.base_values).ravel()[0]),'features':[{'feature':pipeline.feature_names[i],'contribution':float(contributions[i]),'direction':'increases' if contributions[i]>0 else 'decreases'} for i in order],'notice':'Model contributions are associations, not causal evidence.'}
        except Exception as e: raise HTTPException(503,'Explanation unavailable') from e
