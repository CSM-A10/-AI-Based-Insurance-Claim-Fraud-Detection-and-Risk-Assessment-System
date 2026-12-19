"""Offline public-tree checks. No private dataset, credentials or ML runtime required."""
from pathlib import Path
import csv,hashlib,json,re,sys
from urllib.parse import unquote,urlsplit
ROOT=Path(__file__).resolve().parents[2]
SKIP={'node_modules','.next','.git','.venv','__pycache__','.pytest_cache','test-results','playwright-report','release-build'}
def files():
 import os
 for base,dirs,names in os.walk(ROOT):
  dirs[:]=[d for d in dirs if d not in SKIP]
  for name in names:yield Path(base)/name
errors=[];checks=0
def check(ok,message):
 global checks
 checks+=1
 if not ok:errors.append(message)
required=['README.md','LICENSE','CITATION.cff','SECURITY.md','backend/app/main.py','frontend/package-lock.json','src/phase2_input_validation.py','docs/project_handover/PHASE_4_FINAL_ACCEPTANCE_REPORT.md','docs/testing/README.md','docs/api/openapi.json','docs/api/model_input_schema.json','deployment/README.md']
for name in required:check((ROOT/name).is_file(),'Missing '+name)
for folder in ['Overall_Selected_Model','Research_Cost_Sensitive_ANN']:
 p=ROOT/'research/model_packages'/folder
 for name,digest in json.loads((p/'file_hashes.json').read_text()).items():
  check(Path(name).name==name and (p/name).is_file() and hashlib.sha256((p/name).read_bytes()).hexdigest()==digest,'Manifest mismatch '+folder+'/'+name)
books=list((ROOT/'research/notebooks').glob('*.ipynb'));check(len(books)==8,'Expected eight original notebooks')
for p in books:
 for c in json.loads(p.read_text())['cells']:
  if c['cell_type']=='code':check(not c.get('outputs') and c.get('execution_count') is None,'Uncleared notebook output '+p.name)
with (ROOT/'docs/project_handover/RESEARCH_SOURCE_INVENTORY.csv').open() as stream:
 inventory=list(csv.DictReader(stream))
for row in inventory:
 if row['status'] not in ('included','deduplicated'):continue
 p=ROOT/row['destination'];check(p.is_file(),'Inventory destination missing '+row['destination'])
 if p.suffix!='.ipynb' and p.is_file():check(hashlib.sha256(p.read_bytes()).hexdigest()==row['source_sha256'],'Research source changed '+row['destination'])
# Pattern detection is a baseline safeguard, not a full forensic security assessment.
patterns=[r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'\bgh[pousr]_[A-Za-z0-9]{30,}\b',r'\bgithub_pat_[A-Za-z0-9_]{50,}\b',r'\bAKIA[0-9A-Z]{16}\b',r'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\b']
for p in files():
 relative=str(p.relative_to(ROOT))
 if p.name.endswith('.tsbuildinfo'):continue
 check(p.stat().st_size<100*1024*1024,'GitHub size limit '+relative)
 check(not (p.name.startswith('.env') and p.name!='.env.example'),'Private environment file '+relative)
 check(p.name not in {'fraud_oracle.csv','all_test_probabilities.csv','review-account.json','USER_PREVIEW_ACCESS.md'} and p.suffix not in {'.npz','.pem','.key','.dump'},'Restricted/private file '+relative)
 if p.suffix in {'.py','.ts','.tsx','.md','.json','.yml','.yaml','.ipynb','.txt'} or p.name=='.env.example':
  text=p.read_text(errors='replace')
  for pattern in patterns:check(re.search(pattern,text) is None,'Potential credential pattern '+relative)
 if p.suffix=='.md':
  text=re.sub(r'```.*?```','',p.read_text(),flags=re.S)
  for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
   target=target.strip().strip('<>')
   if not target or target.startswith('#') or urlsplit(target).scheme:continue
   target=unquote(target.split('#')[0].split('?')[0])
   if ' "' in target:target=target.split(' "')[0]
   check((p.parent/target).exists(),'Broken local link '+relative+' -> '+target)
metrics=list(csv.DictReader((ROOT/'research/results/verified/final_test_metrics.csv').open()))
check(len(metrics)==7,'Seven-model metrics required')
for m in metrics:
 tn,fp,fn,tp=[int(m[k]) for k in ['true_negative','false_positive','false_negative','true_positive']]
 check(tn+fp+fn+tp==2313 and tp+fn==138,'Test confusion counts '+m['model'])
 for field,value in [('accuracy',(tp+tn)/2313),('precision',tp/(tp+fp)),('recall',tp/(tp+fn)),('f1',2*tp/(2*tp+fp+fn))]:
  check(abs(float(m[field])-value)<1e-10,'Metric consistency '+m['model']+'/'+field)
figures=json.loads((ROOT/'research/results/verified/figure_manifest.json').read_text())
check(len(figures)==19,'Expected 19 sourced figures')
for f in figures:check(all(f.get(k) for k in ['title','caption','source','interpretation']) and (ROOT/'research/results/verified'/f['file']).exists(),'Figure provenance '+f['file'])
print(json.dumps({'checks':checks,'failures':len(errors),'errors':errors},indent=2))
sys.exit(bool(errors))
