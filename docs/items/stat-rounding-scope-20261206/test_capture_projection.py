import copy,gzip,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import capture_projection as capture
from test_correction_sql import example,projected

def fixture():
 plan=example();runtime={'services':{'game':{'image':'fixture'}},'binaries':{},'caches':{}}
 rows=[dict(r['before'],id=r['id'],full_hash=r['before_hash']) for r in plan['items']]
 raw=gzip.compress(('\n'.join(json.dumps(r) for r in rows)+'\n').encode(),mtime=0)
 current=dict(before=runtime,after=copy.deepcopy(runtime),records=2,columns=plan['columns'],rows_sha256=capture.sha(raw))
 plan['summary']=dict(environment='local',current_sha256=capture.sha(raw),image='fixture')
 return plan,current,raw

class ProjectionCapture(unittest.TestCase):
 def test_current_and_plan_bindings(self):
  plan,current,raw=fixture();self.assertEqual(capture.validate_inputs('local',plan,current,raw),current['after'])
  mutations=[lambda p,c:p['summary'].update(environment='production'),lambda p,c:p['items'][0]['before'].update(hp=99),lambda p,c:p['items'][0].update(before_hash='c'*64),lambda p,c:c['after']['services']['game'].update(image='other'),lambda p,c:c.update(records=9),lambda p,c:c.update(rows_sha256='0'*64)]
  for mutate in mutations:
   p,c=copy.deepcopy(plan),copy.deepcopy(current);mutate(p,c)
   with self.assertRaises(ValueError):capture.validate_inputs('local',p,c,raw)
 def test_remote_bounded_read_only_probe(self):
  script=capture.production_code('SELECT 1;',{},b'# fixture');compile(script,'remote.py','exec')
  for text in ("'--kill-after=15s','900s'",'timeout=930','before==expected','after==before'):self.assertIn(text,script)
  for text in ("p['capture']","p['players']",'--force','character_alternate'):self.assertNotIn(text,script)
 def run_capture(self,drift=False):
  plan,current,raw=fixture()
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);source=root/'current';source.mkdir();out=root/'projection';planfile=root/'plan.json'
   planfile.write_text(json.dumps(plan));(source/'capture.json').write_text(json.dumps(current));(source/'items.jsonl.gz').write_bytes(raw)
   runtime=dict(before=current['before'],after={} if drift else current['after'])
   with patch.object(capture,'execute',return_value=(projected(plan),runtime)) as execute:
    if drift:
     with self.assertRaises(ValueError):capture.capture('local',planfile,source,out)
     self.assertFalse(out.exists());return
    capture.capture('local',planfile,source,out)
    with self.assertRaises(ValueError):capture.capture('local',planfile,source,out)
    self.assertEqual(execute.call_count,1)
   receipt=json.loads((out/'receipt.json').read_bytes());self.assertFalse(receipt['sql_applied'])
   for name,digest in receipt['files'].items():self.assertEqual(capture.sha((out/name).read_bytes()),digest)
   self.assertIn('READ ONLY',gzip.decompress((out/'projection.sql.gz').read_bytes()).decode())
   self.assertIn('COMMIT;',gzip.decompress((out/'forward.sql.gz').read_bytes()).decode())
 def test_bound_artifacts_and_no_replay(self):self.run_capture()
 def test_runtime_drift_no_output(self):self.run_capture(True)

if __name__=='__main__':unittest.main()
