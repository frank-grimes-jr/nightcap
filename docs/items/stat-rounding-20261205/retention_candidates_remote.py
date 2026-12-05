"""Explicit old-candidate retention. inspect is read-only; copy/switch need a pin."""
import errno
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

NAMES = (
    'classic-focus-coverage-20261120-candidate',
    'classic-focus-coverage-20261120-correction-candidate',
    'classic-equipment-paths-20261121-candidate-v4',
    'classic-defense-coverage-20261121-candidate',
    'classic-equipment-paths-20261121-v1',
    'classic-focus-coverage-20261120-v2',
)
RELEASES = Path('/opt/nightcap/releases')
MOUNT = Path('/mnt/archive')
BASE = MOUNT/'item-stat-rounding-20261205'
ARCHIVE = BASE/'retained-old-candidates'
REFERENCES = (BASE/'capture-support-v2/baseline.json', BASE/'release-production-v4/manifest.json')
MARGIN = 128*1024**2


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def syncdir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)


def save(path, value):
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
    syncdir(path.parent)


def metadata(path):
    info = path.lstat()
    directory = stat.S_ISDIR(info.st_mode)
    assert directory or stat.S_ISREG(info.st_mode), 'Symlink/special file refused: '+str(path)
    assert directory or info.st_nlink == 1, 'Hard-linked file refused: '+str(path)
    return dict(directory=directory, mode=stat.S_IMODE(info.st_mode), uid=info.st_uid,
                gid=info.st_gid, mtime_ns=info.st_mtime_ns,
                size=0 if directory else info.st_size,
                sha256=None if directory else sha(path),
                xattrs={name:os.getxattr(path,name).hex() for name in sorted(os.listxattr(path))})


def inventory(root):
    assert root.is_dir() and not root.is_symlink()
    return {str(path.relative_to(root)):metadata(path) for path in [root,*sorted(root.rglob('*'))]}


def within(path, root):
    return path == root or root in path.parents


def strings(value):
    if isinstance(value, str): yield value
    elif isinstance(value, dict):
        for key,item in value.items():
            yield from strings(key); yield from strings(item)
    elif isinstance(value, list):
        for item in value: yield from strings(item)


def watched():
    return [p for name in NAMES for p in
            (RELEASES/name, ARCHIVE/name, RELEASES/(name+'.rounding-retained-20261205'))]


def inspect_references():
    pins = {}
    for path in REFERENCES:
        raw = path.read_bytes()
        for value in strings(json.loads(raw)):
            assert not any(str(target) in value for target in watched()), 'Release/helper reference: '+str(path)
        pins[str(path)] = hashlib.sha256(raw).hexdigest()
    return pins


def check_mounts(containers):
    for container in containers:
        for mount in container.get('Mounts', []):
            source = mount.get('Source', '')
            if not source: continue
            path = Path(source)
            for target in watched():
                assert not (within(path,target) or within(target,path)), 'Docker mount overlaps retained candidate'


def check_command(raw):
    assert not any(str(path).encode() in raw for path in watched()), 'Candidate referenced by running command'


def check_link(target):
    path = Path(target.removesuffix(' (deleted)'))
    assert not any(within(path,root) for root in watched()), 'Candidate open as fd/cwd/exe/map'


def disappeared(error):
    if error.errno not in (errno.ENOENT,errno.ESRCH): raise error


def guards():
    assert MOUNT.is_mount() and MOUNT.resolve() == MOUNT
    assert RELEASES.resolve() == RELEASES and BASE.resolve() == BASE
    assert ARCHIVE.resolve() == ARCHIVE and within(ARCHIVE,MOUNT)
    pins = inspect_references()
    ids = subprocess.check_output(['docker','ps','-aq'],text=True).split()
    if ids:
        check_mounts(json.loads(subprocess.check_output(['docker','inspect',*ids],text=True)))
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            check_command((proc/'cmdline').read_bytes())
            for entry in [proc/'cwd',proc/'exe',*(proc/'fd').iterdir()]:
                try: check_link(os.readlink(entry))
                except OSError as error: disappeared(error)
            # mmap can outlive an open descriptor; preserve that protection too.
            for line in (proc/'maps').read_text().splitlines():
                parts=line.split(None,5)
                if len(parts)==6 and parts[5].startswith('/'): check_link(parts[5])
        except OSError as error: disappeared(error)
    return pins


def plan():
    references = guards()
    trees = {}
    for name in NAMES:
        source = RELEASES/name
        assert source.resolve() == source and not source.is_symlink()
        assert not os.path.lexists(source.with_name(name+'.rounding-retained-20261205'))
        trees[name] = inventory(source)
    value = dict(references=references,trees=trees)
    size = sum(meta['size'] for tree in trees.values() for meta in tree.values())
    assert shutil.disk_usage(MOUNT).free >= size+MARGIN, 'Archive headroom insufficient'
    return value, size


