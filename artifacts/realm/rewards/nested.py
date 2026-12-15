from lib import *
import io,tarfile
o=q/'rewards'
zones=sorted(x.name for x in (o/'scripts').iterdir())
with tarfile.open(fileobj=io.BytesIO(run(g,'tar','czf','-','-C','quests',*zones))) as tar:
 for f in tar:
  if f.isfile() and f.name.endswith(('.pl','.lua')) and len(f.name.split('/'))>2 and '..' not in f.name and f.name.split('/')[0] in zones:
   dest=o/'scripts'/f.name
   dest.parent.mkdir(exist_ok=True,parents=True)
   dest.write_bytes(tar.extractfile(f).read())
print(run(g,'cat','quests/droga/v0/an_angry_goblin.lua').decode()[:1450])
print(run(b,'sh','-c',f'cd {w}; grep -inE "version|/v" source/zone/quest_parser_collection.cpp |head -10; grep -inE "LootTier|Roll.*Tier" source/zone/*.cpp | head -12').decode())
