"""PostgreSQL integration and real artifact checks. Synthetic records only."""
import uuid
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, func, text, inspect
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session
from app.main import create_app
from app.config import Settings
from app.db import connect, User, Claim, Prediction, Risk, Audit, History, Investigation

@pytest.fixture(scope='module')
def context():
    with TestClient(create_app(), raise_server_exceptions=False) as client:
        credentials={'email':f'phase3-{uuid.uuid4()}@example.test','password':'Synthetic-phase3-password-123'}
        assert client.post('/api/v1/auth/register',json=credentials).status_code==201
        token=client.post('/api/v1/auth/login',json=credentials).json()['access_token']
        headers={'Authorization':'Bearer '+token}
        actor=client.get('/api/v1/auth/me',headers=headers).json()
        engine,sessions=connect(Settings().database_url)
        features={field:None for field in client.app.state.models.get('overall_selected').fields}
        yield client,headers,actor,features,engine,sessions
        engine.dispose()

def test_immediate_create_read_predict_and_idempotency(context):
    c,h,u,f,engine,sessions=context
    key=str(uuid.uuid4()); headers=dict(h,**{'Idempotency-Key':key});body={'features':f}
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses=list(pool.map(lambda _:c.post('/api/v1/claims',headers=headers,json=body),range(4)))
    assert all(r.status_code==201 for r in responses)
    ids={r.json()['id'] for r in responses};assert len(ids)==1
    cid=ids.pop()
    assert c.get('/api/v1/claims/'+cid,headers=h).json()['user_id']==u['id']
    conflict=c.post('/api/v1/claims',headers=headers,json={'features':dict(f,Age=42)})
    assert conflict.status_code==409
    for model in ['overall_selected','research_ann']:
        ph=dict(h,**{'Idempotency-Key':str(uuid.uuid4())})
        payload={'claim_id':cid,'model_id':model}
        first=c.post('/api/v1/predictions',headers=ph,json=payload)
        second=c.post('/api/v1/predictions',headers=ph,json=payload)
        assert first.status_code==second.status_code==201
        assert first.json()['id']==second.json()['id']
        result=first.json()['result']
        assert result['model_id']==model and result['model_version']=='2.0.0'
        assert 0<=result['probability_for_decision']<=1
        assert result['calibration_status']==('uncalibrated' if model=='overall_selected' else 'calibrated')
        with sessions() as db:
            pred=db.get(Prediction,first.json()['id'])
            assert pred.claim_id==cid and pred.features_snapshot==f
            assert db.scalar(select(Risk).where(Risk.prediction_id==pred.id))
    with sessions() as db:
        assert db.scalar(select(func.count()).select_from(Audit).where(Audit.resource_id==cid,Audit.action=='claim.create'))==1

@pytest.mark.parametrize('model',['overall_selected','research_ann'])
@pytest.mark.parametrize('score,expected',[(0,'Low'),(29.99,'Low'),(30,'Medium'),(59.99,'Medium'),(60,'High'),(79.99,'High'),(80,'Critical'),(100,'Critical')])
def test_package_risk_boundaries(context,monkeypatch,model,score,expected):
    # Controlled probability inputs test existing risk code; these are not real predictions.
    c,h,u,f,engine,sessions=context
    pipeline=c.app.state.models.get(model).inference
    p=score/100
    if model=='overall_selected':
        monkeypatch.setattr(pipeline.model,'predict_proba',lambda x:np.array([[1-p,p]]))
    else:
        monkeypatch.setattr(pipeline.calibrator,'predict_proba',lambda x:np.array([[1-p,p]]))
    r=c.app.state.models.predict(model,f)
    assert r['risk_score']==pytest.approx(score)
    assert r['risk_category']==expected

@pytest.mark.parametrize('model',['overall_selected','research_ann'])
@pytest.mark.parametrize('delta',[-1e-8,0,1e-8])
def test_saved_threshold_boundaries(context,monkeypatch,model,delta):
    c,h,u,f,engine,sessions=context
    pipeline=c.app.state.models.get(model).inference
    p=pipeline.threshold+delta
    if model=='overall_selected':monkeypatch.setattr(pipeline.model,'predict_proba',lambda x:np.array([[1-p,p]]))
    else:monkeypatch.setattr(pipeline.calibrator,'predict_proba',lambda x:np.array([[1-p,p]]))
    r=c.app.state.models.predict(model,f)
    assert r['selected_decision_threshold']==pipeline.threshold
    assert r['investigation_priority']==('Routine' if delta<0 else 'Review')

def test_real_shap_additivity_and_mapping(context):
    import shap
    c,h,u,f,engine,sessions=context
    pipeline=c.app.state.models.get('overall_selected').inference
    transformed=np.asarray(pipeline.preprocessor.transform(pipeline._prepare(f)),dtype=np.float32)
    values=shap.TreeExplainer(pipeline.model,model_output='raw')(transformed)
    margin=pipeline.model.predict(transformed,output_margin=True)[0]
    assert float(values.base_values[0]+sum(values.values[0]))==pytest.approx(float(margin),abs=1e-5)
    result=c.app.state.explanations.explain('overall_selected',f)
    order=np.argsort(np.abs(values.values[0]))[::-1][:10]
    assert [v['feature'] for v in result['features']]==[pipeline.feature_names[i] for i in order]
    assert [v['contribution'] for v in result['features']]==pytest.approx(values.values[0][order])
    assert all(v['direction']==('increases' if v['contribution']>0 else 'decreases') for v in result['features'])

