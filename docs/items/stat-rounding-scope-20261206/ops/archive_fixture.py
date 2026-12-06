"""Reversible compression of three CLOSED public-only rehearsal databases.

Never targets live PEQ, backups, caches, dumps or logs. Retire is separate and
only removes duplicate bytes after authenticated tar and real restoration tests.
"""
import argparse
import errno
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tarfile

BASE=Path('/mnt/archive/item-stat-rounding-20261205')
ROOTS={v:BASE/f'runtime-v{v}'/f'rehearsal-release-production-v{v}'/'database' for v in ('1','4','7')}
ARCHIVE=Path('/mnt/archive/item-stat-rounding-scope-20261206/retained-fixture-databases-v1')

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def save(path,value):
    with path.open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def meta(path):
    s=path.lstat();directory=stat.S_ISDIR(s.st_mode)
    assert directory or (stat.S_ISREG(s.st_mode) and s.st_nlink==1),str(path)
    return dict(directory=directory,size=0 if directory else s.st_size,
        mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,mtime_ns=s.st_mtime_ns,
        xattrs={n:os.getxattr(path,n).hex() for n in sorted(os.listxattr(path))},
        sha256=None if directory else sha(path))

def inventory(root):
    assert root.resolve()==root and root.is_dir() and not root.is_symlink()
    return {str(p.relative_to(root)):meta(p) for p in [root,*sorted(root.rglob('*'))]}

def restore_metadata(path,value):
    os.chown(path,value['uid'],value['gid']);os.chmod(path,value['mode'])
    for name in os.listxattr(path):
        if name not in value['xattrs']:os.removexattr(path,name)
    for name,raw in value['xattrs'].items():os.setxattr(path,name,bytes.fromhex(raw))
    os.utime(path,ns=(path.stat().st_atime_ns,value['mtime_ns']))

def overlaps(path,root):return path==root or path in root.parents or root in path.parents

def guard(roots=ROOTS):
    assert os.name=='posix' and os.geteuid()==0
    assert Path('/mnt/archive').is_mount() and ARCHIVE.resolve()==ARCHIVE
    assert all(p.resolve()==p and p.is_relative_to(BASE) and p.name=='database' for p in roots.values())
    ids=subprocess.check_output(['docker','ps','-aq'],text=True).split()
    mounts=[m['Source'] for c in json.loads(subprocess.check_output(['docker','inspect',*ids],text=True)) for m in c['Mounts']] if ids else []
    for mount in mounts:
        assert not any(overlaps(Path(mount),p) for p in roots.values()),'Docker mount overlaps fixture'
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            raw=(proc/'cmdline').read_bytes()
            assert not any(str(p).encode() in raw for p in roots.values()),'Running command references fixture'
            for entry in [proc/'cwd',proc/'exe',*(proc/'fd').iterdir()]:
                try:target=Path(os.readlink(entry).removesuffix(' (deleted)'))
                except OSError as e:
                    if e.errno in (errno.ENOENT,errno.ESRCH):continue
                    raise
                assert not any(target==p or p in target.parents for p in roots.values()),'Open fixture path'
            for line in (proc/'maps').read_text().splitlines():
                parts=line.split(None,5)
                if len(parts)==6 and parts[5].startswith('/'):
                    target=Path(parts[5].removesuffix(' (deleted)'))
                    assert not any(target==p or p in target.parents for p in roots.values()),'Mapped fixture path'
        except OSError as e:
            if e.errno not in (errno.ENOENT,errno.ESRCH):raise

