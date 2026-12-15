from setup import *
o=a/'sustain'
s=(o/'discipline.cpp').read_text()
marker='} else if (capture_messages && p->GetOpcode() == OP_FormattedMessage'
assert s.count(marker)==1
s=s.replace(marker,'''} else if (p->GetOpcode() == OP_InterruptCast && p->size == sizeof(InterruptCast_Struct)) {
 auto *d = reinterpret_cast<const InterruptCast_Struct *>(p->pBuffer);
 events.push_back({{"ms",Timer::GetCurrentTime()},{"type","interruption"},{"id",d->messageid},{"source",d->spawnid}});
 '''+marker)
(o/'interrupt.cpp').write_text(s)
put(b,t+'/interrupt.cpp',s.encode())
put(b,t+'/intbuild.py',(o/'compile.py').read_text().replace('sustain','interrupt').encode())
r=(o/'discrun.py').read_text().replace('disc_runs','int_runs').replace("'./discipline'","'./interrupt'").replace("('def',4499),('evade',4503),('def70',4499)","('evade70',4503),('save70',4503)").replace('i==12 and policy in ("resource","both")','i==12 and policy=="save70"').replace('  for seed in range','  if policy=="save70" and i==7:continue\n  for seed in range')
(o/'inttest.py').write_text(r)
put(b,t+'/inttest.py',r.encode())
print(go('sh','-ec','mkdir -p int_runs; python3 intbuild.py >intbuild.log 2>&1; test $(wc -l <discrun.log) = 144; python3 inttest.py >inttest.log 2>&1;tail -2 inttest.log'))
