"""Reviewed archive-only delta transport; never changes the live image or starts prepare."""
import io,json,hashlib,shlex,subprocess,sys,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH
ART=Path('E:/EQ_Local_Dev/artifacts/stat-rounding-20261205')
PIN='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
BASE='1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef'
ZONE='332483e245b6b9cb2ffab9abc20be022a5f761ba582e9516babf96e4c869cd8c'
IMAGE='sha256:b92fdb4f526630047379345918687e846ab8c26d292dafd641ad07486e1bc946'
FILES={'zone.delta':'673f954ff9bd3cc810ecd8b29fdf87001854ffb979af100d1056754813277f11',
       'xdelta3':'326f51f66d401306b69c9273a04b84a1bbac1089986fdff8ed412ce2de750cd0'}

def remote_code():
    inner=f'''import hashlib,subprocess,json
from pathlib import Path
p=Path('/opt/nightcap/bin/zone');assert hashlib.sha256(p.read_bytes()).hexdigest()=={BASE!r}
subprocess.run(['/support/xdelta3','-d','-s',str(p),'/support/zone.delta','/support/reconstructed-zone'],check=True)
out=Path('/support/reconstructed-zone');assert hashlib.sha256(out.read_bytes()).hexdigest()=={ZONE!r}
print(json.dumps(dict(baseline={BASE!r},zone={ZONE!r})))
'''
    return f'''import hashlib,json,os,sys,tarfile,subprocess,datetime
from pathlib import Path
root=Path('/mnt/archive');assert root.is_mount()
stage=root/'item-stat-rounding-20261205/release-production-v7'
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()=={PIN!r}
assert subprocess.check_output(['systemctl','show','nightcap-item-rounding-20261205-prepare-v7','--property=LoadState','--value'],text=True).strip()=='not-found'
assert not (stage/'zone').exists() and not (stage/'zone').is_symlink()
assert not any((stage/n).exists() for n in ['prepare-request.json','prepared.json','activation-request.json'])
support=root/'item-stat-rounding-20261205/transport-zone-v7';os.umask(0o077);support.mkdir()
expected={FILES!r};seen=set()
with tarfile.open(fileobj=sys.stdin.buffer,mode='r|') as tar:
 for member in tar:
  assert member.isfile() and member.name in expected and member.name not in seen and member.size<10*1024**2
  seen.add(member.name);data=tar.extractfile(member).read();assert hashlib.sha256(data).hexdigest()==expected[member.name]
  with (support/member.name).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert seen==set(expected);(support/'xdelta3').chmod(0o755)
cmd=['docker','run','--rm','--network','none','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges','--user','0:0','--mount','type=bind,src='+str(support)+',dst=/support','--entrypoint','python3',{IMAGE!r},'-c',{inner!r}]
p=subprocess.run(cmd,capture_output=True,text=True,timeout=180);assert p.returncode==0,p.stderr[-2000:]
proof=json.loads(p.stdout);out=support/'reconstructed-zone'
assert hashlib.sha256(out.read_bytes()).hexdigest()=={ZONE!r}
out.chmod(0o755)
with out.open('rb') as f:os.fsync(f.fileno())
os.link(out,stage/'zone')
fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
result=dict(status='PASS',manifest_sha256={PIN!r},image={IMAGE!r},binaries=proof,files=expected,completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope='Archive-only reconstruction; prepare not started; active runtime untouched')
with (support/'receipt.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result))
'''

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    buffer=io.BytesIO()
    with tarfile.open(fileobj=buffer,mode='w') as tar:
        for name,path in [('zone.delta',ART/'zone-v7.delta'),('xdelta3',ART/'xdelta3-v7')]:
            data=path.read_bytes();assert hashlib.sha256(data).hexdigest()==FILES[name]
            info=tarfile.TarInfo(name);info.size=len(data);tar.addfile(info,io.BytesIO(data))
    p=subprocess.run([*SSH,'sudo -n python3 -c '+shlex.quote(remote_code())],input=buffer.getvalue(),capture_output=True,timeout=300)
    if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-3000:])
    receipt=json.loads(p.stdout);receipt['transport_source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    receipt['utility_package_sha256']='90e8e79355e94ba203797e36a467b02e2454bc7c7670e1b9da142e0b3166fe4f'
    receipt['utility_package']='Debian bookworm amd64 xdelta3 3.0.11-dfsg-1.2; apt metadata SHA256 matched HTTPS package; extracted only'
    with (ROOT/'artifacts/stat-rounding-20261205/production-v7-zone-transport.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
    print(json.dumps(receipt))

if __name__=='__main__':main()
