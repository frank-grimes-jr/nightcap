"""Refresh the installed AA reference and reviewed files from a committed release receipt."""
import argparse
import difflib
import hashlib
import json
import subprocess
from pathlib import Path

OPS=Path(__file__).resolve().parent
ROOT=OPS.parents[3]
SKILL=Path('C:/Users/verre/.codex/skills/nightcap-development')
PATCH=OPS/'installed-knowledge.patch'

def refresh(apply):
    receipt=json.loads((OPS/'production-status.json').read_bytes())
    deployed=receipt.get('gateway_open') is True
    ref=SKILL/'references/multiclass.md'
    ledger=SKILL/'references/sources.json'
    wiki=SKILL/'references/wiki.md'
    before={p:p.read_bytes() for p in (ref,ledger,wiki)}
    content=before[ref].decode('utf-8-sig').replace('\r\n','\n')
    start=content.index('## THJ advancement completion')
    end=content.index('\n## ',start+len('## THJ advancement completion'))
    region=content[start:end]
    body=region[region.index('five new AA families'):region.index('Earlier eligibility counts')]
    status=('Production runs the AA game image and signed launcher channel 2026120501. See the dated OVH release receipt.' if deployed else
            'Main contains the AA change. OVH has a private staged image. Game activation and paired launcher publication are pending.')
    if receipt.get('prepared'):status+=' The production preflight reproduced the prior item and spell caches byte-for-byte.'
    new='## THJ advancement completion · December 5\n\nNightcap implements '+body+'Earlier eligibility counts below describe prior releases.\n\n'+status+' Player and balance acceptance are pending. The matched release includes world, zone, shared_memory, the two merged quests, three guarded SQL updates, item/spell caches and both RoF2 files. Ancient Attunement family 2220 casts spell 42604 to ecommons. Read docs/releases/thj-aa-completion/ops/production-status.json for observed deployment state, README.md for the in-game checks and glyphs.md for charge recovery. The separately tested rounded-item zone requires its own reward contract.\n'
    state=json.loads(before[ledger])
    rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    rows=state['topics']['thj-aa-completion']
    for row in rows:row['role']='December 5 AA implementation and QA. See the dated OVH release receipt for deployment.'
    reviewed=[OPS/name for name in ('coordinator.py','cache_verify.py','content_operator.py','content-rehearsal.json','quest-verification.json','production-status.json')]
    if deployed:
        reviewed.extend([OPS/'catalog-verified.json', OPS.parent/'client-production/hosted-verification.json'])
    for file in reviewed:
        path=file.relative_to(ROOT).as_posix()
        data=subprocess.check_output(['git','show',rev+':'+path],cwd=ROOT)
        current=file.read_bytes()
        assert current.replace(b'\r\n',b'\n')==data.replace(b'\r\n',b'\n')
        rows[:]=[r for r in rows if r['path']!=path]
        rows.append(dict(root=ROOT.as_posix(),path=path,revision=rev,role='December 5 AA production preparation and release evidence.',sha256=hashlib.sha256(current).hexdigest()))
    state['observed_revisions']['thj_aa_ovh_20261205']=rev
    wkrows=state['topics']['wiki']
    for name in (['wiki-review.json','wiki-source-verification.json'] if deployed else ['wiki-review.json']):
        file=OPS.parent/name
        wkpath=file.relative_to(ROOT).as_posix()
        committed=subprocess.check_output(['git','show',rev+':'+wkpath],cwd=ROOT)
        raw=file.read_bytes()
        assert raw.replace(b'\r\n',b'\n')==committed.replace(b'\r\n',b'\n')
        wkrows[:]=[r for r in wkrows if r['path']!=wkpath]
        wkrows.append(dict(root=ROOT.as_posix(),path=wkpath,revision=rev,role='Reviewed THJ AA player guides and publication status.',sha256=hashlib.sha256(raw).hexdigest()))
    wktext=before[wiki].decode('utf-8-sig').replace('\r\n','\n')
    wkheading='## THJ AA player guide · December 5'
    if wktext.startswith(wkheading):wktext=wktext[wktext.index('\n## ',len(wkheading))+1:]
    wknew=wkheading+'\n\nThe staged guide reproduces the November 27 public base. Six articles and the search index change across 631 files. The public wiki awaits its own publication. See docs/releases/thj-aa-completion/wiki-review.json for the package fingerprint, language baseline and guide tests.\n\n'+wktext
    desired={ref:content[:start]+new+content[end:],ledger:json.dumps(state,indent=2,ensure_ascii=False)+'\n',wiki:wknew}
    changes=[];writes={}
    for p,expected in desired.items():
        old=before[p];cur=old.decode('utf-8-sig').replace('\r\n','\n')
        name=p.relative_to(SKILL).as_posix()
        changes.extend(difflib.unified_diff(cur.splitlines(keepends=True),expected.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name))
        raw=(expected.replace('\n','\r\n') if b'\r\n' in old else expected).encode()
        writes[p]=(b'\xef\xbb\xbf'+raw if old.startswith(b'\xef\xbb\xbf') else raw)
    patch=''.join(changes)
    if not apply:
        PATCH.write_text(patch,encoding='utf-8',newline='\n')
        return
    assert PATCH.read_text(encoding='utf-8')==patch
    assert all(p.read_bytes()==v for p,v in before.items())
    for p,data in writes.items():p.write_bytes(data)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');refresh(p.parse_args().apply)
