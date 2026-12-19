import uuid
import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.ml import Models
from fastapi import HTTPException

def test_missing_models():
    models=Models('/workspace/does-not-exist')
    assert set(models.states.values())=={'unavailable'}
    with pytest.raises(HTTPException) as error: models.get('research_ann')
    assert error.value.status_code==503

def test_ownership_and_limits():
    with TestClient(create_app()) as client:
        headers=[]
        for i in range(2):
            body={'email':f'{uuid.uuid4()}@example.test','password':'synthetic-password-123'}
            assert client.post('/api/v1/auth/register',json=body).status_code==201
            token=client.post('/api/v1/auth/login',json=body).json()['access_token']
            headers.append({'Authorization':'Bearer '+token})
        wrapper=client.app.state.models.get('overall_selected')
        features={f:None for f in wrapper.fields}
        response=client.post('/api/v1/claims',json={'features':features},headers=headers[0]);assert response.status_code==201
        claim=response.json()['id']
        assert client.get('/api/v1/claims/'+claim,headers=headers[1]).status_code==404
        assert client.delete('/api/v1/claims/'+claim,headers=headers[1]).status_code==404
        assert client.patch('/api/v1/claims/'+claim,json={'features':features},headers=headers[1]).status_code==404
        assert client.post('/api/v1/predictions',json={'claim_id':claim,'model_id':'overall_selected'},headers=headers[1]).status_code==404
        assert client.get('/api/v1/claims?limit=10000',headers=headers[0]).status_code==422
        for _ in range(21): response=client.post('/api/v1/auth/login',json={'email':'nobody@example.test','password':'invalid-password'})
        assert response.status_code==429

@pytest.mark.parametrize('value',[float('nan'),float('inf'),-float('inf')])
def test_nonfinite_schema(value):
    from app.schemas import ModelFeatures
    from pydantic import ValidationError
    from app.schemas import RAW_FIELDS
    data={f:None for f in RAW_FIELDS};data['Age']=value
    with pytest.raises(ValidationError): ModelFeatures(**data)
