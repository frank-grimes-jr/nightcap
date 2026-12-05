"""Read-only production capture and local package construction. No remote writes."""
import argparse,hashlib,importlib.util,json,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
BASE_ZONE='cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c'
BASE_IMAGE='sha256:675eb952dd9e46ac3ab8562ab64009d5300ba45e21bae2e6144e236f9a296dbf'
SSH=['C:/Windows/System32/OpenSSH/ssh.exe','-i','C:/Users/verre/.ssh/nightcap_ovh','-o','BatchMode=yes','-o','ConnectTimeout=15','-o','StrictHostKeyChecking=yes','ubuntu@135.148.47.202']
def sha(data):return hashlib.sha256(data).hexdigest()
def read(path):return json.loads(path.read_bytes())
def save(path,data):
    with path.open('x',encoding='utf8') as f:json.dump(data,f,indent=2);f.write('\n')
def capture(output):
    code='''import datetime,hashlib,importlib.util,json,types
from pathlib import Path
path=Path('/opt/nightcap/releases/stock-worn-atk-20261113-v1/release.py')
spec=importlib.util.spec_from_file_location('stock',path);op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
game=op.r.compact('game');pending=[op];seen=set();helpers={}
while pending:
 module=pending.pop()
 if id(module) in seen:continue
 seen.add(id(module));file=getattr(module,'__file__','') or ''
 if not file.startswith('/opt/nightcap/releases/'):continue
 helpers[file]=op.sha(Path(file));pending.extend(v for v in vars(module).values() if isinstance(v,types.ModuleType))
result=dict(environment='production',captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),image=game['image_id'],
 services={k:op.r.compact(k) for k in ('game','gateway','db','web','tunnel')},base_hashes=op.r.image_hashes(game['image_id']),
 caches=op.h.caches(),channel=op.sha(op.ROOT/'data/public/channel.json'),stock_operator=op.sha(path),helpers=helpers,players=op.a.prior.players())
assert game['running'] and game['health']=='healthy'
print(json.dumps(result))
'''
    result=subprocess.run([*SSH,'sudo -n python3 -'],input=code,text=True,capture_output=True,timeout=120)
    if result.returncode:raise RuntimeError(result.stderr[-1500:])
    data=json.loads(result.stdout);assert data['image']==BASE_IMAGE and data['base_hashes']['bin/zone']==BASE_ZONE
    save(output,data)

def package(destination,capture_path,binary,build_path,contract_path,source):
    assert not destination.exists() and re.fullmatch('[0-9a-f]{40}',source)
    before=read(capture_path);assert before['environment']=='production' and before['image']==BASE_IMAGE and before['base_hashes']['bin/zone']==BASE_ZONE
    build=read(build_path);assert build['baseline']['zone']==BASE_ZONE and set(build['binaries'])=={'zone'}
    assert sha(binary.read_bytes())==build['binaries']['zone']
    # Use the current final generated SQL, not a frozen early 680-family candidate.
    sys.path.insert(0,str(ROOT/'tools'))
    spec=importlib.util.spec_from_file_location('balance_migration',HERE.parent/'migration.py')
    generator=importlib.util.module_from_spec(spec);spec.loader.exec_module(generator)
    plan=read(HERE.parent/'item-policy.json');forward,rollback=generator.generate(plan)
    assert (HERE.parent/'forward.sql').read_text()==forward and (HERE.parent/'rollback.sql').read_text()==rollback
    files={name:(HERE/name).read_bytes() for name in ('release.py','content.py','isolated.py')}
    files.update({name:(HERE.parent/name).read_bytes() for name in ('item-policy.json','migration.json','forward.sql','rollback.sql')})
    files.update({'bin/zone':binary.read_bytes(),'build.json':build_path.read_bytes(),'runtime-contract.json':contract_path.read_bytes()})
    contract=read(contract_path);assert set(contract)=={'schema','content'} and all(contract.values())
    # The caller supplies the exact contract extracted from the retained build;
    # its reviewed fingerprint must be present in the linked build summary.
    assert build['runtime_contract_sha256']==sha(files['runtime-contract.json'])
    layout=read(HERE/'layout.json')['layout']
    manifest={k:before[k] for k in ('environment','image','services','base_hashes','caches','channel','stock_operator','helpers')}
    manifest.update(source=source,binaries=build['binaries'],layout=layout,files={k:sha(v) for k,v in files.items()})
    destination.mkdir(mode=0o700)
    for name,data in files.items():
        path=destination/name;path.parent.mkdir(exist_ok=True,mode=0o700)
        with path.open('xb') as f:f.write(data)
    save(destination/'manifest.json',manifest)
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest='action',required=True)
    c=sub.add_parser('capture');c.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('package')
    for name in ('destination','capture','binary','build','contract'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source',required=True)
    args=parser.parse_args()
    if args.action=='capture':capture(args.output)
    else:print(json.dumps(package(args.destination,args.capture,args.binary,args.build,args.contract,args.source)['binaries']))
