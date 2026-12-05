"""Verify Docker manual restart-counter behavior in an isolated disposable probe."""
import subprocess,json,time,uuid
from pathlib import Path
name='nightcap-rounding-counter-'+uuid.uuid4().hex[:8]
def run(*args):return subprocess.check_output(['docker',*args])
ident=run('run','-d','--pull','never','--name',name,'--network','none','--restart','on-failure:2','--entrypoint','sh','7f22313fc130','-c','if [ ! -f /tmp/rounding-once ]; then touch /tmp/rounding-once; exit 1; fi; sleep 120').decode().strip()
try:
 for _ in range(30):
  d=json.loads(run('inspect',ident))[0]
  if d['RestartCount']==1 and d['State']['Running']:break
  time.sleep(1)
 else:raise AssertionError('Probe did not reach one historic restart')
 run('stop','-t','2',ident);run('start',ident);after=json.loads(run('inspect',ident))[0]
 result=dict(result='PASS' if after['RestartCount']==0 else 'FAIL',before=1,after=after['RestartCount'],scope='isolated networkless probe only')
 Path(__file__).with_name('restart-counter-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));assert result['result']=='PASS'
finally:
 d=json.loads(run('inspect',ident))[0];assert d['Id']==ident and d['Name']=='/'+name;run('rm','-f',ident)
