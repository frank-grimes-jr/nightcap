"""Read-only LocalDev capture and local package construction; never activate here."""
import argparse,ast,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];PRIOR=ROOT/'docs/releases/classic-qa-20261127/ops'
sys.path.insert(0,str(HERE.parent/'release'))
from content import Policy
BASE='a2653757a57698e1bdbbd140d75afab879a6fa6a02c5ffad8347ad01547c0dc1'
IMAGE='sha256:0d0cec8f788b7415f47efe2cd48faa08fef0b29b6c42de6ba292f306b6ff3202'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,d):
    with p.open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')

def runtime_patterns():
    source=PRIOR/'runtime_errors.py'
    tree=ast.parse(source.read_text())
    values=[node.value for node in tree.body if isinstance(node,ast.Assign)
            and any(isinstance(t,ast.Name) and t.id=='PATTERNS' for t in node.targets)]
    assert len(values)==1
    patterns=ast.literal_eval(values[0])
    assert set(patterns)=={'native','quest','database'} and all(isinstance(v,str) for v in patterns.values())
    return (json.dumps({'source_sha256':sha(source),'patterns':patterns},indent=2)+'\n').encode()

def offline_smoke(destination):
    # A fresh interpreter can see only packaged modules, not the source checkout.
    # Block subprocess transports before imports, then exercise the lazy snapshot
    # dependencies using inert fixtures. No Docker, SQL, SSH or world RPC occurs.
    code="""import json,sys,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
def forbidden(*args,**kwargs):raise AssertionError('Offline smoke attempted external process')
subprocess.check_output=subprocess.run=subprocess.Popen=forbidden
import release
import boot_config
rt=release.rt;rt.initialize(Path(sys.argv[1]),lambda *args:None)
assert rt.ops.LOCAL and rt.ops.SERVICE=='eqemu-server'
rt.compose=lambda *args,**kwargs:b'{"offline":true}'
rt.state=lambda:{'State':{'StartedAt':'offline'},'Id':'offline'}
rt.run=lambda *args,**kwargs:b''
assert rt.snapshot()=={'offline':True}
rt.run=lambda *args,**kwargs:b'Segmentation fault'
try:rt.snapshot()
except AssertionError:pass
else:raise AssertionError('Runtime patterns did not reject native error')
print('PASS packaged offline imports, initialization and runtime pattern checks')
"""
    subprocess.run([sys.executable,'-I','-c',code,str(destination.resolve())],cwd=destination,check=True)
def capture(output):
    spec=importlib.util.spec_from_file_location('local_common',PRIOR/'release.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
    assert o.LOCAL
    p=Policy(HERE/'item-policy.json');p.verify(lambda q,db:o.db(q),'before')
    state=o.state(o.SERVICE);assert state['Image']==IMAGE and state['State']['Health']['Status']=='healthy'
    snap=json.loads(o.compose('exec','-T',o.SERVICE,'python3','-',data=(HERE/'snapshot.py').read_bytes()))
    assert snap['binaries']['zone']==BASE
    save(output,dict(environment='local',image=IMAGE,image_ref=state['Config']['Image'],policy_sha256=sha(HERE/'item-policy.json'),**snap))

def package(destination,capture_path,source):
    assert not destination.exists()
    cap=read(capture_path);assert cap['environment']=='local' and cap['image']==IMAGE and cap['policy_sha256']==sha(HERE/'item-policy.json')
    plan=read(HERE/'item-policy.json');binding=plan['environment_binding']
    assert binding['environment']=='local' and binding['source_policy_sha256']==sha(HERE.parent/'item-policy.json') and binding['local_capture_sha256']==sha(HERE/'preimage-differences.json')
    build=HERE.parent/'native/local/build.json';contract=HERE.parent/'native/local/runtime-contract.json'
    binary=ROOT/'artifacts/classic-balance-20261204/native/local/zone'
    proof=read(build);assert proof['baseline']['zone']==BASE and proof['binaries']['zone']==sha(binary) and proof['runtime_contract_sha256']==sha(contract)
    files={n:(HERE/n).read_bytes() for n in ('release.py','runtime.py','snapshot.py','preservation.py','boot_config.py','item-policy.json','migration.json','forward.sql','rollback.sql')}
    files.update({'content.py':(HERE.parent/'release/content.py').read_bytes(),'common.py':(PRIOR/'release.py').read_bytes(),'runtime-patterns.json':runtime_patterns(),'world_count.py':(ROOT/'docs/dungeons/readiness-20261106/deployment/world_count.py').read_bytes(),'zone':binary.read_bytes(),'build.json':build.read_bytes(),'runtime-contract.json':contract.read_bytes()})
    m=dict(environment='local',source=source,base_image=IMAGE,base_tag=cap['image_ref'],binaries=cap['binaries'],zone=proof['binaries']['zone'],cache=cap['cache'],runtime=cap['runtime'],environment_binding=binding,layout=read(HERE.parent/'release/layout.json')['layout'],files={n:hashlib.sha256(v).hexdigest() for n,v in files.items()})
    destination.mkdir()
    for name,data in files.items():(destination/name).write_bytes(data)
    save(destination/'manifest.json',m)
    offline_smoke(destination)
    return m
if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
    c=sub.add_parser('capture');c.add_argument('--output',type=Path,required=True)
    b=sub.add_parser('package');b.add_argument('--destination',type=Path,required=True);b.add_argument('--capture',type=Path,required=True);b.add_argument('--source',required=True)
    a=p.parse_args()
    if a.action=='capture':capture(a.output)
    else:print(json.dumps(package(a.destination,a.capture,a.source)['environment_binding']))
