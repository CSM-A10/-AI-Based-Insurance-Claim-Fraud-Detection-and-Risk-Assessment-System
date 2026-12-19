"""Optional per-user keys make explicit retries safe without retrying inference."""
import hashlib
import json
from fastapi import HTTPException
from sqlalchemy import select, text
from .db import Idempotency


def execute(db, actor, operation, key, payload, row_type, action):
    if key is None:
        return action()
    if not 8 <= len(key) <= 128 or not key.isascii() or any(c.isspace() for c in key):
        raise HTTPException(422, 'Idempotency-Key must contain 8 to 128 non-whitespace ASCII characters')
    scope = f'{actor.id}:{operation}:{key}'
    # PostgreSQL transaction lock coordinates separate API workers too.
    lock = int.from_bytes(hashlib.sha256(scope.encode()).digest()[:8], 'big', signed=True)
    db.execute(text('SELECT pg_advisory_xact_lock(:key)'), {'key': lock})
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
    saved = db.scalar(select(Idempotency).where(Idempotency.user_id == actor.id, Idempotency.operation == operation, Idempotency.key == key))
    if saved:
        if saved.request_hash != digest:
            raise HTTPException(409, 'Idempotency key already used with different input')
        return db.get(row_type, saved.resource_id)
    row = action()
    db.add(Idempotency(user_id=actor.id, operation=operation, key=key, request_hash=digest, resource_id=row.id))
    return row