def provenance(version,root):
    receipt=BASE/f'release-production-v{version}'/'rehearsal.json'
    value=json.loads(receipt.read_bytes());assert Path(value['work'])==root.parent
    public=set(value['public_tables']);empty=set(value['schema_only'])
    assert public and empty and not public&empty
    forbidden={'inventory','character_data','character_alternate_abilities','account','sharedbank','guild_bank'}
    assert not public&forbidden and not any(n.startswith('character_') for n in public)
    dump=root.parent/'public-content.sql.gz';inserts=set()
    with gzip.open(dump,'rt',encoding='utf8') as f:
        for line in f:
            found=re.match(r'INSERT INTO `([^`]+)`',line)
            if found:inserts.add(found[1])
    assert inserts<=public and not inserts&empty,'Nonpublic data INSERT in fixture dump'
    return dict(receipt_sha256=sha(receipt),dump_sha256=sha(dump),public_tables=sorted(public),schema_only=sorted(empty))

def references():
    manifest=Path('/mnt/archive/item-stat-rounding-scope-20261206/release-production-v1/manifest.json')
    current=json.loads(manifest.read_bytes());pins={str(manifest):sha(manifest)}
    sources={Path(name):pin for name,pin in current['helpers'].items()}
    sources.update({manifest.parent/name:pin for name,pin in current['files'].items() if name.endswith('.py')})
    for path,pin in sources.items():
        assert not any(path==root or root in path.parents for root in ROOTS.values()),'Helper inside fixture data'
        raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==pin,'Current helper drift'
        assert not any(str(root).encode() in raw for root in ROOTS.values()),'Active helper references archived database'
        pins[str(path)]=pin
    return pins

def plan():
    guard();trees={v:inventory(root) for v,root in ROOTS.items()}
    return dict(kind='closed-public-fixture-compression',roots={v:str(p) for v,p in ROOTS.items()},
        trees=trees,provenance={v:provenance(v,p) for v,p in ROOTS.items()},references=references())

def member_name(version,relative):return version if relative=='.' else version+'/'+relative

def archive_members(archive,plan):
    expected={member_name(v,rel):(v,rel,m) for v,tree in plan['trees'].items() for rel,m in tree.items()}
    seen=set()
    for member in archive:
        name=member.name
        assert name in expected and name not in seen,'Unexpected/duplicate archive member'
        assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
        v,rel,m=expected[name]
        assert member.isdir() if m['directory'] else member.isfile()
        assert member.size==m['size'] and member.mode==m['mode'] and member.uid==m['uid'] and member.gid==m['gid']
        seen.add(name);yield member,v,rel,m
    assert seen==set(expected),'Incomplete archive'

def roundtrip(tarpath,plan,scratch):
    assert not scratch.exists();scratch.mkdir(mode=0o700)
    completed=0
    try:
        with tarfile.open(tarpath,'r:gz') as archive:
            for member,v,rel,m in archive_members(archive,plan):
                path=scratch/'member'
                if m['directory']:path.mkdir()
                else:
                    with archive.extractfile(member) as source,path.open('xb') as target:
                        shutil.copyfileobj(source,target,1024*1024);target.flush();os.fsync(target.fileno())
                restore_metadata(path,m);assert meta(path)==m,'Restoration mismatch: '+member.name
                if m['directory']:path.rmdir()
                else:path.unlink()  # Exact verified scratch duplicate; archived bytes remain.
                completed+=1
    finally:
        if not list(scratch.iterdir()):scratch.rmdir()
    return completed

def compress(expected):
    value=plan();assert digest(value)==expected and not ARCHIVE.exists()
    ARCHIVE.mkdir(mode=0o700,parents=True)
    save(ARCHIVE/'plan.json',value)
    save(ARCHIVE/'compression-started.json',{'plan_sha256':expected})
    tarpath=ARCHIVE/'databases.tar.gz'
    with tarfile.open(tarpath,'x:gz',compresslevel=3,format=tarfile.PAX_FORMAT) as archive:
        for v,tree in value['trees'].items():
            for relative,m in tree.items():
                path=ROOTS[v]/relative;assert meta(path)==m
                archive.add(path,arcname=member_name(v,relative),recursive=False)
    with tarpath.open('rb') as f:os.fsync(f.fileno())
    pin=sha(tarpath);count=roundtrip(tarpath,value,ARCHIVE/'roundtrip')
    assert sha(tarpath)==pin and plan()==value
    save(ARCHIVE/'compressed-verified.json',dict(status='PASS',plan_sha256=expected,archive_sha256=pin,restored_members=count,archive_bytes=tarpath.stat().st_size))

