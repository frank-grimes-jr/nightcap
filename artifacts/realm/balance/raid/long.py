from setup import *
s=(a/'raid/run.py').read_text(encoding='utf-8-sig')
s=s[:s.index('jobs=[')]+"""jobs=[(936500,7,['fast']),(936700,7,['protect']),(936800,7,['dodge']),(936900,7,['mend'])]
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(batch,jobs))
"""
s=s.replace('duration_ms=600000','duration_ms=1200000').replace("'protect','dodge'","'protect','dodge','mend'").replace('("resource","both")','("mend",)')
put(b,t+'/raidlong.py',s.encode())
print(go('sh','-ec','mkdir raidlong; python3 raidlong.py raidlong raidprobe >raidlong.log 2>&1 || tail -10 raidlong.log;wc -l raidlong.log').decode())
