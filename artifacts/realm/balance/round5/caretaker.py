from setup import *
s=go('cat','earn_c.cpp').decode().replace('p[0]+10,p[1],p[2]','p[0]+(npc_id==89177 ? -5 : 10),p[1],p[2]')
put(b,t+'/caretaker_c.cpp',s.encode())
s=go('cat','earnlink.py').decode().replace('earn_c','caretaker_c').replace('earnprobe','careprobe').replace('["earn_h","caretaker_c"]','["caretaker_c"]')
put(b,t+'/carelink.py',s.encode())
print(go('sh','-c','python3 carelink.py >carelink.log 2>&1;tail -1 carelink.log').decode()[:150])
