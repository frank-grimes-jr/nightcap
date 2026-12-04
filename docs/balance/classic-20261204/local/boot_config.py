"""Root-only atomic config edits preserving the runtime reader's metadata."""
import hashlib,json,os,stat,sys
from pathlib import Path

def sha(raw):return hashlib.sha256(raw).hexdigest()
def metadata(path):
    s=path.stat();return dict(uid=s.st_uid,gid=s.st_gid,mode=stat.S_IMODE(s.st_mode))
def write(path,raw,meta):
    with path.open('xb') as f:
        os.fchmod(f.fileno(),0o600)
        f.write(raw);f.flush()
        os.fchown(f.fileno(),meta['uid'],meta['gid']);os.fchmod(f.fileno(),meta['mode'])
        os.fsync(f.fileno())
def replace(source,target):
    os.replace(source,target)
    fd=os.open(target.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
def apply(action,path,value):
    assert os.geteuid()==0
    assert path.is_file() and not path.is_symlink()
    backup=path.with_name('.classic-balance-original-config')
    if action=='lock':
        raw=path.read_bytes();assert sha(raw)==value
        original=metadata(path);assert original['mode'] & 0o444
        assert not backup.exists()
        write(backup,raw,dict(uid=0,gid=0,mode=0o600))
        data=json.loads(raw);data['server']['world']['locked']='true'
        locked=(json.dumps(data,indent=2)+'\n').encode()
        temporary=path.with_name('.classic-balance-locked-config')
        write(temporary,locked,original);replace(temporary,path)
        assert metadata(path)==original
        return dict(before=sha(raw),locked=sha(locked),metadata=original)
    receipt=json.loads(value)
    assert metadata(backup)==dict(uid=0,gid=0,mode=0o600)
    assert sha(backup.read_bytes())==receipt['before']
    assert sha(path.read_bytes())==receipt['locked'] and metadata(path)==receipt['metadata']
    assert json.loads(path.read_bytes())['server']['world']['locked']=='true'
    if action=='restore':
        temporary=path.with_name('.classic-balance-restored-config')
        write(temporary,backup.read_bytes(),receipt['metadata']);replace(temporary,path)
        assert sha(path.read_bytes())==receipt['before'] and metadata(path)==receipt['metadata']
        backup.unlink()
    else:assert action=='verify'
    return dict(verified=True)

if __name__=='__main__':
    print(json.dumps(apply(sys.argv[1],Path('/srv/nightcap/eqemu_config.json'),sys.argv[2])))
