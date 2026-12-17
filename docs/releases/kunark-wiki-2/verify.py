from pathlib import Path
import json, re, hashlib, sys, tarfile
from urllib.parse import urlsplit
from html.parser import HTMLParser
p=Path(sys.argv[1])
manifest=json.loads(p.with_suffix('.json').read_bytes())
with tarfile.open(p,'r:gz') as archive:
 data={m.name:archive.extractfile(m).read() for m in archive if m.isfile()}
assert {k:hashlib.sha256(b).hexdigest() for k,b in data.items()}==manifest
assert len(data)==661
class Links(HTMLParser):
 def handle_starttag(self,t,attrs):
  d=dict(attrs)
  if 'id' in d:targets[k].add(d['id'])
  for attr in ['href','src']:
   if attr not in d:continue
   u=urlsplit(d[attr])
   if not u.netloc and not u.scheme:links.append((k,u.path or k,u.fragment))
targets={k:set() for k in data};links=[]
for k,b in data.items():
 if k.endswith('.html'):Links().feed(b.decode())
bad=[(k,t,f) for k,t,f in links if t not in targets or (f and f not in targets[t])]
assert not bad,bad[:6]
assert sum(b.count(b'class="k-item"') for k,b in data.items() if k.startswith('kunark-gear-'))==215
for s in ['Ancient Chronicler','Nagafen','Lady Vox','Master Yael','Innoruuk','Cazic-Thule','200 units','final hail','level 55']:
 assert s in data['personal-progression.html'].decode(),s
assert data['kunark-epics.html'].count(b'<code>track ')==16
assert data['kunark-raids.html'].count(b'HP regenerated per tick')==6
print(len(targets),'files',len(links),'links and assets validated')
