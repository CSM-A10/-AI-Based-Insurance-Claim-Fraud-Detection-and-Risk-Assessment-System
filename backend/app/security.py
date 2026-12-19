import hashlib,secrets
from datetime import timedelta
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import HTTPException
from sqlalchemy import select
from .db import User,Token,now
hasher=PasswordHasher()
def digest(value): return hashlib.sha256(value.encode()).hexdigest()
def issue(db,user,secret,session=None):
    refresh=secrets.token_urlsafe(48)
    if session is None:
        session=Token(user_id=user.id,refresh_hash=digest(refresh));db.add(session);db.flush()
    else: session.refresh_hash=digest(refresh)
    claims={'sub':user.id,'sid':session.id,'iss':'claims-api','aud':'claims-client','iat':now(),'exp':now()+timedelta(minutes=15),'type':'access'}
    return {'access_token':jwt.encode(claims,secret,algorithm='HS256'),'refresh_token':session.id+'.'+refresh,'token_type':'bearer'}
def authenticate(db,token,secret):
    try:
        claims=jwt.decode(token,secret,algorithms=['HS256'],issuer='claims-api',audience='claims-client',options={'require':['exp','iat','sub','sid']})
        session=db.get(Token,claims['sid'])
        if not session or session.revoked or session.user_id!=claims['sub']: raise ValueError()
        user=db.get(User,claims['sub'])
        if not user: raise ValueError()
        return user,session
    except Exception as e: raise HTTPException(401,'Invalid or expired credentials') from e

def refresh(db,value,secret):
    try:
        sid,raw=value.split('.',1)
        session=db.scalar(select(Token).where(Token.id==sid).with_for_update())
        if not session or session.revoked or not secrets.compare_digest(session.refresh_hash,digest(raw)) or now()-session.created_at>timedelta(days=7): raise ValueError()
        return issue(db,db.get(User,session.user_id),secret,session)
    except (ValueError,AttributeError) as e: raise HTTPException(401,'Invalid refresh token') from e
