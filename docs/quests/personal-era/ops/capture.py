"""Read-only baseline through the independently verified appearance release."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
LOCAL = 'E:/EQ_Local_Dev/_worktrees/raid-appearance-20261208/artifacts/raid-art-20261208-local-v1'
PRODUCTION = '/mnt/archive/nightcap-releases/raid-art-20261208-production-v1'
PINS = {'local':'990beeb7f5f74905ecc7e5586c43de32d8635649f1aec226b75d99b300f81de2','production':'1cee2de82c46b82ab4222b6fd2b337a83d2b473f2af0a83c9b5e5cfb61fd36a9'}
CODE = r'''
import hashlib,json,subprocess,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
predecessor=types.ModuleType('predecessor');exec(PREDECESSOR_CODE,predecessor.__dict__)
stage=Path(STAGE)
m,p,i,expected=predecessor.authenticate(stage,PIN)
assert m['environment']==ENVIRONMENT
rt,policy,binary=predecessor.runtime(stage,m,lambda *a:(_ for _ in ()).throw(AssertionError('Read-only capture')))
current=rt.snapshot();rt.compare(current,expected)
assert current['started']==i['started'] and current['workers']==i['workers']
assert policy.verify(rt.sql,'after')==i['items'];rt.contract('after')
rt.assert_open();rt.assert_config(p['baseline'])
assert rt.stable()==current
current['image_ref']=rt.state()['Config']['Image']
if ENVIRONMENT=='local':current['publication'][str(rt.rt.ops.PTR)]=predecessor.sha(rt.rt.ops.PTR)
quests=json.loads(subprocess.check_output(['docker','exec',rt.state()['Id'],'python3','-c',TREE_CODE]))
import aa_catalog
print(json.dumps(dict(quests=quests,status='PASS',environment=ENVIRONMENT,current=current,players=rt.players(),
 predecessor_capsule=predecessor.capsule(stage),appearance_items=i['items'],aa_catalog=aa_catalog.capture(lambda q:rt.sql(q).strip()),predecessor_manifest=PIN,
 predecessor_verified_sha256=predecessor.sha(stage/'independent-verified.json'))))
'''


def capture(environment, output):
    assert environment in PINS
    assert not output.exists()
    from progression_release import TREE_CODE
    code = 'STAGE='+repr(LOCAL if environment=='local' else PRODUCTION)+'\nPIN='+repr(PINS[environment])+'\nENVIRONMENT='+repr(environment)+'\nTREE_CODE='+repr(TREE_CODE)+'\nPREDECESSOR_CODE='+repr((Path(__file__).parent/'predecessor.py').read_text())+'\n'+CODE
    if environment=='local':command=[sys.executable,'-B','-']
    else:
        sys.path.insert(0,str(ROOT/'docs/releases/thj-aa-completion/ops'))
        from transport import SSH
        command=[*SSH,'sudo','-n','python3','-B','-']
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
    p=argparse.ArgumentParser();p.add_argument('--environment', choices=tuple(PINS), required=True);p.add_argument('--output', type=Path, required=True)
    a=p.parse_args();capture(a.environment,a.output)
