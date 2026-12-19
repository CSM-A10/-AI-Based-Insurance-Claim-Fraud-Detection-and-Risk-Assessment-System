import hashlib,json,logging,sys,threading
from pathlib import Path
import numpy as np
from fastapi import HTTPException
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from phase2_input_validation import ValidatedFraudInference, InputValidationError
class Models:
    paths={'overall_selected':'Overall_Selected_Model','research_ann':'Research_Cost_Sensitive_ANN'}
    def __init__(self,root):
        self.loaded={};self.locks={};self.states={}
        for key,directory in self.paths.items():
            try:
                p=Path(root)/directory
                for file,digest in json.loads((p/'file_hashes.json').read_text()).items():
                    if Path(file).name != file or hashlib.sha256((p/file).read_bytes()).hexdigest()!=digest:
                        raise ValueError('Artifact integrity failure')
                self.loaded[key]=ValidatedFraudInference(p)
                self.locks[key]=threading.Lock();self.states[key]='ready'
            except Exception:
                logging.getLogger(__name__).error('model_load_failed',extra={'model_id':key})
                self.states[key]='unavailable'
    def get(self,key):
        if key not in self.paths: raise HTTPException(404,'Unknown model')
        if key not in self.loaded: raise HTTPException(503,'Model unavailable')
        return self.loaded[key]
    def validate(self,key,features):
        try: return self.get(key).validate(features)
        except InputValidationError as e: raise HTTPException(422,str(e)) from e
    def predict(self,key,features):
        wrapper=self.get(key);self.validate(key,features)
        try:
            with self.locks[key]: row=wrapper.predict(features).iloc[0].to_dict()
            for k,v in row.items():
                if isinstance(v,(float,np.floating)):
                    row[k]=None if np.isnan(v) and k=='calibrated_probability' else float(v)
            p=row['probability_for_decision']
            if not np.isfinite(p) or not 0<=p<=1: raise ValueError('Invalid output')
            row.update(model_id=key,model_version=wrapper.metadata['package_version'],calibration_status='uncalibrated' if wrapper.metadata['calibration_method']=='original' else 'calibrated')
            return row
        except Exception as e: raise HTTPException(503,'Prediction failed') from e
    def metadata(self,key):
        m=self.get(key)
        return dict(m.metadata,categories={k:sorted(v) for k,v in m.categories.items()})
