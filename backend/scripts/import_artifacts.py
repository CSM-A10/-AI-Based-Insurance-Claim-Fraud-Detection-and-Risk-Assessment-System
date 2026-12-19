"""Extract only the two verified deployment packages into a new external directory."""
import argparse,hashlib,json,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('zip');p.add_argument('destination');a=p.parse_args()
destination=Path(a.destination)
if destination.exists(): raise SystemExit('Use a new destination to avoid replacing artifacts')
with zipfile.ZipFile(a.zip) as archive:
    for package in ('Overall_Selected_Model','Research_Cost_Sensitive_ANN'):
        prefix='Insurance_Fraud_Detection/08_Final_Model_Package/'+package+'/'
        manifest=json.loads(archive.read(prefix+'file_hashes.json'))
        target=destination/package;target.mkdir(parents=True)
        for name,digest in manifest.items():
            if Path(name).name!=name: raise ValueError('Invalid manifest path')
            data=archive.read(prefix+name)
            if hashlib.sha256(data).hexdigest()!=digest: raise ValueError('Hash mismatch')
            (target/name).write_bytes(data)
        (target/'file_hashes.json').write_bytes(archive.read(prefix+'file_hashes.json'))
print('Verified packages extracted')
