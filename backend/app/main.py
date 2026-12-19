import logging,threading,time
from collections import Counter,defaultdict,deque
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI,Depends,HTTPException,Request,Query,Header
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy import select,text,func
from sqlalchemy.exc import IntegrityError, OperationalError
from .config import Settings
from .logging_config import configure
from .db import *
from .schemas import *
from . import security,services,idempotency
from .ml import Models
from .explain import Explanations

def serialize(row):
    return {c.name:getattr(row,c.name) for c in row.__table__.columns if c.name not in ('password_hash','refresh_hash')}

def create_app(settings=None):
    configure()
    settings=settings or Settings()
    engine,sessions=connect(settings.database_url)
    @asynccontextmanager
    async def lifespan(app):
        app.state.models=Models(settings.model_root)
        app.state.explanations=Explanations(app.state.models)
        with sessions.begin() as db:
            db.execute(text('SELECT 1'))
            for key,wrapper in app.state.models.loaded.items():
                model=db.scalar(select(Model).where(Model.name==key))
                if not model: db.add(Model(name=key,metadata_json=wrapper.metadata))
                else: model.metadata_json=wrapper.metadata
        yield
        engine.dispose()
    app=FastAPI(title='Insurance Claim Decision Support',version='1.0.0',lifespan=lifespan)
    app.add_middleware(CORSMiddleware,allow_origins=settings.cors_origins,allow_methods=['GET','POST','PATCH','DELETE'],allow_headers=['Authorization','Content-Type','Idempotency-Key'])
    @app.exception_handler(HTTPException)
    async def http_error(request,exc): return JSONResponse({'error':{'message':exc.detail}},status_code=exc.status_code)
    @app.exception_handler(RequestValidationError)
    async def validation_error(request,exc): return JSONResponse({'error':{'message':'Request validation failed','fields':[{'path':list(e['loc']),'message':e['msg']} for e in exc.errors()]}},status_code=422)
    @app.exception_handler(OperationalError)
    async def database_unavailable(request,exc): return JSONResponse({'error':{'message':'Database temporarily unavailable'}},status_code=503)
    @app.exception_handler(IntegrityError)
    async def conflict(request,exc): return JSONResponse({'error':{'message':'Conflicting record'}},status_code=409)
    @app.exception_handler(Exception)
    async def internal(request,exc):
        logging.getLogger('app').error('request_failed',extra={'path':request.url.path,'error_type':type(exc).__name__})
        return JSONResponse({'error':{'message':'Internal service error'}},status_code=500)
    attempts=defaultdict(deque);rate_lock=threading.Lock()
    @app.middleware('http')
    async def limit(request,call_next):
        if request.url.path.startswith('/api/v1/auth/') and request.method=='POST':
            with rate_lock:
                key=request.client.host; queue=attempts[key];stamp=time.monotonic()
                while queue and queue[0]<stamp-60: queue.popleft()
                if len(queue)>=20: return JSONResponse({'error':{'message':'Rate limit exceeded'}},status_code=429)
                queue.append(stamp)
        return await call_next(request)
    # Commit before sending a successful response; request-scoped cleanup is too late.
    def db():
        with sessions() as session:
            try: yield session;session.commit()
            except Exception: session.rollback();raise
    bearer=HTTPBearer(auto_error=False)
    def identity(token=Depends(bearer),session=Depends(db, scope='function')):
        if token is None: raise HTTPException(401,'Authentication required')
        return security.authenticate(session,token.credentials,settings.jwt_secret)
    def user(pair=Depends(identity)): return pair[0]
    def models(): return app.state.models
    def paged(query,session,offset,limit): return {'items':[serialize(r) for r in session.scalars(query.offset(offset).limit(limit))],'offset':offset,'limit':limit}
    prefix='/api/v1'
    @app.post(prefix+'/auth/register',status_code=201,response_model=UserOutput)
    def register(body:Credentials,session=Depends(db, scope='function')):
        row=User(email=body.email.lower(),password_hash=security.hasher.hash(body.password));session.add(row);session.flush();services.audit(session,row,'user.register',row);return serialize(row)
    @app.post(prefix+'/auth/login',response_model=TokenOutput)
    def login(body:Credentials,session=Depends(db, scope='function')):
        row=session.scalar(select(User).where(User.email==body.email.lower()))
        try:
            security.hasher.verify(row.password_hash if row else security.hasher.hash('dummy-password'),body.password)
            if not row: raise ValueError()
        except (security.VerificationError,ValueError): raise HTTPException(401,'Invalid credentials')
        services.audit(session,row,'user.login',row);return security.issue(session,row,settings.jwt_secret)
    @app.post(prefix+'/auth/refresh',response_model=TokenOutput)
    def refresh(body:Refresh,session=Depends(db, scope='function')): return security.refresh(session,body.refresh_token,settings.jwt_secret)
    @app.get(prefix+'/auth/me',response_model=UserOutput)
    def me(actor=Depends(user)): return serialize(actor)
    @app.post(prefix+'/auth/logout')
    def logout(pair=Depends(identity),session=Depends(db, scope='function')):
        pair[1].revoked=True;services.audit(session,pair[0],'user.logout',pair[0]);return {'logged_out':True}
    @app.post(prefix+'/claims',status_code=201,response_model=ClaimOutput)
    def create_claim(body:ClaimInput,key:str|None=Header(None,alias='Idempotency-Key'),actor=Depends(user),session=Depends(db, scope='function'),registry=Depends(models)):
        return serialize(idempotency.execute(session,actor,'claim.create',key,body.model_dump(),Claim,lambda: services.create_claim(session,actor,body,registry)))
    @app.get(prefix+'/claims',response_model=Page[ClaimOutput])
    def claims(offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100),q:str='',sort:Literal['newest','oldest']='newest',actor=Depends(user),session=Depends(db, scope='function')):
        query=select(Claim).where(Claim.deleted==False)
        if actor.role=='customer': query=query.where(Claim.user_id==actor.id)
        if q: query=query.where(Claim.id.contains(q,autoescape=True))
        return paged(query.order_by(Claim.created_at.desc() if sort=='newest' else Claim.created_at),session,offset,limit)
    @app.get(prefix+'/claims/{claim_id}',response_model=ClaimOutput)
    def get_claim(claim_id:str,actor=Depends(user),session=Depends(db, scope='function')): return serialize(services.claim(session,actor,claim_id))
    @app.patch(prefix+'/claims/{claim_id}',response_model=ClaimOutput)
    def patch_claim(claim_id:str,body:ClaimInput,actor=Depends(user),session=Depends(db, scope='function'),registry=Depends(models)): return serialize(services.change_claim(session,actor,claim_id,body,registry))
    @app.delete(prefix+'/claims/{claim_id}',response_model=ClaimOutput)
    def delete_claim(claim_id:str,actor=Depends(user),session=Depends(db, scope='function'),registry=Depends(models)): return serialize(services.change_claim(session,actor,claim_id,None,registry,True))
    @app.post(prefix+'/predictions',status_code=201,response_model=PredictionOutput)
    def predict(body:PredictInput,key:str|None=Header(None,alias='Idempotency-Key'),actor=Depends(user),session=Depends(db, scope='function'),registry=Depends(models)):
        services.claim(session,actor,body.claim_id)
        return serialize(idempotency.execute(session,actor,'prediction.create',key,body.model_dump(),Prediction,lambda: services.predict(session,actor,body,registry)))
    @app.get(prefix+'/predictions',response_model=Page[PredictionOutput])
    def predictions(offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100),actor=Depends(user),session=Depends(db, scope='function')):
        query=select(Prediction).join(Claim)
        if actor.role=='customer': query=query.where(Claim.user_id==actor.id)
        return paged(query.order_by(Prediction.created_at.desc()),session,offset,limit)
    @app.get(prefix+'/predictions/{prediction_id}',response_model=PredictionOutput)
    def get_prediction(prediction_id:str,actor=Depends(user),session=Depends(db, scope='function')): return serialize(services.prediction(session,actor,prediction_id))
    @app.get(prefix+'/claims/{claim_id}/predictions',response_model=Page[PredictionOutput])
    def claim_predictions(claim_id:str,offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100),sort:Literal['newest','oldest']='newest',actor=Depends(user),session=Depends(db, scope='function')):
        services.claim(session,actor,claim_id,True);return paged(select(Prediction).where(Prediction.claim_id==claim_id).order_by(Prediction.created_at.desc() if sort=='newest' else Prediction.created_at,Prediction.id),session,offset,limit)
    @app.get(prefix+'/predictions/{prediction_id}/explanation')
    def explanation(prediction_id:str,actor=Depends(user),session=Depends(db, scope='function')): return services.explanation(session,actor,prediction_id,app.state.explanations)
    @app.post(prefix+'/investigations',status_code=201,response_model=InvestigationOutput)
    def investigate(body:InvestigationInput,actor=Depends(user),session=Depends(db, scope='function')): return serialize(services.investigate(session,actor,body))
    @app.get(prefix+'/investigations',response_model=Page[InvestigationOutput])
    def investigations(offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100),claim_id:str|None=None,actor=Depends(user),session=Depends(db, scope='function')):
        services.staff(actor)
        query=select(Investigation)
        if claim_id: query=query.where(Investigation.claim_id==claim_id)
        return paged(query.order_by(Investigation.created_at.desc(),Investigation.id),session,offset,limit)
    @app.get(prefix+'/investigations/{investigation_id}',response_model=InvestigationOutput)
    def investigation(investigation_id:str,actor=Depends(user),session=Depends(db, scope='function')): return serialize(services.investigation(session,actor,investigation_id))
    @app.patch(prefix+'/investigations/{investigation_id}',response_model=InvestigationOutput)
    def update_investigation(investigation_id:str,body:InvestigationUpdate,actor=Depends(user),session=Depends(db, scope='function')): return serialize(services.investigate(session,actor,body,investigation_id))
    @app.get(prefix+'/investigations/{investigation_id}/history',response_model=Page[HistoryOutput])
    def history(investigation_id:str,offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100),actor=Depends(user),session=Depends(db, scope='function')):
        services.investigation(session,actor,investigation_id);return paged(select(History).where(History.investigation_id==investigation_id),session,offset,limit)
    @app.get(prefix+'/analytics/{metric}')
    def analytics(metric:Literal['overview','fraud-trends','risk-distribution','model-performance','investigation-summary'],start:datetime|None=None,end:datetime|None=None,actor=Depends(user),session=Depends(db, scope='function')):
        services.staff(actor)
        if start and end and start>end: raise HTTPException(422,'Start must precede end')
        conditions=[]
        if start: conditions.append(Prediction.created_at>=start)
        if end: conditions.append(Prediction.created_at<=end)
        review=Prediction.result['investigation_priority'].as_string()=='Review'
        if metric=='model-performance': return {'status':'unavailable','reason':'No adjudicated labels available for performance measurement'}
        if metric=='overview':
            claim_conditions=[Claim.deleted==False]
            if start: claim_conditions.append(Claim.created_at>=start)
            if end: claim_conditions.append(Claim.created_at<=end)
            return {'prediction_count':session.scalar(select(func.count()).select_from(Prediction).where(*conditions)),
                    'review_count':session.scalar(select(func.count()).select_from(Prediction).where(*conditions,review)),
                    'total_claims':session.scalar(select(func.count()).select_from(Claim).where(*claim_conditions)),
                    'assessed_claims':session.scalar(select(func.count(func.distinct(Prediction.claim_id))).where(*conditions)),
                    'model_usage':dict(session.execute(select(Model.name,func.count(Prediction.id)).join(Prediction,Prediction.model_id==Model.id).where(*conditions).group_by(Model.name)).all()),
                    'adjudication_status':'No adjudicated labels: genuine or confirmed-fraud counts are unavailable'}
        if metric=='risk-distribution':
            key=Prediction.result['risk_category'].as_string()
            return dict(session.execute(select(key,func.count()).where(*conditions).group_by(key)).all())
        if metric=='fraud-trends':
            key=func.date(Prediction.created_at)
            rows=session.execute(select(key,func.count()).where(*conditions,review).group_by(key)).all()
            return {'daily_review_signals':{str(k):v for k,v in rows},'notice':'Review signals are not confirmed fraud'}
        conditions=[]
        if start: conditions.append(Investigation.created_at>=start)
        if end: conditions.append(Investigation.created_at<=end)
        return dict(session.execute(select(Investigation.status,func.count()).where(*conditions).group_by(Investigation.status)).all())
    @app.get(prefix+'/models')
    @app.get(prefix+'/health/models')
    def model_list(registry=Depends(models)): return registry.states
    @app.get(prefix+'/models/{model_id}')
    def model_metadata(model_id:str,actor=Depends(user),registry=Depends(models)): return registry.metadata(model_id)
    @app.get(prefix+'/health')
    def health(session=Depends(db, scope='function')):
        session.execute(text('SELECT 1'));return {'database':'ready','models':app.state.models.states}
    return app
