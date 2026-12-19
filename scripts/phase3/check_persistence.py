"""Deliberately restart only the preview PostgreSQL container; run without users."""
import json, subprocess, time, urllib.request, urllib.error
from pathlib import Path
from sqlalchemy import create_engine,text
from app.config import Settings
engine=create_engine(Settings().database_url,pool_pre_ping=True)
with engine.connect() as c:
    before=c.execute(text('SELECT id,user_id FROM claims ORDER BY id')).all()
    version=c.scalar(text('SELECT version_num FROM alembic_version'))
assert before, 'Create synthetic preview claims first'
command=['docker','--host=unix:///var/run/docker.sock']
subprocess.run(command+['stop','claims-phase1-db'],check=True,stdout=subprocess.DEVNULL)
try:
    try:
        urllib.request.urlopen('http://127.0.0.1:3000/api/v1/health',timeout=8)
        raise AssertionError('Health incorrectly reported success during database outage')
    except urllib.error.HTTPError as error:
        assert error.code==503
        assert json.load(error)=={'error':{'message':'Database temporarily unavailable'}}
finally:
    subprocess.run(command+['start','claims-phase1-db'],check=True,stdout=subprocess.DEVNULL)
for attempt in range(30):
    try:
        with engine.connect() as c:after=c.execute(text('SELECT id,user_id FROM claims ORDER BY id')).all()
        break
    except Exception:
        if attempt==29:raise
        time.sleep(1)
assert after==before
with urllib.request.urlopen('http://127.0.0.1:3000/api/v1/health',timeout=10) as response:
    health=json.load(response)
assert health['database']=='ready' and set(health['models'].values())=={'ready'}
report={'database_outage_http_status':503,'database_restart':'passed','claims_preserved':len(before),'ownership_preserved':True,'migration':version,'health':health}
Path('/workspace/phase3-runtime/persistence-results.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
