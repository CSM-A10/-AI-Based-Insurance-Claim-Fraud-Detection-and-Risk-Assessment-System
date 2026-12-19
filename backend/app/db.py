from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import String, JSON, DateTime, ForeignKey, Boolean, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

def now(): return datetime.now(timezone.utc)
class Base(DeclarativeBase): pass
class Row:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda:str(uuid4()))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)
class Role(Base):
    __tablename__='roles'
    name: Mapped[str] = mapped_column(String(20),primary_key=True)
class User(Row, Base):
    __tablename__='users'
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(ForeignKey('roles.name'), default='customer')
class Token(Row, Base):
    __tablename__='sessions'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    refresh_hash: Mapped[str] = mapped_column(String(64))
    revoked: Mapped[bool] = mapped_column(Boolean, default=False)
class Claim(Row, Base):
    __tablename__='claims'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    features: Mapped[dict] = mapped_column(JSON)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    deleted: Mapped[bool] = mapped_column(Boolean, default=False)
class Model(Row, Base):
    __tablename__='model_metadata'
    name: Mapped[str] = mapped_column(String(50), unique=True)
    metadata_json: Mapped[dict] = mapped_column(JSON)
class Prediction(Row, Base):
    __tablename__='predictions'
    claim_id: Mapped[str] = mapped_column(ForeignKey('claims.id'), index=True)
    model_id: Mapped[str] = mapped_column(ForeignKey('model_metadata.id'))
    features_snapshot: Mapped[dict] = mapped_column(JSON)
    result: Mapped[dict] = mapped_column(JSON)
class Risk(Row, Base):
    __tablename__='risk_assessments'
    prediction_id: Mapped[str] = mapped_column(ForeignKey('predictions.id'), unique=True)
    result: Mapped[dict] = mapped_column(JSON)
class Explanation(Row, Base):
    __tablename__='explanations'
    prediction_id: Mapped[str] = mapped_column(ForeignKey('predictions.id'), unique=True)
    result: Mapped[dict] = mapped_column(JSON)
class Investigation(Row, Base):
    __tablename__='investigations'
    claim_id: Mapped[str] = mapped_column(ForeignKey('claims.id'), index=True)
    investigator_id: Mapped[str] = mapped_column(ForeignKey('users.id'))
    status: Mapped[str] = mapped_column(String(30), default='open')
    notes: Mapped[str] = mapped_column(Text, default='')
class History(Row, Base):
    __tablename__='investigation_history'
    investigation_id: Mapped[str] = mapped_column(ForeignKey('investigations.id'), index=True)
    actor_id: Mapped[str] = mapped_column(ForeignKey('users.id'))
    status: Mapped[str] = mapped_column(String(30))
    notes: Mapped[str] = mapped_column(Text)
class Audit(Row, Base):
    __tablename__='audit_logs'
    actor_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    action: Mapped[str] = mapped_column(String(80))
    resource_id: Mapped[str] = mapped_column(String(36), index=True)
    snapshot: Mapped[dict] = mapped_column(JSON, default=dict)

def connect(url):
    engine=create_engine(url, pool_pre_ping=True)
    return engine, sessionmaker(engine, expire_on_commit=False)

class Idempotency(Base):
    __tablename__='idempotency_keys'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), primary_key=True)
    operation: Mapped[str] = mapped_column(String(30), primary_key=True)
    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    request_hash: Mapped[str] = mapped_column(String(64))
    resource_id: Mapped[str] = mapped_column(String(36))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
