from setup import *
o=a/'pass2'
s=go('cat','native_runtime.cpp').decode()
assert s.count('if (sustain && c->GetHPRatio() >= 80)')==1
s=s.replace('if (sustain && c->GetHPRatio() >= 80)','if (sustain && c->GetHPRatio() >= 60)').replace('if (attempted.count(r->id) && r->base_ability->id != 131)', 'if (attempted.count(r->id) && r->base_ability->id == 300 && !c->GetPTimers().Expired(&database,pTimerAAStart+300,false)) { continue; }\n            if (attempted.count(r->id) && r->base_ability->id != 131 && r->base_ability->id != 300)')
s=s.replace('if (attempted.count(r->id) && r->base_ability->id == 300 && !','if (r->base_ability->id == 300 && !')
put(b,t+'/rotation.cpp',s.encode())
src=(a/'current.py').read_text(encoding='utf-8-sig')
src=src[:src.index('with cf.ThreadPoolExecutor')]+"compile('rotation')"+chr(10)+src[src.index('args=shlex.split'):].replace('native_runtime.o','rotation.o').replace("u.ROOT/'zone'","u.ROOT/'rotate'").replace("u.sha('zone')","u.sha('rotate')")
put(b,t+'/rotate.py',src.encode())
print(go('sh','-c','python3 rotate.py >rotate.log 2>&1;tail -c 240 rotate.log'))
