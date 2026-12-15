from setup import *
s=go('cat','cleanruns.py').decode().replace("('fast','cap','protect','dodge','mend','light','normal','cure')","('fast','cap','protect','dodge','mend','light','normal','cure','both')").replace("('evade','dodge')","('evade','dodge','both')").replace('("mend",)','("mend","both")')
s=s[:s.index('jobs=')]+"""jobs=[(936500,[('dodge',108513,9)]),(936700,[('both',108513,9)]),(936800,[('cure',108517,9)])]
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(batch,jobs))
"""
s=s.replace('range(1,7)','(range(7,13) if policy=="cure" else range(1,7))')
put(b,t+'/follow.py',s.encode())
s=go('cat','casters.py').decode().replace('QA_RESERVE=str(1500)','QA_RESERVE=str(4500)').replace('duration_ms=600000','duration_ms=900000')
s=s[:s.index('jobs=')]+"""jobs={11:[1613],12:[1640],14:[71]}
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(batch,jobs.items()))
"""
put(b,t+'/reserve.py',s.encode())
print(go('sh','-c','python3 follow.py extra cleanprobe >extra.log 2>&1 & python3 reserve.py reserve deepcast >reserve.log 2>&1;wait;tail -2 extra.log;tail -2 reserve.log').decode())
