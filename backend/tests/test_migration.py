import subprocess,sys
from sqlalchemy import text,inspect
from app.config import Settings
from app.db import connect

def test_migration_current():
    subprocess.run([sys.executable,'-m','alembic','upgrade','head'],check=True)
    engine,_=connect(Settings().database_url)
    with engine.connect() as connection:
        assert connection.scalar(text('select version_num from alembic_version'))=='002'
        assert connection.scalar(text('select count(*) from roles'))==3
        assert set(['claims','predictions','investigations','audit_logs','risk_assessments','explanations']).issubset(inspect(connection).get_table_names())
