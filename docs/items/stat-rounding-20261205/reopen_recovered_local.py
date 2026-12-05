"""One-shot reopening of verified v1 inverse recovery; no item/player writes."""
import copy,json,sys,hashlib,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
stage=ROOT/'artifacts/stat-rounding-20261205/release-local-v1'
sys.path.insert(0,str(stage))
import release
from runtime import Runtime
from content import Policy

def main():
 m=release.manifest();rt=Runtime(stage,m,release.save)
 assert m['environment']=='local'
 assert json.loads((stage/'held.json').read_bytes())==dict(stop_attempted=True,opening_attempted=False)
 assert not (stage/'opening.json').exists() and not (stage/'deployed.json').exists()
 assert not (stage/'recovery-reopen-request.json').exists()
 receipt=json.loads((stage/'recovery-verified-closed.json').read_bytes())
 assert json.loads((HERE/'held-state-check.json').read_bytes())['result']=='PASS'
 prepared=json.loads((stage/'prepared.json').read_bytes());policy=Policy(stage/'preimages.json.gz')
 assert prepared['manifest']==hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()
 expected=json.loads((stage/'recovery-expected-boot-state.json').read_bytes())
 with rt.locks():
  rt.assert_closed()
  current=release.verify(rt,policy,'before',prepared,closed=True)
  assert receipt['image']==m['baseline']['image']
  def world_identity():
   return json.loads(subprocess.check_output(['docker','exec','-i',rt.state()['Id'],'python3','-'],input=(HERE/'world_boot_time.py').read_bytes(),timeout=30))
  assert world_identity()==receipt['world'],'Recovered native world generation changed'
  assert rt.saved()==expected
  release.save('recovery-reopen-request.json',dict(image=m['baseline']['image'],started=current['started']))
  try:
   rt.restore_boot(json.loads((stage/'recovery-locked-boot.json').read_bytes()))
   rt.assert_closed();rt.assert_config(prepared['baseline'])
   assert rt.saved()==expected
   rt.open_admission()
   # Controlled stop/start resets Docker's historical restart counter to zero.
   expected_prepared=copy.deepcopy(prepared);expected_prepared['baseline']['restarts']=0
   final=release.verify(rt,policy,'before',expected_prepared)
   assert final['started']==current['started']
   assert world_identity()==receipt['world']
   rt.assert_open()
   result=dict(result='PASS',image=m['baseline']['image'],workers=12,admission_open=True,item_state='before',player_snapshots_restored=False)
   release.save('recovery-reopened.json',result)
   (HERE/'local-recovered.json').write_text(json.dumps(result,indent=2)+'\n')
   print(json.dumps(result))
  except BaseException:
   rt.hold(False)
   raise

if __name__=='__main__':main()
