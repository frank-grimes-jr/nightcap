from setup import *
s=go('cat','pal5.py').decode().replace('./earnprobe','./careprobe')
s=s[:s.index(' for boss in [89173')]+''' for seed in [1,2,3]:
  if not call(k,89177,seed):quit()
'''
put(b,t+'/care5.py',s.encode())
print(go('sh','-c','python3 care5.py >care5.log 2>&1;tail -3 care5.log').decode())
