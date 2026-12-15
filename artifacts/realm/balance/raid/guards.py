from setup import *
s=(a/'tuned/guards.py').read_text().replace('guardtests','raidguards').replace("('locked','mend')","('locked','classic','mend')")
s=s[:s.index('for k in [')]+"""for k in ['classic','locked']:
 a=case(k,'triage')['encounter']
 b=case(k,'raidprobe')['encounter']
 for key in ['trace','result','elapsed_ms','player_ledger','attempts','discs']:assert a[key]==b[key],(k,key)
 print(k,'unchanged',flush=True)
"""
put(b,t+'/raidguards.py',s.encode())
print(go('sh','-c','python3 raidguards.py >raidguards.log 2>&1;tail -4 raidguards.log').decode())
