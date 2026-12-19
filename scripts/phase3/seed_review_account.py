"""Create one synthetic preview investigator. Does not seed fabricated claims."""
import json, secrets
from pathlib import Path
from sqlalchemy import select
from app.config import Settings
from app.db import User, connect
from app.security import hasher
p=Path('/workspace/phase3-runtime/review-account.json')
engine,sessions=connect(Settings().database_url)
with sessions.begin() as db:
    email='reviewer@preview.example.test'
    row=db.scalar(select(User).where(User.email==email))
    if not row:
        password=secrets.token_urlsafe(24)
        row=User(email=email,password_hash=hasher.hash(password),role='investigator');db.add(row)
        p.write_text(json.dumps({'email':email,'password':password}));p.chmod(0o600)
    elif row.role!='investigator':raise SystemExit('Existing account has an unexpected role; leaving it unchanged')
engine.dispose()
print('Synthetic preview investigator is ready; credentials remain in the private runtime file.')
