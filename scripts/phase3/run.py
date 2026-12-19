"""Run a command with private preview configuration, without printing secrets."""
import argparse
import json
import os
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--test-db', action='store_true')
parser.add_argument('--cwd', choices=['backend', 'frontend', '.'], default='backend')
parser.add_argument('command', nargs=argparse.REMAINDER)
args = parser.parse_args()
if not args.command:
    parser.error('A command is required')
config = Path(os.environ.get('PHASE3_CONFIG', '/workspace/phase3-runtime/config.json'))
env = os.environ.copy()
env.update(json.loads(config.read_text()))
if args.test_db:
    from urllib.parse import urlsplit, urlunsplit
    url = urlsplit(env['DATABASE_URL'])
    if url.path != '/claims_phase3':
        raise SystemExit('Test runner requires the dedicated claims_phase3 preview configuration')
    env['DATABASE_URL'] = urlunsplit(url._replace(path='/claims_phase3_tests'))
env['PHASE2_PACKAGE_ROOT'] = env['MODEL_ROOT']
env['NEXT_TELEMETRY_DISABLED'] = '1'
env['MPLCONFIGDIR'] = '/workspace/.mpl'
root = Path(__file__).resolve().parents[2]
os.chdir(root / args.cwd)
os.execvpe(args.command[0], args.command, env)
