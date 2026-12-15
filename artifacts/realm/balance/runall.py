from setup import *
s=(a/'follow.py').read_text()
s=s.replace('if i==13:next','if mode==1936:next').replace('[dict(click=13,id=828034)]','[dict(click=13,id=828034) if mode==1936 else dict(spell=mode)]').replace('13:[1936]','13:[1678,1936]')
put(b,t+'/extra.py',s.encode())
print(go('sh','-c','python3 runner.py 3 >current1.log 2>&1 && python3 extra.py >current2.log 2>&1;tail -2 current1.log; tail -3 current2.log'))
