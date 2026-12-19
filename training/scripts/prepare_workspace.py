"""Reconstruct original folder paths without adding private datasets or overwriting files."""
import argparse,csv,shutil
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('destination',type=Path);args=parser.parse_args()
root=Path(__file__).resolve().parents[2];args.destination.mkdir(parents=True,exist_ok=True)
for name in ['01_Dataset','02_Notebooks','03_Preprocessing','04_Models','05_Calibration_Risk','06_SHAP_Explainability','07_Results_Reports','08_Final_Model_Package','09_Research_Documentation','10_Final_Packaging_Scripts']:(args.destination/name).mkdir(exist_ok=True)
with (root/'docs/project_handover/RESEARCH_SOURCE_INVENTORY.csv').open() as file:
 for row in csv.DictReader(file):
  if row['status'] not in ('included','deduplicated'):continue
  source=root/row['destination'];dest=args.destination/row['archive_path']
  if dest.exists():continue
  dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
print('Public workspace reconstructed. Supply the lawfully obtained dataset privately before executing notebooks.')
