"""Create new v2 orchestration scripts without changing the retained v1 attempt."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
for name in ('run_local','activate_local','verify_local','stage_production','prepare_status','activate_production'):
 source=(HERE/(name+'.py')).read_text()
 source=source.replace('-v1','-v2')
 source=source.replace('production-prepare-job.json','production-paired-prepare-job.json')
 source=source.replace('production-prepare-status.json','production-paired-prepare-status.json')
 source=source.replace('activation-job.json','paired-activation-job.json')
 source=source.replace('activation-status.json','paired-activation-status.json')
 with (HERE/(name+'_v2.py')).open('x',encoding='utf8') as out:out.write(source)
print('Created separate v2 orchestration scripts for review; no runtime actions')
