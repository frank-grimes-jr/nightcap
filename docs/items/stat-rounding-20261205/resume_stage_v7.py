"""Complete only verified missing upload bytes. Never starts prepare or changes runtime.

Run only after review. Re-running verifies existing bytes and resumes safely.
Original package/manifest and existing remote bytes are never replaced.
"""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
import datetime

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH

PIN = '8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
STAGE = '/mnt/archive/item-stat-rounding-20261205/release-production-v7'
PACKAGE = ROOT/'artifacts/stat-rounding-20261205/release-production-v7'
CHUNK = 4*1024*1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def remote(code, payload=None):
    result = subprocess.run([*SSH, 'sudo -n python3 -c '+shlex.quote(code)],
                            input=payload, capture_output=True, timeout=180)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')[-2000:])
    return json.loads(result.stdout)


def guard():
    return f'''import hashlib,json,os,sys,subprocess,fcntl
from pathlib import Path
stage=Path({STAGE!r})
assert Path('/mnt/archive').is_mount() and stage.is_dir() and not stage.is_symlink()
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()=={PIN!r}
assert subprocess.check_output(['systemctl','show','nightcap-item-rounding-20261205-prepare-v7','--property=LoadState','--value'],text=True).strip()=='not-found'
assert not any((stage/n).exists() for n in ['prepare-request.json','prepared.json','activation-request.json','deployed.json'])
'''


def state(name):
    assert Path(name).name == name
    return remote(guard()+f'''
p=stage/{name!r}
assert not p.is_symlink()
assert not p.exists() or p.is_file()
print(json.dumps(dict(size=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) if p.exists() else dict(size=0,sha256=hashlib.sha256(b'').hexdigest(),missing=True)))
''')


def inventory():
    return remote(guard()+'''
rows={}
for p in stage.iterdir():
 assert p.is_file() and not p.is_symlink()
 rows[p.name]=dict(size=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
print(json.dumps(rows))
''')


def verify_prefix(data, row):
    offset=row['size']
    assert 0<=offset<=len(data) and digest(data[:offset])==row['sha256'], 'Remote bytes differ'
    return offset


def append_code(name, offset, prefix_sha, payload):
    assert Path(name).name == name and offset >= 0
    return guard()+f'''
p=stage/{name!r};assert not p.is_symlink()
data=sys.stdin.buffer.read({len(payload)+1});assert len(data)=={len(payload)} and hashlib.sha256(data).hexdigest()=={digest(payload)!r}
flags=os.O_RDWR|os.O_NOFOLLOW
if not p.exists():
 assert {offset}==0
 flags|=os.O_CREAT|os.O_EXCL
fd=os.open(p,flags,0o600)
with os.fdopen(fd,'r+b') as f:
 fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert os.fstat(f.fileno()).st_size=={offset}
 assert hashlib.sha256(f.read()).hexdigest()=={prefix_sha!r}
 f.seek(0,os.SEEK_END);assert f.tell()=={offset}
 assert f.write(data)==len(data);f.flush();os.fsync(f.fileno())
 print(json.dumps(dict(size=f.tell(),appended=len(data))))
fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
'''


def main():
    if not __debug__: raise RuntimeError('Assertions must remain enabled')
    manifest=json.loads((PACKAGE/'manifest.json').read_bytes())
    assert digest((PACKAGE/'manifest.json').read_bytes())==PIN
    expected=dict(manifest['files'], **{'manifest.json':PIN})
    assert set(expected)=={p.name for p in PACKAGE.iterdir()}
    # Validate the entire immutable local source before remote append operations.
    for name,sha in expected.items():
        p=PACKAGE/name;assert p.is_file() and not p.is_symlink() and digest(p.read_bytes())==sha
    before_inventory=inventory()
    assert set(before_inventory)<=set(expected), 'Unexpected stage files; review required'
    receipt=[]
    for name in sorted(expected):
        if name=='zone': continue  # Separate authenticated binary transport; never full upload here.
        source=PACKAGE/name;data=source.read_bytes()
        before=before_inventory.get(name,dict(size=0,sha256=digest(b'')))
        offset=verify_prefix(data,before)
        start=offset
        while offset<len(data):
            block=data[offset:offset+CHUNK]
            result=remote(append_code(name,offset,digest(data[:offset]),block),block)
            assert result==dict(size=offset+len(block),appended=len(block))
            offset+=len(block)
        receipt.append(dict(name=name,previous_size=start,size=len(data),sha256=expected[name],appended=len(data)-start))
    final_inventory=inventory()
    assert set(final_inventory)<=set(expected)
    for row in receipt:
        assert final_inventory[row['name']]==dict(size=row['size'],sha256=row['sha256'])
    result=dict(status='PASS',manifest_sha256=PIN,files=receipt,excluded=['zone'],
                completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                scope='Transport only; prepare not started; no runtime or fixture changes')
    target=ROOT/'artifacts/stat-rounding-20261205/production-v7-resumed-transport.json'
    with target.open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result))


if __name__=='__main__': main()
