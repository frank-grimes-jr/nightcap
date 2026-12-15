from setup import *
import time
o=a/'tuned'
s=(a/'sustain/assess.py').read_text()
for x in ['disc','int','sustain']:s=s.replace(x+'_runs','next_'+x)
s=s.replace('4499:630,4503:468','4499:580,4503:418').replace("open('sustain.csv'","open('tuned.csv'")
s=s.replace('  died=',"""  params=json.load(f.with_suffix('.in').open())
  assert params['builds'][0]['test_character_id']=={'next_disc':936800,'next_int':936500,'next_sustain':936700}[folder]+int(i)
  assert params['encounter']['npc_id']==int(k)
  died=""")
(o/'analyze.py').write_text(s)
put(b,t+'/analyze_tuned.py',s.encode())
for i in range(40):
 if go('sh','-c','wc -l <repairdisc.log;wc -l <mendqa.log').split()==[b'90',b'18']:break
 time.sleep(3)
print(go('sh','-c','python3 analyze_tuned.py >analysis.log 2>&1;head -4 analysis.log;tail -4 analysis.log').decode(),flush=True)
(o/'tuned.csv').write_bytes(go('cat','tuned.csv'))
(o/'native.tar.gz').write_bytes(go('sh','-ec','tar czf - next_*/*.in next_*/*.json guardtests/*.json guardtests/*.in mend_qa/*.json mend_qa/*.in analyze_tuned.py tuned.py tuned.log new*.py retryint.py repairdisc.py guards.py guards.log mendqa.py mendqa.log interrupt.cpp native_harness.cpp native_runtime.h'))
