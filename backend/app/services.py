from fastapi import HTTPException
from sqlalchemy import select
from .db import Claim,Prediction,Model,Risk,Audit,Investigation,History,Explanation

def audit(db,user,action,row,snapshot=None):
    db.add(Audit(actor_id=user.id,action=action,resource_id=row.id,snapshot=snapshot or {}))
def staff(user):
    if user.role not in ('investigator','admin'): raise HTTPException(403,'Investigator permission required')
def claim(db,user,identifier,include_deleted=False):
    row=db.get(Claim,identifier)
    if not row or (row.deleted and not include_deleted) or (user.role=='customer' and row.user_id!=user.id): raise HTTPException(404,'Claim not found')
    return row

def create_claim(db,user,body,models):
    models.validate('overall_selected',body.features.model_dump())
    row=Claim(user_id=user.id,features=body.features.model_dump(),details=body.details);db.add(row);db.flush();audit(db,user,'claim.create',row)
    return row

def change_claim(db,user,identifier,body,models,delete=False):
    row=claim(db,user,identifier)
    audit(db,user,'claim.delete' if delete else 'claim.update',row,{'features':row.features,'details':row.details})
    if delete: row.deleted=True
    else:
        models.validate('overall_selected',body.features.model_dump())
        row.features=body.features.model_dump();row.details=body.details
    return row

def predict(db,user,body,models):
    c=claim(db,user,body.claim_id)
    result=models.predict(body.model_id,c.features)
    model=db.scalar(select(Model).where(Model.name==body.model_id))
    row=Prediction(claim_id=c.id,model_id=model.id,features_snapshot=c.features,result=result);db.add(row);db.flush()
    db.add(Risk(prediction_id=row.id,result={k:result[k] for k in ('risk_score','risk_category','investigation_priority','selected_decision_threshold')}))
    audit(db,user,'prediction.create',row)
    return row

def prediction(db,user,identifier):
    row=db.get(Prediction,identifier)
    if not row: raise HTTPException(404,'Prediction not found')
    claim(db,user,row.claim_id,True)
    return row

def investigation(db,user,identifier):
    staff(user);row=db.get(Investigation,identifier)
    if not row: raise HTTPException(404,'Investigation not found')
    return row

def investigate(db,user,body,identifier=None):
    staff(user)
    if identifier:
        row=investigation(db,user,identifier);row.status=body.status;row.notes=body.notes
    else:
        claim(db,user,body.claim_id);row=Investigation(claim_id=body.claim_id,investigator_id=user.id,status='open',notes=body.notes);db.add(row);db.flush()
    db.add(History(investigation_id=row.id,actor_id=user.id,status=row.status,notes=row.notes));audit(db,user,'investigation.change',row)
    return row

def explanation(db,user,identifier,service):
    row=prediction(db,user,identifier)
    existing=db.scalar(select(Explanation).where(Explanation.prediction_id==row.id))
    if existing: return existing.result
    result=service.explain(row.result['model_id'],row.features_snapshot)
    db.add(Explanation(prediction_id=row.id,result=result));return result
