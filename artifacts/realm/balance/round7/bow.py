from setup import *
s=go('cat','practice7.py').decode().replace("npc_position=pool['pos'][str(boss)]","npc_position=pool['pos']['89154']")
put(b,t+'/bow7.py',s.encode())
print(go('sh','-c','python3 bow7.py >bow7.log 2>&1;tail -5 bow7.log').decode())
exec((a/'round7/angles.py').read_text(encoding='utf-8-sig'))
