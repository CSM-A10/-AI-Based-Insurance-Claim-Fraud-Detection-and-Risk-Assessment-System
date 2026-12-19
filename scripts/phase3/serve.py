"""Run the temporary stack in this environment; no deployment or Git operations.

Invoke with run.py using the verified Python environment. Existing listeners are
never stopped. PostgreSQL remains private and retains its existing Docker volume.
"""
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[2]
state = Path('/workspace/phase3-runtime')
for port in (3000, 3100):
    with socket.socket() as probe:
        if probe.connect_ex(('127.0.0.1', port)) == 0:
            raise SystemExit(f'Port {port} is already in use. Reuse or intentionally stop your own stack first.')
subprocess.run(['docker','--host=unix:///var/run/docker.sock','start','claims-phase1-db'],check=True,stdout=subprocess.DEVNULL)
subprocess.run([sys.executable,'-m','alembic','upgrade','head'],cwd=root/'backend',check=True)
children=[]
logs=[]
def stop(*_):
    for child in children:
        if child.poll() is None: child.terminate()
    for child in children:
        try:child.wait(timeout=15)
        except subprocess.TimeoutExpired:child.kill()
    for log in logs:log.close()
    raise SystemExit(0)
signal.signal(signal.SIGTERM,stop)
signal.signal(signal.SIGINT,stop)
commands=[('backend',root/'backend',[sys.executable,'-m','uvicorn','app.main:create_app','--factory','--host','127.0.0.1','--port','3000','--no-access-log']),('frontend',root/'frontend',['node','node_modules/next/dist/bin/next','start','--hostname','0.0.0.0','--port','3100'])]
for name,cwd,command in commands:
    log=open(state/f'{name}.log','a');logs.append(log)
    child=subprocess.Popen(command,cwd=cwd,stdout=log,stderr=log);children.append(child)
    (state/f'{name}.pid').write_text(str(child.pid))
(state/'stack.pid').write_text(str(os.getpid()))
print('Temporary stack starting: frontend 3100, private backend 3000. Logs remain in the private runtime directory.',flush=True)
while all(child.poll() is None for child in children):time.sleep(1)
print('A service stopped; inspect private runtime logs and restart the stack.',flush=True)
stop()
