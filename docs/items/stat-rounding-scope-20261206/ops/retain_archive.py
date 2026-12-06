"""Exact inactive release retention using the existing verified copy/switch guards."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from production_transport import ROOT,remote

NAMES=('guise-all-classes-20261120-v2','classic-raid-focus-20261114-v1')
HELPER='7bd81d6c797585cb606a4582cce99b76874b647de9c117c53b6d5cf92d62e93d'

def run(action,pin=None):
    source=(ROOT/'docs/items/stat-rounding-20261205/retention_candidates_remote.py').read_bytes()
    assert hashlib.sha256(source).hexdigest()==HELPER
    assert action=='inspect' or pin
    code=f'''import base64
ns={{'__name__':'scope_archive_retention'}}
exec(compile(base64.b64decode({base64.b64encode(source).decode()!r}),'retention_candidates_remote.py','exec'),ns)
ns['NAMES']={NAMES!r}
ns['ARCHIVE']=ns['BASE']/'retained-scope-20261206'
ns['REFERENCES']=(ns['BASE']/'release-production-v7/manifest.json',
 ns['Path']('/mnt/archive/nightcap-releases/twin-grip-dual-wield-20261206/bundle.json'),
 ns['Path']('/mnt/archive/nightcap-releases/twin-grip-dual-wield-20261206/prepared.json'),
 ns['Path']('/mnt/archive/nightcap-releases/twin-grip-dual-wield-20261206/deployed.json'))
ns['main']({action!r},{pin!r})
'''
    result=remote(code,timeout=600)
    result['helper_sha256']=HELPER
    destination=ROOT/'docs/items/stat-rounding-scope-20261206'/('archive-'+action+'.json')
    with destination.open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('inspect','copy','switch'));p.add_argument('--plan-sha256')
    a=p.parse_args();print(json.dumps(run(a.action,a.plan_sha256)))
