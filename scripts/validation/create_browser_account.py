"""Create a synthetic investigator in a disposable test DB; never use on production."""
import argparse,json,secrets,sys,uuid
from pathlib import Path
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'backend'))
from app.config import Settings
from app.db import User,connect
from app.security import hasher
p=argparse.ArgumentParser();p.add_argument('private_output',type=Path);p.add_argument('--disposable-test-database',action='store_true',required=True);a=p.parse_args()
if a.private_output.exists():p.error('Refusing to overwrite an account file')
credentials={'email':f'browser-staff-{uuid.uuid4()}@example.test','password':secrets.token_urlsafe(32)}
engine,sessions=connect(Settings().database_url)
with sessions.begin() as db:db.add(User(email=credentials['email'],password_hash=hasher.hash(credentials['password']),role='investigator'))
a.private_output.parent.mkdir(parents=True,exist_ok=True)
with a.private_output.open('x') as f:json.dump(credentials,f)
a.private_output.chmod(0o600);engine.dispose()
print('Created synthetic test account; credentials are stored only in the requested private file.')
