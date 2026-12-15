from setup import *
s=go('cat','combomat.py').decode()
s=s.replace("if i==13:","if i==13:").replace("QA_HEAL='55' if i==7 else '65'","QA_HEAL='55' if i==7 else '60'").replace('10:1590','10:1578').replace('13:112','13:112').replace('6:1601','6:1601').replace('14:1702','14:1702').replace('2100 if boss in (108511,108513) else 1200','3000 if boss in (108511,108513) else 1800')
s=s[:s.index('jobs=')]+"""jobs={6:1607,10:1586,13:1663,14:1698}
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(batch,jobs.items()))
"""
put(b,t+'/comboalt.py',s.encode())
print(go('sh','-c','until [ $(find combinedruns -name "*.json" |wc -l) -eq 126 ]; do if grep -q Traceback comboretry.log;then exit 1;fi;sleep 3;done;python3 comboalt.py altcombo combozone >altcombo.log 2>&1;tail -4 altcombo.log').decode())