def test_investigations_analytics_and_constraints(context):
    c,h,u,f,engine,sessions=context
    assert c.get('/api/v1/analytics/overview',headers=h).status_code==403
    with sessions.begin() as db:db.get(User,u['id']).role='investigator'
    cid=c.post('/api/v1/claims',headers=h,json={'features':f}).json()['id']
    inv=c.post('/api/v1/investigations',headers=h,json={'claim_id':cid,'notes':'Synthetic review'}).json()
    assert inv['claim_id']==cid and inv['investigator_id']==u['id']
    assert c.patch('/api/v1/investigations/'+inv['id'],headers=h,json={'status':'in_progress','notes':'Synthetic evidence reviewed'}).status_code==200
    history=c.get('/api/v1/investigations/'+inv['id']+'/history',headers=h).json()['items']
    assert len(history)==2 and all(v['actor_id']==u['id'] for v in history)
    filtered=c.get('/api/v1/investigations',headers=h,params={'claim_id':cid}).json()['items']
    assert filtered and all(v['claim_id']==cid for v in filtered)
    with sessions() as db:
        overview=c.get('/api/v1/analytics/overview',headers=h).json()
        assert overview['total_claims']==db.scalar(select(func.count()).select_from(Claim).where(Claim.deleted==False))
        assert overview['assessed_claims']==db.scalar(select(func.count(func.distinct(Prediction.claim_id))))
        assert sum(overview['model_usage'].values())==overview['prediction_count']
        assert overview['prediction_count']==db.scalar(select(func.count()).select_from(Prediction))
        assert overview['review_count']==db.scalar(select(func.count()).select_from(Prediction).where(Prediction.result['investigation_priority'].as_string()=='Review'))
        risk_key=Prediction.result['risk_category'].as_string()
        expected=dict(db.execute(select(risk_key,func.count()).group_by(risk_key)).all())
        assert c.get('/api/v1/analytics/risk-distribution',headers=h).json()==expected
        expected=dict(db.execute(select(Investigation.status,func.count()).group_by(Investigation.status)).all())
        assert c.get('/api/v1/analytics/investigation-summary',headers=h).json()==expected
        assert c.get('/api/v1/analytics/overview?start=2099-01-01T00:00:00Z',headers=h).json()['prediction_count']==0
    assert c.get('/api/v1/analytics/model-performance',headers=h).json()['status']=='unavailable'
    assert c.get('/api/v1/analytics/overview?start=2099-01-01&end=2000-01-01',headers=h).status_code==422
    with engine.connect() as db:
        inspector=inspect(db)
        assert inspector.get_foreign_keys('predictions') and inspector.get_indexes('claims')
    with pytest.raises(IntegrityError):
        with sessions.begin() as db:
            db.add(Claim(user_id=str(uuid.uuid4()),features=f,details={}))

def test_commit_failure_never_returns_success(context,monkeypatch):
    c,h,u,f,engine,sessions=context
    def fail(_):raise IntegrityError('synthetic commit failure',{},Exception('synthetic'))
    with sessions() as db:before=db.scalar(select(func.count()).select_from(Claim))
    with monkeypatch.context() as patch:
        patch.setattr(Session,'commit',fail)
        response=c.post('/api/v1/claims',headers=h,json={'features':f})
        assert response.status_code==409
    with sessions() as db:assert db.scalar(select(func.count()).select_from(Claim))==before

def test_database_failure_safe_response(context,monkeypatch):
    c,*_=context
    def fail(*a,**kw):raise OperationalError('synthetic',{},Exception('private database detail'))
    with monkeypatch.context() as patch:
        patch.setattr(Session,'execute',fail)
        result=c.get('/api/v1/health')
    assert result.status_code==503
    assert result.json()=={'error':{'message':'Database temporarily unavailable'}}

def test_prediction_and_shap_failures_are_safe(context,monkeypatch):
    c,h,u,f,engine,sessions=context
    cid=c.post('/api/v1/claims',headers=h,json={'features':f}).json()['id']
    model=c.app.state.models.get('overall_selected').inference.model
    with monkeypatch.context() as patch:
        patch.setattr(model,'predict_proba',lambda x:np.array([[0,1.5]]))
        response=c.post('/api/v1/predictions',headers=h,json={'claim_id':cid,'model_id':'overall_selected'})
        assert response.status_code==503 and response.json()['error']['message']=='Prediction failed'
    pred=c.post('/api/v1/predictions',headers=h,json={'claim_id':cid,'model_id':'overall_selected'}).json()
    import shap
    with monkeypatch.context() as patch:
        patch.setattr(shap,'TreeExplainer',lambda *a,**kw:(_ for _ in ()).throw(ValueError('private detail')))
        response=c.get('/api/v1/predictions/'+pred['id']+'/explanation',headers=h)
        assert response.status_code==503 and response.json()['error']['message']=='Explanation unavailable'
