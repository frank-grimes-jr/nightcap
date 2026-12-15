from setup import *
import time
o=a/'sustain'
s=(o/'analyze.py').read_text(encoding='utf-8-sig').replace("'disc_runs']","'disc_runs','int_runs']").replace("  rows.append(row)",'''  row.update(heal_interrupts='',nuke_interrupts='',heal_interrupted_last5='',nuke_starts=sum(v['accepted'] and v['spell']==1640 for v in e['attempts']))
  if folder=='int_runs':
   if policy=='none':row['policy']='packet'
   recent=None; hi=[]; ni=[]
   for event in e['events']:
    if event.get('source')!=e['player_entity_id'] or event['ms']>ms:continue
    if event['type']=='begin_cast':recent=event
    elif event['type']=='interruption' and event['id']==439:
     if recent and 0<=event['ms']-recent['ms']<=recent['raw_cast_ms']:
      if recent['spell']==9:hi.append(event['ms'])
      if recent['spell']==1640:ni.append(event['ms'])
     recent=None
   row.update(heal_interrupts=len(hi),nuke_interrupts=len(ni),heal_interrupted_last5=int(died and any(i>=ms-5000 for i in hi)))
  rows.append(row)''').replace("'def70']:","'def70','packet','evade70','save70']:")
s=s.replace("with open('sustain.csv'","assert len(rows)==414"+chr(10)+"with open('sustain.csv'")
put(b,t+'/assess.py',s.encode())
(o/'assess.py').write_text(s)
for _ in range(70):
 if go('sh','-c','wc -l <inttest.log').strip()==b'90':break
 time.sleep(4)
print(go('python3','assess.py').decode()[-630:])
(o/'sustain.csv').write_bytes(go('cat','sustain.csv'))
(o/'native.tar.gz').write_bytes(go('sh','-ec','tar czf - sustain_runs/*.json sustain_runs/*.in disc_runs/*.json disc_runs/*.in int_runs/*.json int_runs/*.in sustain.cpp discipline.cpp interrupt.cpp sustainrun.py discrun.py inttest.py assess.py sustainbuild.py discbuild.py intbuild.py *build.log'))
