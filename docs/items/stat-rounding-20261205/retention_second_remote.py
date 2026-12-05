"""Byte-verified retention relocation for one explicitly reviewed old release."""
import hashlib,json,os,shutil,stat,subprocess,sys
from pathlib import Path
SOURCE=Path('/opt/nightcap/releases/sympathetic-clicks-20261113-v1')
ARCHIVE=Path('/mnt/archive/item-stat-rounding-20261205/retained-sympathetic')
DEST=ARCHIVE/SOURCE.name
RETIRED=SOURCE.with_name(SOURCE.name+'.rounding-retained-20261205')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inventory(root):
 result={}
 for p in [root,*sorted(root.rglob('*'))]:
  s=p.lstat();assert not p.is_symlink() and (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode))
  result[str(p.relative_to(root))]=dict(mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,directory=p.is_dir(),size=s.st_size if p.is_file() else 0,sha256=sha(p) if p.is_file() else None)
 return result

def guards():
 assert Path('/mnt/archive').is_mount() and SOURCE.parent.resolve()==Path('/opt/nightcap/releases')
 assert DEST.resolve().is_relative_to(Path('/mnt/archive').resolve())
 cap=json.loads(Path('/mnt/archive/item-stat-rounding-20261205/capture-support-v2/baseline.json').read_bytes())
 assert not any(Path(p).is_relative_to(SOURCE) for p in cap['helpers'])
 ids=subprocess.check_output(['docker','ps','-q'],text=True).split()
 for ident in ids:
  d=json.loads(subprocess.check_output(['docker','inspect',ident]))[0]
  assert not any(str(m.get('Source','')).startswith(str(SOURCE)) for m in d['Mounts'])
 for proc in Path('/proc').glob('[0-9]*'):
  for fd in (proc/'fd').glob('*'):
   try:target=os.readlink(fd)
   except OSError:continue
   assert not target.startswith(str(SOURCE)), 'Old release still open by a process'

def syncdir(path):
 fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)

def main(action):
 os.umask(0o077);guards()
 if action=='copy':
  assert SOURCE.is_dir() and not SOURCE.is_symlink() and not DEST.exists() and not RETIRED.exists()
  ARCHIVE.mkdir(parents=True,exist_ok=True);before=inventory(SOURCE)
  shutil.copytree(SOURCE,DEST,copy_function=shutil.copy2)
  for rel,meta in before.items():
   p=DEST/rel;os.chown(p,meta['uid'],meta['gid']);os.chmod(p,meta['mode'])
   if not meta['directory']:
    with p.open('rb') as f:os.fsync(f.fileno())
  assert inventory(DEST)==before==inventory(SOURCE)
  for rel,meta in before.items():
   if meta['directory']:syncdir(DEST/rel)
  with (ARCHIVE/'inventory.json').open('x') as f:
   f.write(json.dumps(before,indent=2)+'\n');f.flush();os.fsync(f.fileno())
  syncdir(ARCHIVE)
  print(json.dumps(dict(result='COPY VERIFIED',source=str(SOURCE),destination=str(DEST),entries=len(before),bytes=sum(m['size'] for m in before.values()),inventory_sha256=sha(ARCHIVE/'inventory.json'))))
 elif action=='switch':
  before=json.loads((ARCHIVE/'inventory.json').read_bytes())
  assert not SOURCE.is_symlink() and not RETIRED.exists() and inventory(SOURCE)==before==inventory(DEST)
  for rel,meta in before.items():
   if meta['directory']:syncdir(DEST/rel)
  with (ARCHIVE/'inventory.json').open('rb') as f:os.fsync(f.fileno())
  syncdir(ARCHIVE)
  SOURCE.rename(RETIRED)
  try:SOURCE.symlink_to(DEST,target_is_directory=True);syncdir(SOURCE.parent)
  except BaseException:
   if not SOURCE.exists():RETIRED.rename(SOURCE)
   raise
  assert SOURCE.resolve()==DEST.resolve() and inventory(SOURCE.resolve())==before and inventory(RETIRED)==before
  # Remove only individually authenticated duplicate files after original paths
  # resolve to the verified retained tree; no recursive delete or wildcard.
  for rel,meta in before.items():
   if meta['directory']:continue
   p=RETIRED/rel;assert p.resolve().is_relative_to(RETIRED.resolve()) and sha(p)==meta['sha256'];p.unlink()
  for rel,meta in sorted(before.items(),key=lambda kv:len(Path(kv[0]).parts),reverse=True):
   if meta['directory']:(RETIRED/rel).rmdir()
  assert not RETIRED.exists() and inventory(SOURCE.resolve())==before
  result=dict(result='RETAINED',source=str(SOURCE),destination=str(DEST),inventory_sha256=sha(ARCHIVE/'inventory.json'),root_free=shutil.disk_usage(SOURCE.parent).free)
  (ARCHIVE/'result.json').write_text(json.dumps(result,indent=2)+'\n');syncdir(ARCHIVE);print(json.dumps(result))
 else:raise ValueError(action)
if __name__=='__main__':main(sys.argv[1])

