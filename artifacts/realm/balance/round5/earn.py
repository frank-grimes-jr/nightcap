from setup import *
s=go('cat','round_h.cpp').decode().replace('boss!=89154','boss!=89173 && boss!=89144 && boss!=89177 && boss!=89154').replace('boss==89154?', '(boss==89154||boss==89173||boss==89144||boss==89177)?')
put(b,t+'/earn_h.cpp',s.encode())
s=go('cat','access_c.cpp').decode().replace('npc_id != 89154','npc_id != 89173 && npc_id != 89144 && npc_id != 89177 && npc_id != 89154')
put(b,t+'/earn_c.cpp',s.encode())
s=go('cat','roundlink.py').decode().replace('round_h','earn_h').replace('access_c.o','earn_c.o').replace('"earn_h","round_spells"','"earn_h","earn_c"').replace('roundprobe','earnprobe')
put(b,t+'/earnlink.py',s.encode())
print(go('sh','-c','python3 earnlink.py >earnlink.log 2>&1;tail -3 earnlink.log').decode()[:250])
