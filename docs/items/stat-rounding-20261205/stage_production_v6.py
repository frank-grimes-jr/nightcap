"""Stage a fresh authenticated production package; run isolated prepare once."""
import sys,json,subprocess,tarfile,shlex,hashlib
from pathlib import Path
import paired_binding_v6 as binding
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from control import SSH
art=ROOT/'artifacts/stat-rounding-20261205';package=art/'release-production-v6';tarpath=art/'release-production-v6.tar.gz'
m,_,_=binding.package(package)
main=binding.candidate_sources(m,ROOT)
with tarfile.open(tarpath,'x:gz') as tar:
 for p in sorted(package.iterdir()):
  assert p.is_file() and not p.is_symlink();tar.add(p,arcname=p.name,recursive=False)
pin=hashlib.sha256((package/'manifest.json').read_bytes()).hexdigest()
code=f'''import json,os,tarfile,sys,hashlib,subprocess
from pathlib import Path
root=Path('/mnt/archive');assert root.is_mount()
stage=root/'item-stat-rounding-20261205/release-production-v6';archive=root/'item-stat-rounding-20261205/runtime-v6'
assert not stage.exists() and stage.resolve().is_relative_to(root.resolve())
os.umask(0o077);stage.mkdir(parents=True);archive.mkdir(parents=True,exist_ok=True)
with tarfile.open(fileobj=sys.stdin.buffer,mode='r|gz') as tar:
 count=0
 for member in tar:
  count+=1;assert count<100 and member.isfile() and Path(member.name).name==member.name and member.size<500*1024**2
  with (stage/member.name).open('xb') as f:
   import shutil;shutil.copyfileobj(tar.extractfile(member),f);f.flush();os.fsync(f.fileno())
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()=={pin!r}
m=json.loads((stage/'manifest.json').read_bytes())
assert m['environment']=='production' and m['source']=={m['source']!r}
assert m['source_provenance']=={m['source_provenance']!r}
for name,digest in m['files'].items():
 assert Path(name).name==name and hashlib.sha256((stage/name).read_bytes()).hexdigest()==digest
unit='nightcap-item-rounding-20261205-prepare-v6'
assert subprocess.check_output(['systemctl','show',unit,'--property=LoadState','--value'],text=True).strip()=='not-found'
with (stage/'prepare-request.json').open('x') as f:
 json.dump(dict(unit=unit,manifest={pin!r},main={main!r},source_provenance=m['source_provenance']),f);f.flush();os.fsync(f.fileno())
fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
subprocess.run(['systemd-run','--unit='+unit,'--collect','--property=WorkingDirectory='+str(stage),'--property=StandardOutput=append:'+str(stage/'prepare.log'),'--property=StandardError=append:'+str(stage/'prepare.log'),'python3',str(stage/'release.py'),'prepare'],check=True,stdout=subprocess.DEVNULL)
print(json.dumps(dict(stage=str(stage),unit=unit,manifest={pin!r},status='isolated rehearsal started; verify separately')))
'''
with tarpath.open('rb') as f:
 p=subprocess.run([*SSH,'sudo -n python3 -c '+shlex.quote(code)],stdin=f,capture_output=True,timeout=300)
if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-2000:])
result=json.loads(p.stdout);(Path(__file__).parent/'production-paired-v6-prepare-job.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


