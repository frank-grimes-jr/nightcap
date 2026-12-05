"""Start isolated preparation once after complete authenticated archive staging."""
import hashlib,json,shlex,subprocess,sys
from pathlib import Path
import paired_binding_v7 as binding
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH
PIN='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'

def remote_code(main,source_hash,transport):
    return f'''import json,os,hashlib,subprocess
from pathlib import Path
root=Path('/mnt/archive');assert root.is_mount()
stage=root/'item-stat-rounding-20261205/release-production-v7'
assert stage.is_dir() and not stage.is_symlink()
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()=={PIN!r}
m=json.loads((stage/'manifest.json').read_bytes())
assert m['environment']=='production'
assert set(p.name for p in stage.iterdir())==set(m['files'])|{{'manifest.json'}}
for name,digest in m['files'].items():
 p=stage/name;assert Path(name).name==name and p.is_file() and not p.is_symlink()
 assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,name
unit='nightcap-item-rounding-20261205-prepare-v7'
assert subprocess.check_output(['systemctl','show',unit,'--property=LoadState','--value'],text=True).strip()=='not-found'
request=dict(unit=unit,manifest={PIN!r},main={main!r},source_provenance=m['source_provenance'],start_helper_sha256={source_hash!r},transport_receipts={transport!r})
with (stage/'prepare-request.json').open('x') as f:json.dump(request,f);f.flush();os.fsync(f.fileno())
fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
subprocess.run(['systemd-run','--unit='+unit,'--collect','--property=WorkingDirectory='+str(stage),'--property=StandardOutput=append:'+str(stage/'prepare.log'),'--property=StandardError=append:'+str(stage/'prepare.log'),'python3',str(stage/'release.py'),'prepare'],check=True,stdout=subprocess.DEVNULL)
print(json.dumps(dict(stage=str(stage),unit=unit,manifest={PIN!r},status='isolated rehearsal started; verify separately',start_helper_sha256={source_hash!r},transport_receipts={transport!r})))
'''

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    package=ROOT/'artifacts/stat-rounding-20261205/release-production-v7'
    m,_,_=binding.package(package);main_ref=binding.candidate_sources(m,ROOT)
    assert hashlib.sha256((package/'manifest.json').read_bytes()).hexdigest()==PIN
    transport={}
    for name in ['production-v7-resumed-transport.json','production-v7-zone-transport.json']:
        p=ROOT/'artifacts/stat-rounding-20261205'/name;r=json.loads(p.read_bytes())
        assert r['status']=='PASS' and r['manifest_sha256']==PIN
        transport[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    code=remote_code(main_ref,hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),transport)
    p=subprocess.run([*SSH,'sudo -n python3 -c '+shlex.quote(code)],capture_output=True,text=True,timeout=180)
    if p.returncode:raise RuntimeError(p.stderr[-3000:])
    result=json.loads(p.stdout)
    with Path(__file__).with_name('production-paired-v7-prepare-job.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result))

if __name__=='__main__':main()
