"""Stage one authenticated preparation retry; never activate the runtime."""
import base64,hashlib,json,shlex,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH
import paired_binding_v7 as binding
PIN='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    package=ROOT/'artifacts/stat-rounding-20261205/release-production-v7'
    manifest,_,_=binding.package(package);main_ref=binding.candidate_sources(manifest,ROOT)
    source=(HERE/'prepare_retry_v7_remote.py').read_bytes();digest=hashlib.sha256(source).hexdigest()
    reviewed_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    source_path='docs/items/stat-rounding-20261205/prepare_retry_v7_remote.py'
    committed=subprocess.check_output(['git','show',reviewed_source+':'+source_path],cwd=ROOT)
    assert committed.replace(b'\r\n',b'\n')==source.replace(b'\r\n',b'\n'),'Retry helper must equal reviewed commit'
    assert binding.sha(package/'manifest.json')==PIN
    code=f'''import base64,hashlib,json,os,subprocess
from pathlib import Path
root=Path('/mnt/archive');assert root.is_mount()
stage=root/'item-stat-rounding-20261205/release-production-v7'
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()=={PIN!r}
assert hashlib.sha256((stage/'image-built.json').read_bytes()).hexdigest()=='0c8d2d6d7a8e66655d2ca1da87fd89a7a68aff65ba346a5a8f7aba2b2def443f'
assert hashlib.sha256((stage/'prepare-request.json').read_bytes()).hexdigest()=='a6af52e33a6fe5c76afae8b2e912b8cadb1dfdd1c2efa479de78a232053cb9c7'
assert not any((stage/n).exists() for n in ['prepared.json','rehearsal.json','activation-started.json','activation-request.json'])
unit='nightcap-item-rounding-20261205-prepare-v7-retry1'
for name in ['nightcap-item-rounding-20261205-prepare-v7',unit]:
 assert subprocess.check_output(['systemctl','show',name,'--property=LoadState','--value'],text=True).strip()=='not-found'
log=(stage/'prepare.log').read_bytes();assert log.endswith(b'AssertionError: Insufficient measured database/archive headroom\\n')
support=root/'item-stat-rounding-20261205/prepare-v7-retry1';os.umask(0o077);support.mkdir()
source=base64.b64decode({base64.b64encode(source).decode()!r});assert hashlib.sha256(source).hexdigest()=={digest!r}
with (support/'prepare_retry_v7_remote.py').open('xb') as f:f.write(source);f.flush();os.fsync(f.fileno())
request=dict(manifest_sha256={PIN!r},helper_sha256={digest!r},failed_log_sha256=hashlib.sha256(log).hexdigest(),main={main_ref!r},unit=unit,reviewed_source={reviewed_source!r})
with (support/'request.json').open('x') as f:json.dump(request,f,indent=2);f.flush();os.fsync(f.fileno())
fd=os.open(support,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
subprocess.run(['systemd-run','--unit='+unit,'--collect','--property=WorkingDirectory='+str(support),'--property=StandardOutput=append:'+str(support/'retry.log'),'--property=StandardError=append:'+str(support/'retry.log'),'python3',str(support/'prepare_retry_v7_remote.py')],check=True,stdout=subprocess.DEVNULL)
print(json.dumps(dict(status='isolated retry started; verify separately',request=request,support=str(support))))
'''
    p=subprocess.run([*SSH,'sudo -n python3 -c '+shlex.quote(code)],capture_output=True,text=True,timeout=180)
    if p.returncode:raise RuntimeError(p.stderr[-2500:])
    result=json.loads(p.stdout)
    with (HERE/'production-paired-v7-retry1-job.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result))

if __name__=='__main__':main()
