"""Compare documented THJ class spell IDs with captured Nightcap acquisition data."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]
CLASSES='war clr pal rng shd dru mnk brd rog shm nec wiz mag enc bst ber'.split()

def compare(capture, archive, destination):
    source=json.loads(capture.read_bytes())
    data=source['data'];spells={r['id']:r for r in data['spells']}
    levels={int(ident):list(map(int,values.split(','))) for ident,values in re.findall(r'\{(\d+), \{([\d,]+)\}\}',(ROOT/'server-mods/code/common/spell_class_catalog.h').read_text())}
    scrolls=defaultdict(list);merchants=defaultdict(list)
    for r in data['scrolls']:scrolls[r['scrolleffect']].append(r)
    for r in data['merchants']:merchants[r['item']].append(r)
    rows=[]
    for class_id,tag in enumerate(CLASSES,1):
        path=archive/'classes-and-abilities/spells-and-abilities'/f'{tag}.md'
        for ident,name,level in re.findall(r'href="https://www.thjdi.cc/spell/(\d+)"[^>]*>([^<]+)</a>\|\s*(\d+)\s*\|',path.read_text(encoding='utf8')):
            ident=int(ident);level=int(level);s=spells.get(ident)
            learn=levels.get(ident,[255]*16)[class_id-1]
            books=scrolls[ident];listings=[m for b in books for m in merchants[b['id']]]
            hub=[m for m in listings if m['merchantid']==99299+class_id]
            positive=s and any(s[f'effectid{n}']==0 and s[f'effect_base_value{n}']>0 for n in range(1,13))
            rows.append(dict(class_name=tag.upper(),id=ident,name=name,thj_level=level,canonical_level=learn,
                defined=bool(s),name_matches=bool(s and s['name']==name),cast_ms=s['cast_time'] if s else '',
                positive_hp=bool(positive),duration=s['buffduration'] if s else '',target=s['targettype'] if s else '',
                scroll_ids=' '.join(str(b['id']) for b in books),hub_slots=' '.join(str(m['slot']) for m in hub),
                merchant_rows=len(listings),disposition='present_in_class_hub' if hub else 'above_current_level_cap' if learn>50 and learn<255 else 'review_acquisition_and_era' if s and learn<255 else 'review_identity_or_class'))
    destination.mkdir(parents=True,exist_ok=True)
    with (destination/'class-spells.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    summary=dict(environment=source['environment'],capture_sha256=hashlib.sha256(capture.read_bytes()).hexdigest(),archive_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=archive,text=True).strip(),documented_rows=len(rows),classes=dict(Counter(r['class_name'] for r in rows)),dispositions=dict(Counter(r['disposition'] for r in rows)),warning='Documentation and merchant row existence are not proof of era eligibility, reachable acquisition or native casting.')
    (destination/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('capture','archive','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();compare(a.capture,a.archive,a.output)
