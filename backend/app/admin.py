"""Explicit operator command for role assignment. Never exposed through registration."""
import argparse
from sqlalchemy import select
from .config import Settings
from .db import connect,User,Audit
parser=argparse.ArgumentParser()
parser.add_argument('email');parser.add_argument('role',choices=['customer','investigator','admin'])
if __name__=='__main__':
    args=parser.parse_args();engine,sessions=connect(Settings().database_url)
    with sessions.begin() as db:
        user=db.scalar(select(User).where(User.email==args.email.lower()))
        if not user: raise SystemExit('User not found')
        user.role=args.role
        db.add(Audit(actor_id=user.id,action='operator.role_assignment',resource_id=user.id,snapshot={'role':args.role}))
