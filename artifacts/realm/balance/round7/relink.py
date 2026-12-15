from setup import *
s=go('cat','review7_h.cpp').decode().replace('void Initialize(const json &build)','using Mob::GetFocusEffect;\n void Initialize(const json &build)')
assert 'using Mob::GetFocusEffect' in s
put(b,t+'/review7_h.cpp',s.encode())
s=go('cat','review7link.py').decode().replace('["review7_h","review7_c"]','["review7_h"]')
put(b,t+'/fixlink7.py',s.encode())
print(go('sh','-c','python3 fixlink7.py >fixlink7.log 2>&1;grep "error:" review7*.err|head;tail -1 fixlink7.log|cut -c1-120').decode())
