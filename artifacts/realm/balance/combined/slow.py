from setup import *
s=go('cat','comboalt.py').decode().replace('10:1578','10:1588').replace('14:1702','14:1712').replace('else \'60\'','else \'55\'').replace('3000 if boss in (108511,108513) else 1800','1600')
s=s[:s.index('jobs=')]+"""jobs={10:1586,14:71}
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,jobs.items()))
"""
put(b,t+'/comboslow.py',s.encode())
print(go('sh','-c','python3 comboslow.py slowcombo combozone >slowcombo.log 2>&1;tail -4 slowcombo.log').decode())
