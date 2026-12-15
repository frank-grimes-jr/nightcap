from setup import *
s=go('cat','access_h.cpp').decode().replace('c->IsMulticlassMember(2) && dd>0','(c->IsMulticlassMember(2) || c->IsMulticlassMember(10)) && dd>0')
put(b,t+'/roles_h.cpp',s.encode())
s=go('cat','acclink.py').decode().replace("compile('access_spells')","compile('roles_h')").replace("access_h.o","roles_h.o").replace("accessprobe","rolesprobe")
put(b,t+'/roleslink.py',s.encode())
print(go('sh','-c','python3 roleslink.py >roleslink.log 2>&1;head -2 roleslink.log').decode())
