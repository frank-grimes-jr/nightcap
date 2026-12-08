"""Read-only LocalDev baseline through the authenticated current Yael release."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
LOCAL = 'E:/EQ_Local_Dev/_worktrees/restore-yael-20261206/artifacts/master-yael/ops/release-local-v3'
PINS = {'local':'9c983e8a228f1ea183164c6ae26697e9afe74be87ffd2bceaddc2cb62f9763ca'}
CODE = r'''
import gzip,hashlib,json,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
stage=Path(STAGE)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(stage/'manifest.json')==PIN
m=json.loads((stage/'manifest.json').read_bytes())
assert m['kind']=='master-yael-spawn-v1' and m['environment']==ENVIRONMENT
for name,pin in m['files'].items():
 p=stage/name;assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==pin,name
sys.path.insert(0,str(stage))
import binary_release as binary,content,paired_runtime,aa_catalog
def load(name,p):
 mod=types.ModuleType(name);mod.__file__=str(p);exec(compile(p.read_bytes(),str(p),'exec'),mod.__dict__);return mod
def refuse(*a):raise AssertionError('Read-only capture cannot save runtime receipts')
core=load('core',stage/'install_core.py');native=load('native',stage/'native_world_probe.py')
policy=content.Policy(stage/'correction.json.gz')
prepared=json.loads((stage/'prepared.json').read_bytes());independent=json.loads((stage/'independent-verified.json').read_bytes())
assert ENVIRONMENT=='local'
import yael_release
projection=yael_release.SpawnProjection(json.loads((stage/'yael-before.json').read_bytes()),json.loads((stage/'yael-after.json').read_bytes()))
assert prepared['status']==independent['status']=='PASS' and prepared['manifest']==independent['manifest']==PIN
assert independent['prepared_sha256']==sha(stage/'prepared.json')
assert independent['deployed_sha256']==sha(stage/'deployed.json')
Base=core.runtime_class(paired_runtime.Runtime,native,aa_catalog);rt=binary.runtime_class(Base)(stage,m,refuse)
current=yael_release.verify(rt,policy,prepared,projection,binary,candidate=True)
assert current['image']==independent['image'] and current['started']==independent['started']
rt.assert_open();rt.assert_config(prepared['baseline'])
current['image_ref']=rt.state()['Config']['Image']
if ENVIRONMENT=='local':current['publication'][str(rt.rt.ops.PTR)]=sha(rt.rt.ops.PTR)
quests=json.loads(rt.command('docker','exec',rt.state()['Id'],'python3','-c',TREE_CODE)) if hasattr(rt,'command') else json.loads(__import__('subprocess').check_output(['docker','exec',rt.state()['Id'],'python3','-c',TREE_CODE]))
print(json.dumps(dict(quests=quests,status='PASS',environment=ENVIRONMENT,current=current,players=rt.players(),
 aa_catalog=aa_catalog.capture(lambda q:rt.sql(q).strip()),predecessor_manifest=PIN,
 predecessor_verified_sha256=sha(stage/'independent-verified.json'))))
'''


def capture(environment, output):
    assert environment=='local', 'No production operator'
    assert not output.exists()
    from progression_release import TREE_CODE
    code = 'STAGE='+repr(LOCAL)+'\nPIN='+repr(PINS[environment])+'\nENVIRONMENT='+repr(environment)+'\nTREE_CODE='+repr(TREE_CODE)+'\n'+CODE
    command = [sys.executable, '-B', '-']
    result = subprocess.run(command, input=code.encode(), capture_output=True, timeout=900)
    if result.returncode:
        sys.stderr.write(result.stderr.decode(errors='replace')[-6000:])
        raise RuntimeError('Read-only predecessor verification failed')
    value = json.loads(result.stdout)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        json.dump(value, stream, indent=2); stream.write('\n')
    print(json.dumps(dict(status=value['status'], environment=environment, image=value['current']['image'],
        players=value['players'], sha256=hashlib.sha256(output.read_bytes()).hexdigest())))


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--environment', choices=('local',), required=True);p.add_argument('--output', type=Path, required=True)
    a=p.parse_args();capture(a.environment,a.output)
