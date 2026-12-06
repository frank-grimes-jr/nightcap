"""Read-only baseline capture through authenticated current-release helpers."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[4]
LOCAL=Path('E:/EQ_Local_Dev/_worktrees/item-stat-rounding-scope-20261206/artifacts/item-stat-rounding-scope-20261206/install-local-v1')
PRODUCTION='/mnt/archive/item-stat-rounding-scope-20261206/release-production-v2'
LOCAL_MANIFEST='c1da0b5588149331f3cc36de8a70b8a964902669176d274cbdc29881cc9cd9d6'
PRODUCTION_MANIFEST='6ab2e7fbd61759723b92ad9802e902baaca800a3ddf0a763508b8fdb51ef934a'

CODE=r'''
import copy,gzip,hashlib,json,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
stage=Path(STAGE);manifest=json.loads((stage/'manifest.json').read_bytes())
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(stage/'manifest.json')==PIN
for name,pin in manifest['files'].items():
 p=stage/name;assert p.is_file() and not p.is_symlink() and sha(p)==pin,name
sys.path.insert(0,str(stage))
def load(name,path):
 mod=types.ModuleType(name);mod.__file__=str(path);exec(compile(path.read_bytes(),str(path),'exec'),mod.__dict__);return mod
def refuse(*args):raise AssertionError('Capture may not save or mutate runtime')
import content,paired_runtime,aa_catalog
prepared=json.loads((stage/'prepared.json').read_bytes())
independent=json.loads((stage/'independent-verified.json').read_bytes())
assert prepared['status']==independent['status']=='PASS'
native=load('native',stage/'native_world_probe.py')
if ENVIRONMENT=='local':
 envelope=json.loads((stage/'install-envelope.json').read_bytes())
 for name,pin in envelope['files'].items():assert sha(stage/name)==pin
 core=load('core',stage/'install_local.py')
 envelope,m,prepared=core.authenticate(stage,sha(stage/'install-envelope.json'))
 Runtime=core.runtime_class(paired_runtime.Runtime,native,aa_catalog)
 rt=Runtime(stage,m,refuse)
else:
 release=load('release',stage/'production_release.py')
 historical=load('historical',stage/'historical_guard.py')
 for name,pin in historical.LEGACY_FILES.items():assert sha(historical.LEGACY.parent/name)==pin
 import item_stat_rounding
 policy=content.Policy(stage/'correction.json.gz')
 originals=types.SimpleNamespace(rows={r['id']:r for r in json.loads(gzip.decompress((stage/'original-preimages.json.gz').read_bytes()))['items']})
 project=release.expected_originals(originals,policy,item_stat_rounding.apply,'after')
 Runtime=release.runtime_class(paired_runtime.Runtime,native,aa_catalog)
 m=dict(manifest,baseline=prepared['baseline'])
 with historical.rounded_guard(originals,item_stat_rounding.FIELDS,project,[]):rt=Runtime(stage,m,refuse)
 core=load('core',stage/'install_core.py')
policy=content.Policy(stage/'correction.json.gz')
current=core.verify(rt,policy,'after',prepared)
assert current['image']==independent['image'] and current['started']==independent['started']
rt.assert_open();rt.assert_config(prepared['baseline'])
current['image_ref']=rt.state()['Config']['Image']
if ENVIRONMENT=='local':current['publication'][str(rt.rt.ops.PTR)]=sha(rt.rt.ops.PTR)
print(json.dumps(dict(status='PASS',environment=ENVIRONMENT,current=current,players=rt.players(),aa_catalog=aa_catalog.capture(lambda q:rt.sql(q).strip()),predecessor_manifest=PIN,predecessor_verified_sha256=sha(stage/'independent-verified.json'))))
'''

def capture(environment,output):
    assert not output.exists()
    stage=str(LOCAL) if environment=='local' else PRODUCTION
    pin=LOCAL_MANIFEST if environment=='local' else PRODUCTION_MANIFEST
    code='STAGE='+repr(stage)+'\nPIN='+repr(pin)+'\nENVIRONMENT='+repr(environment)+'\n'+CODE
    if environment=='local':command=[sys.executable,'-B','-']
    else:
        sys.path.insert(0,str(ROOT/'docs/releases/thj-aa-completion/ops'))
        from transport import SSH
        command=[*SSH,'sudo -n python3 -B -']
    result=subprocess.run(command,input=code.encode(),capture_output=True,timeout=900,check=True)
    value=json.loads(result.stdout)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as f:json.dump(value,f,indent=2);f.write('\n')
    print(json.dumps(dict(status=value['status'],environment=environment,image=value['current']['image'],zone=value['current']['binaries']['zone'],workers=len(value['current']['workers']),players=value['players'],sha256=hashlib.sha256(output.read_bytes()).hexdigest())))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--environment',choices=('local','production'),required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();capture(a.environment,a.output)