def retire(expected):
    value=json.loads((ARCHIVE/'plan.json').read_bytes());ready=json.loads((ARCHIVE/'compressed-verified.json').read_bytes())
    assert digest(value)==expected==ready['plan_sha256'] and ready['status']=='PASS'
    assert sha(ARCHIVE/'databases.tar.gz')==ready['archive_sha256']
    assert not (ARCHIVE/'retire-started.json').exists() and plan()==value
    save(ARCHIVE/'retire-started.json',dict(plan_sha256=expected,archive_sha256=ready['archive_sha256']))
    for v,tree in value['trees'].items():
        guard();root=ROOTS[v];assert inventory(root)==tree
        assert sha(ARCHIVE/'databases.tar.gz')==ready['archive_sha256']
        for relative,m in tree.items():
            if m['directory']:continue
            path=root/relative
            assert path.resolve().is_relative_to(root) and meta(path)==m
            path.unlink()  # Only the authenticated duplicate of roundtrip-verified archived bytes.
        for relative,m in sorted(tree.items(),key=lambda x:len(Path(x[0]).parts),reverse=True):
            if m['directory']:(root/relative).rmdir()  # Refuses any unknown extra files.
        fd=os.open(root.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    assert sha(ARCHIVE/'databases.tar.gz')==ready['archive_sha256']
    save(ARCHIVE/'retained.json',dict(status='RETAINED_COMPRESSED',plan_sha256=expected,archive_sha256=ready['archive_sha256'],roots=value['roots']))

def restore(expected):
    value=json.loads((ARCHIVE/'plan.json').read_bytes());ready=json.loads((ARCHIVE/'compressed-verified.json').read_bytes())
    assert digest(value)==expected==ready['plan_sha256'] and sha(ARCHIVE/'databases.tar.gz')==ready['archive_sha256']
    assert all(not p.exists() for p in ROOTS.values());guard()
    save(ARCHIVE/'restore-started.json',{'plan_sha256':expected})
    with tarfile.open(ARCHIVE/'databases.tar.gz','r:gz') as archive:
        for member,v,relative,m in archive_members(archive,value):
            path=ROOTS[v]/relative;assert path.resolve().is_relative_to(ROOTS[v])
            if m['directory']:path.mkdir(mode=0o700)
            else:
                with archive.extractfile(member) as src,path.open('xb') as dst:
                    shutil.copyfileobj(src,dst,1024*1024);dst.flush();os.fsync(dst.fileno())
                restore_metadata(path,m);assert meta(path)==m
    for v,tree in value['trees'].items():
        for relative,m in sorted(tree.items(),key=lambda x:len(Path(x[0]).parts),reverse=True):
            if m['directory']:restore_metadata(ROOTS[v]/relative,m)
        assert inventory(ROOTS[v])==tree
    save(ARCHIVE/'restored.json',{'status':'PASS','plan_sha256':expected})

def main():
    import fcntl
    p=argparse.ArgumentParser();p.add_argument('action',choices=('inspect','compress','retire','restore'));p.add_argument('--plan-sha256');a=p.parse_args()
    with Path('/opt/nightcap/deploy/production/.deployment.lock').open('a') as deployment,Path('/var/lock/nightcap-gm.lock').open('a') as gm:
        for f in (deployment,gm):fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if a.action=='inspect':
            value=plan();print(json.dumps(dict(status='READ_ONLY',plan_sha256=digest(value),roots=value['roots'],logical_bytes=sum(m['size'] for t in value['trees'].values() for m in t.values()))))
        else:
            assert re.fullmatch('[0-9a-f]{64}',a.plan_sha256 or '')
            {'compress':compress,'retire':retire,'restore':restore}[a.action](a.plan_sha256)

if __name__=='__main__':main()
