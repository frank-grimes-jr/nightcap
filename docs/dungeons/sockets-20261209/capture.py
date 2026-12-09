"""Read-only baseline through the authenticated verified appearance release."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
LOCAL = 'E:/EQ_Local_Dev/_worktrees/raid-appearance-20261208/artifacts/raid-art-20261208-local-v1'
PRODUCTION = '/mnt/archive/nightcap-releases/raid-art-20261208-production-v1'
PINS = {'local': '990beeb7f5f74905ecc7e5586c43de32d8635649f1aec226b75d99b300f81de2', 'production': '1cee2de82c46b82ab4222b6fd2b337a83d2b473f2af0a83c9b5e5cfb61fd36a9'}
CODE = r'''
import gzip,hashlib,json,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
stage=Path(STAGE)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(stage/'manifest.json')==PIN
m=json.loads((stage/'manifest.json').read_bytes())
assert m['kind']=='raid-art-20261208' and m['environment']==ENVIRONMENT
for name,pin in m['files'].items():
 p=stage/name;assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==pin,name
sys.path.insert(0,str(stage))
import copy,content,paired_runtime,aa_catalog,appearance
def load(name,p):
 mod=types.ModuleType(name);mod.__file__=str(p);exec(compile(p.read_bytes(),str(p),'exec'),mod.__dict__);return mod
def refuse(*a):raise AssertionError('Read-only capture cannot save runtime receipts')
core=load('core',stage/'install_core.py');native=load('native',stage/'native_world_probe.py')
policy=appearance.Policy(stage/'plan.json')
prepared=json.loads((stage/'prepared.json').read_bytes());independent=json.loads((stage/'independent-verified.json').read_bytes())
assert independent['source']==m['source'] and len(independent['workers'])==12
assert prepared['status']==independent['status']=='PASS' and prepared['manifest']==independent['manifest']==PIN
assert independent['prepared_sha256']==sha(stage/'prepared.json')
assert independent['deployed_sha256']==sha(stage/'deployed.json')
if ENVIRONMENT=='local':
 Base=core.runtime_class(paired_runtime.Runtime,native,aa_catalog);rt=Base(stage,m,refuse)
else:
 release=load('release',stage/'production_release.py');historical=load('historical',stage/'historical_guard.py')
 for name,pin in historical.LEGACY_FILES.items():assert sha(historical.LEGACY.parent/name)==pin
 import item_stat_rounding
 originals=types.SimpleNamespace(rows={r['id']:r for r in json.loads(gzip.decompress((stage/'original-preimages.json.gz').read_bytes()))['items']})
 project=release.expected_originals(originals,content.Policy(stage/'correction.json.gz'),item_stat_rounding.apply,'after')
 Base=release.runtime_class(paired_runtime.Runtime,native,aa_catalog)
 with historical.rounded_guard(originals,item_stat_rounding.FIELDS,project,[]):rt=Base(stage,m,refuse)
expected=copy.deepcopy(prepared['baseline'])
expected['image']=prepared['image']
expected['binaries'].update(m['binaries'])
expected['cache']['items']=prepared['rehearsal']['items_sha256']
expected['restarts']=independent.get('restarts',0)
if ENVIRONMENT=='local':
 boot=json.loads((stage/'reboot-verified-closed.json').read_bytes())
 assert boot['started']==independent['started'] and boot['restarts']==expected['restarts']
 expected['services']=boot['services']
rt.check_locks()
assert policy.verify(rt.sql,'after')==prepared['items']
rt.contract('after')
current=rt.stable()
rt.compare(current,expected)
assert current['workers']==independent['workers'] and current['cache']==independent['cache']
assert current['image']==independent['image'] and current['started']==independent['started']
rt.assert_open();rt.assert_config(prepared['baseline'])
current['image_ref']=rt.state()['Config']['Image']
if ENVIRONMENT=='local':current['publication'][str(rt.rt.ops.PTR)]=sha(rt.rt.ops.PTR)
print(json.dumps(dict(status='PASS',environment=ENVIRONMENT,current=current,players=rt.players(),
 aa_catalog=aa_catalog.capture(lambda q:rt.sql(q).strip()),predecessor_manifest=PIN,
 predecessor_verified_sha256=sha(stage/'independent-verified.json'))))
'''


def capture(environment, output):
    assert not output.exists()
    code = 'STAGE='+repr(LOCAL if environment == 'local' else PRODUCTION)+'\nPIN='+repr(PINS[environment])+'\nENVIRONMENT='+repr(environment)+'\n'+CODE
    if environment == 'local':
        command = [sys.executable, '-B', '-']
    else:
        sys.path.insert(0, str(ROOT/'docs/releases/thj-aa-completion/ops'))
        from transport import SSH
        command = [*SSH, 'sudo -n python3 -B -']
    result = subprocess.run(command, input=code.encode(), stdout=subprocess.PIPE, timeout=900, check=True)
    value = json.loads(result.stdout)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        json.dump(value, stream, indent=2); stream.write('\n')
    print(json.dumps(dict(status=value['status'], environment=environment, image=value['current']['image'],
        players=value['players'], sha256=hashlib.sha256(output.read_bytes()).hexdigest())))


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--environment', choices=PINS, required=True);p.add_argument('--output', type=Path, required=True)
    a=p.parse_args();capture(a.environment,a.output)
