from setup import *
o=a/'tuned'
s="""from pathlib import Path
for name,old,cpp in [('sustainrun','sustain','sustain'),('discrun','disc','discipline'),('inttest','int','interrupt')]:
 s=Path(name+'.py').read_text().replace(old+'_runs','next_'+old).replace('./'+cpp,'./tuned')
 if name=='inttest':s=s.replace('936800+i','936500+i')
 Path('new'+old+'.py').write_text(s)
 if name=='discrun':Path('smoke_t.py').write_text(s[:s.index('def batch')]+'''call('def',600,7,2,108517,1,9)
call('def',1640,12,2,108517,1,9)
import json
for p in Path('next_disc').glob('*.json'):
 e=json.load(p.open())['encounter'];print(e['discs'][:2],flush=True)
 assert e['discs'][0]['timer']==580
''')
"""
put(b,t+'/prep_s.py',s.encode())
print(go('sh','-ec','python3 prep_s.py;python3 smoke_t.py >smoke_t.log 2>&1;python3 newdisc.py >newdisc.log 2>&1 & D=$!;python3 newsustain.py >newsustain.log 2>&1 & S=$!;python3 newint.py >newint.log 2>&1; wait $D;wait $S;wc -l new*.log'))