def restore_metadata(destination, tree):
    # Children first: restoring directory mtimes must be the final operation.
    for rel,meta in sorted(tree.items(),key=lambda item:len(Path(item[0]).parts),reverse=True):
        path=destination/rel
        os.chown(path,meta['uid'],meta['gid']); os.chmod(path,meta['mode'])
        for name in os.listxattr(path):
            if name not in meta['xattrs']: os.removexattr(path,name)
        for name,value in meta['xattrs'].items(): os.setxattr(path,name,bytes.fromhex(value))
        os.utime(path,ns=(path.stat().st_atime_ns,meta['mtime_ns']))
        if meta['directory']: syncdir(path)
        else:
            with path.open('rb') as stream: os.fsync(stream.fileno())


def switch_one(name, tree):
    source=RELEASES/name; destination=ARCHIVE/name
    retired=source.with_name(name+'.rounding-retained-20261205')
    guards()
    assert not os.path.lexists(retired) and inventory(source)==tree==inventory(destination)
    source.rename(retired); syncdir(RELEASES)
    try:
        source.symlink_to(destination,target_is_directory=True); syncdir(RELEASES)
    except BaseException:
        if not os.path.lexists(source): retired.rename(source); syncdir(RELEASES)
        raise
    assert source.is_symlink() and source.resolve()==destination and inventory(destination)==tree
    assert inventory(retired)==tree
    guards()
    # Only the individually reverified duplicate is deleted. Unknown extra files
    # or drift abort cleanup; the canonical path already resolves to the archive.
    for rel,meta in tree.items():
        if meta['directory']: continue
        duplicate=retired/rel
        assert duplicate.resolve().is_relative_to(retired) and metadata(duplicate)==meta
        assert metadata(destination/rel)==meta
        duplicate.unlink()
    for rel,meta in sorted(tree.items(),key=lambda item:len(Path(item[0]).parts),reverse=True):
        if meta['directory']: (retired/rel).rmdir()
    syncdir(RELEASES)
    assert not retired.exists() and inventory(destination)==tree
    save(ARCHIVE/(name+'.retained.json'),dict(source=str(source),destination=str(destination),inventory_sha256=digest(tree)))


def main(action, expected=None):
    assert action in ('inspect','copy','switch')
    os.umask(0o077)
    if action in ('inspect','copy'):
        value,size=plan(); pin=digest(value)
        result=dict(result='READ ONLY VERIFIED',plan_sha256=pin,bytes=size,
                    sources=list(NAMES),root_free=shutil.disk_usage(RELEASES).free,
                    archive_free=shutil.disk_usage(MOUNT).free)
        result['source_sizes']={name:sum(meta['size'] for meta in tree.values()) for name,tree in value['trees'].items()}
        if action=='copy':
            assert expected == pin, 'Inspected source/reference drift'
            assert not os.path.lexists(ARCHIVE), 'Existing retention stage; inspect, never replay'
            ARCHIVE.mkdir(mode=0o700); syncdir(BASE)
            save(ARCHIVE/'copy-started.json',dict(plan_sha256=pin))
            for name,tree in value['trees'].items():
                destination=ARCHIVE/name
                shutil.copytree(RELEASES/name,destination,copy_function=shutil.copy2)
                restore_metadata(destination,tree)
                assert inventory(destination)==tree==inventory(RELEASES/name)
            assert plan()[0]==value
            save(ARCHIVE/'inventory.json',value)
            result['result']='COPY VERIFIED'; save(ARCHIVE/'copied.json',result)
        print(json.dumps(result)); return
    value=json.loads((ARCHIVE/'inventory.json').read_bytes()); pin=digest(value)
    assert expected==pin==json.loads((ARCHIVE/'copied.json').read_bytes())['plan_sha256']
    assert not (ARCHIVE/'switch-started.json').exists(), 'Existing switch intent; inspect, never replay'
    assert plan()[0]==value
    for name,tree in value['trees'].items(): assert inventory(ARCHIVE/name)==tree
    save(ARCHIVE/'switch-started.json',dict(plan_sha256=pin))
    for name,tree in value['trees'].items(): switch_one(name,tree)
    result=dict(result='RETAINED',plan_sha256=pin,sources=list(NAMES),
                root_free=shutil.disk_usage(RELEASES).free,archive_free=shutil.disk_usage(MOUNT).free)
    save(ARCHIVE/'result.json',result); print(json.dumps(result))


if __name__=='__main__': main(*sys.argv[1:])
