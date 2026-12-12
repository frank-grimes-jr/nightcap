"""Read-only successor capture. Retain progression's exact native, quest and task state."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from capture import PINS, ROOT
from compose import PROGRESSION

CODE = r"""
import base64,hashlib,json,sys
from pathlib import Path
stage=Path(STAGE)
assert not stage.is_symlink() and stage.is_dir()
def sha(path):
 with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def read(name):return json.loads((stage/name).read_bytes())
assert sha(stage/'manifest.json')==PIN
m=read('manifest.json')
assert m['kind']=='personal-era-successor-v2' and m['environment']==TARGET
assert m['predecessor_manifest']==APPEARANCE and m['binaries']=={'zone':ZONE}
assert sha(stage/'release_operator.py')==m['files']['release_operator.py']
sys.path.insert(0,str(stage))
import release_operator as operator
assert operator.authenticate(stage,PIN)==m
import predecessor,progression_release as progression,aa_catalog
i=read('independent-verified.json')
d=read('deployed.json')
assert i['status']==d['status']=='PASS' and i['manifest']==d['manifest']==PIN
assert i['source']==d['source']==m['source'] and i['deployed_sha256']==sha(stage/'deployed.json')
p=operator.prepared(stage,PIN,i['prepared_sha256'],m,sha)
assert p['image']==i['image']==d['image']==read('opening.json')['image']
assert not any((stage/k).exists() for k in ('held.json','recovery-started.json'))
assert i['task_sql_sha256']==m['files']['tasks-forward.sql'] and read('task-sql-verified.json')['state']=='after'
assert i['quests_after']==m['quests_after'] and i['native_binding']==m['native_binding']
def refuse(*a):raise AssertionError('Read-only capture')
rt,policy,binary=predecessor.runtime(stage,m,refuse,progression.runtime_class)
projection=progression.TaskProjection(read('tasks-before.json'),read('tasks-after.json'))
rt.check_locks()
current=progression.verify(rt,policy,p,projection,binary,candidate=True)
rt.assert_open()
assert current['started']==i['started']==read('verified-closed.json')['started']
assert current['image']==i['image'] and current['workers']==i['workers']
assert current['cache']==p['baseline']['cache'] and current['runtime']==m['runtime_after']
current['image_ref']=rt.state()['Config']['Image']
if TARGET=='local':current['publication'][str(rt.rt.ops.PTR)]=sha(rt.rt.ops.PTR)
print(json.dumps(dict(status='PASS',environment=TARGET,current=current,players=rt.players(),
 aa_catalog=aa_catalog.capture(lambda q:rt.sql(q).strip()),predecessor_manifest=APPEARANCE,
 progression_manifest=PIN,progression_source=m['source'],progression_verify=sha(stage/'independent-verified.json'),
 task_outside=p['task_outside'],progression_files={k:base64.b64encode((stage/k).read_bytes()).decode() for k in ('tasks-before.json','tasks-after.json','progression_release.py')})))
"""


def capture(target,stage,pin,output):
    assert len(pin)==64 and not output.exists()
    inputs=dict(STAGE=stage,PIN=pin,TARGET=target,APPEARANCE=PINS[target],ZONE=PROGRESSION[target])
    code=''.join(f'{k}={v!r}\n' for k,v in inputs.items())+CODE
    if target=='local':
        cmd=[sys.executable,'-B','-']
    else:
        sys.path.insert(0,str(ROOT/'docs/releases/thj-aa-completion/ops'))
        from transport import SSH
        cmd=[*SSH,'sudo -n python3 -B -']
    value=json.loads(subprocess.check_output(cmd,input=code.encode(),timeout=1200))
    assert value['status']=='PASS' and value['progression_manifest']==pin
    with output.open('x') as stream: json.dump(value,stream,indent=2)
    print('Verified',target,value['current']['binaries']['zone'],value['players'],'players')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('target',choices=PINS)
    p.add_argument('stage')
    p.add_argument('pin')
    p.add_argument('output',type=Path)
    a=p.parse_args()
    capture(a.target,a.stage,a.pin,a.output)
