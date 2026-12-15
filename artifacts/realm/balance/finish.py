from setup import *
import time
for _ in range(90):
 if go('sh','-c','test -s r5.log && head -1 r5.log || true').strip()==b'564':break
 time.sleep(5)
else:raise RuntimeError
s=(a/'variant.py').read_text(encoding='utf-8-sig').replace("assert old==sql(sel)","assert old.splitlines()[0]=='108509'+chr(9)+'380' and old.splitlines()[1]=='108510'+chr(9)+'700'").replace('set hp_regen_rate=floor(hp_regen_rate/2)','set hp_regen_rate=case id when 108509 then 384 when 108510 then 479 when 108511 then 361 when 108512 then 391 when 108513 then 381 when 108517 then 379 end')
exec(s)
o=a/'pass2'
s=(a/'final.py').read_text().replace("sorted(Path('evidence').glob('*.json'))","sorted([*Path('evidence').glob('*.json'),*Path('rotations').glob('*.json')])").replace("7:'Monk'","3:'Paladin',7:'Monk'").replace(" R.append(row)"," row['aa_requests']=len(e.get('activated_aa',{}).get('actions',[])); row['aa_starts']=sum(bool(v['started']) for v in e.get('activated_aa',{}).get('actions',[])); R.append(row)")
put(b,t+'/combined.py',s.encode())
out=go('python3','combined.py');print(out.decode()[-630:],flush=True)
assert out.startswith(b'708')
(o/'results.csv').write_bytes(go('cat','results.csv'))
(o/'native.tar.gz').write_bytes(go('sh','-ec','tar czf - evidence/*.json evidence/*.in rotations/*.json rotations/*.in *.cpp native_runtime.h current.py combined.py pool.json runner.py extra.py contrast.py tenacity.py current.log defense.py knight.py rotate.py rotate.log'))
