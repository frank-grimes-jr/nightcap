from setup import *
assert d('network','inspect',h,'--format','{{.Internal}}').strip()==b'true'
s=go('cat','raidlong.py').decode()
s=s[:s.index('jobs=[')].replace('range(1,4)','range(4,14)').replace('bosses[2:]','[108510,108511]')+"""jobs=[(936500,7,['fast','mend']),(936700,7,['protect']),(936800,7,['dodge'])]
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(batch,jobs))
"""
put(b,t+'/deeper.py',s.encode())
print(go('sh','-c','python3 deeper.py fresh raidprobe >fresh.log 2>&1;tail -4 fresh.log').decode())
