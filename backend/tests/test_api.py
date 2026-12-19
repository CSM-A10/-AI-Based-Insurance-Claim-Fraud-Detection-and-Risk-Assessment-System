import os,uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select,text
from app.main import create_app
from app.config import Settings
from app.db import connect,User,Prediction
@pytest.fixture(scope='module')
def client():
    with TestClient(create_app()) as c: yield c
@pytest.fixture(scope='module')
def account(client):
    body={'email':f'{uuid.uuid4()}@example.test','password':'synthetic-password-123'}
    assert client.post('/api/v1/auth/register',json=body).status_code==201
    response=client.post('/api/v1/auth/login',json=body)
    assert response.status_code==200
    return response.json()
@pytest.fixture(scope='module')
def headers(account): return {'Authorization':'Bearer '+account['access_token']}
@pytest.fixture(scope='module')
def features(client):
    wrapper=client.app.state.models.get('overall_selected')
    return {f:(35 if f=='Age' else 400 if f=='Deductible' else sorted(wrapper.categories[f])[0]) for f in wrapper.fields}
@pytest.fixture(scope='module')
def claim(client,headers,features):
    r=client.post('/api/v1/claims',json={'features':features},headers=headers)
    assert r.status_code==201,r.text
    return r.json()['id']
def test_health(client):
    r=client.get('/api/v1/health');assert r.status_code==200;assert set(r.json()['models'].values())=={'ready'}
def test_protected(client): assert client.get('/api/v1/claims').status_code==401
def test_claim(client,headers,claim):
    assert client.get('/api/v1/claims/'+claim,headers=headers).status_code==200
    assert client.get('/api/v1/claims?limit=1',headers=headers).json()['limit']==1
@pytest.mark.parametrize('field,value',[('Age','bad'),('Deductible','bad'),('Month','bad'),('Make','bad')])
def test_invalid(client,headers,features,field,value):
    assert client.post('/api/v1/claims',headers=headers,json={'features':dict(features,**{field:value})}).status_code==422
@pytest.mark.parametrize('change',['missing','extra'])
def test_fields(client,headers,features,change):
    record=dict(features)
    if change=='missing': record.pop('Age')
    else: record['PolicyNumber']='invalid'
    assert client.post('/api/v1/claims',headers=headers,json={'features':record}).status_code==422
@pytest.mark.parametrize('model,threshold',[('overall_selected',0.11645477),('research_ann',0.12340949170261721)])
def test_inference(client,headers,claim,model,threshold):
    response=client.post('/api/v1/predictions',headers=headers,json={'claim_id':claim,'model_id':model})
    assert response.status_code==201,response.text
    result=response.json()['result'];p=result['probability_for_decision']
    assert 0<=p<=1;assert result['risk_score']==pytest.approx(p*100)
    assert result['selected_decision_threshold']==threshold
    assert result['investigation_priority']==('Review' if p>=threshold else 'Routine')
    assert client.get('/api/v1/predictions/'+response.json()['id'],headers=headers).status_code==200
    explanation=client.get('/api/v1/predictions/'+response.json()['id']+'/explanation',headers=headers)
    if model=='research_ann': assert explanation.status_code==501
    else:
        assert explanation.status_code==200,explanation.text
        assert len(explanation.json()['features'])==10

def test_staff(client,headers,claim):
    assert client.get('/api/v1/analytics/overview',headers=headers).status_code==403
    engine,sessions=connect(Settings().database_url)
    user=client.get('/api/v1/auth/me',headers=headers).json()
    with sessions.begin() as db: db.get(User,user['id']).role='investigator'
    r=client.post('/api/v1/investigations',headers=headers,json={'claim_id':claim,'notes':'Synthetic review'})
    assert r.status_code==201,r.text
    identifier=r.json()['id']
    assert client.patch('/api/v1/investigations/'+identifier,headers=headers,json={'status':'closed','notes':'Reviewed'}).status_code==200
    assert len(client.get('/api/v1/investigations/'+identifier+'/history',headers=headers).json()['items'])==2
    for path in ['overview','fraud-trends','risk-distribution','model-performance','investigation-summary']:
        assert client.get('/api/v1/analytics/'+path,headers=headers).status_code==200

def test_refresh_logout(client,account,headers):
    r=client.post('/api/v1/auth/refresh',json={'refresh_token':account['refresh_token']})
    assert r.status_code==200,r.text
    assert client.post('/api/v1/auth/refresh',json={'refresh_token':account['refresh_token']}).status_code==401
    assert client.post('/api/v1/auth/logout',headers=headers).status_code==200
    assert client.get('/api/v1/auth/me',headers=headers).status_code==401
