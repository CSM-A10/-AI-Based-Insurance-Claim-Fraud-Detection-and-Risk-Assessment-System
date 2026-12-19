"""Build a sanitized research-source ZIP outside ordinary Git history."""
import argparse,hashlib,json,subprocess,sys,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('output',type=Path);args=p.parse_args()
if args.output.exists():p.error('Refusing to overwrite existing archive')
subprocess.run([sys.executable,str(root/'scripts/validation/repository_quality.py')],check=True,stdout=subprocess.DEVNULL)
selected=[]
for folder in ['research','training','src']:
 selected.extend(f for f in (root/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts)
selected.extend(root/f for f in ['README.md','LICENSE','CITATION.cff','docs/project_handover/RESEARCH_SOURCE_INVENTORY.csv','docs/api/model_input_schema.json'])
args.output.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(args.output,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for file in sorted(selected):z.write(file,str(file.relative_to(root)))
 z.writestr('ARCHIVE_NOTICE.txt','Sanitized source archive. No raw dataset, row-level derivatives, notebook outputs, credentials or intermediate checkpoints. Obtain dataset lawfully. Original notebook code and selected packages are preserved. See training/README.md.\n')
print(json.dumps({'archive':str(args.output),'files':len(selected)+1,'bytes':args.output.stat().st_size,'sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()},indent=2))
