from setup import *
s=(a/'deep/measure.py').read_text(encoding='utf-8-sig').replace("('fresh',80),('cast2',84),('healruns',36)","('extra',18),('reserve',18)").replace("'deep.csv'","'extras.csv'")
put(b,t+'/more.py',s.encode())
print(go('sh','-ec','tail -2 extra.log;tail -2 reserve.log;python3 more.py;tar czf extras.tar.gz extra/*.in extra/*.json reserve/*.in reserve/*.json follow.py reserve.py more.py').decode())
for file in ['extras.csv','extras.tar.gz']:
 (a/'deep'/file).write_bytes(go('cat',file))
