"""Complete read-only checks after v1 recovery's transient startup failure."""
import json,sys,gzip,subprocess,datetime
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
stage=ROOT/'artifacts/stat-rounding-20261205/release-local-v1'
sys.path.insert(0,str(stage))
import release
from runtime import Runtime
from content import Policy,sha

def main():
 m=release.manifest();rt=Runtime(stage,m,release.save)
 assert m['environment']=='local'
 assert not (stage/'recovery-verified-closed.json').exists()
 assert not (stage/'opening.json').exists() and not (stage/'deployed.json').exists()
 assert (stage/'recovery-started.json').exists() and (stage/'held.json').exists()
 prepared=json.loads((stage/'prepared.json').read_bytes())
 assert prepared['manifest']==sha(stage/'manifest.json')
 backup=json.loads((stage/'recovery-backup.json').read_bytes());path=Path(backup['path'])
 assert backup['gzip_integrity'] and sha(path)==backup['sha256']
 # The lost in-memory market baseline is recovered from this exact stopped backup,
 # never by copying any data back into the running database.
 with gzip.open(path,'rt') as f:
  next(s for s in f if s.strip()=='INSERT INTO `nightcap_market_state` VALUES')
  row=next(f).strip()
 assert row=="(1,1,58,0,4,2.500000,'2026-12-05 13:40:37');"
 before=['1','1','58','0','4','2.500000','2026-12-05 13:40:37']
 with rt.locks():
  rt.assert_closed()
  current=release.verify(rt,Policy(stage/'preimages.json.gz'),'before',prepared,closed=True)
  assert current['started']=='2026-12-05T14:30:47.465471807Z'
  assert rt.saved()==json.loads((stage/'recovery-expected-boot-state.json').read_bytes())
  state=rt.state();assert state['State']['StartedAt']==current['started']
  world=json.loads(subprocess.check_output(['docker','exec','-i',state['Id'],'python3','-'],input=(HERE/'world_boot_time.py').read_bytes(),timeout=30))
  assert world['sha256']==m['baseline']['binaries']['world']
  elapsed=(datetime.datetime.fromisoformat(world['started'].replace('Z','+00:00'))-datetime.datetime.fromisoformat(current['started'].replace('Z','+00:00'))).total_seconds()
  assert 0<=elapsed<=600,'Native world start outside this boot window'
  market=rt.verify_market(before,world['started'])
  release.save('recovery-verified-closed.json',dict(image=m['baseline']['image'],market=market,started=current['started'],world=world,completion='independent verification after transient startup failure',backup_sha256=backup['sha256']))
  print('PASS: restored item/cache/contracts, saved state, market and locked runtime')

if __name__=='__main__':main()
