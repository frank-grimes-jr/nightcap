"""Update installed operations/wiki references only after verified production evidence."""
from pathlib import Path
import json,subprocess,sys
HERE=Path(__file__).resolve().parent
r=json.loads((HERE/'production-verified.json').read_bytes())
assert r['gateway_open'] and r['workers']==12 and r['restarts']==0
skill=Path('C:/Users/verre/.codex/skills/nightcap-development/references')
p=skill/'operations.md';s=p.read_text(encoding='utf-8')
start=s.index('## Heroic STR / shield AC LocalDev');end=s.index('# Source authority',start)
s=s[:start]+s[end:]
s=s.replace('## Current native baseline · Raid difficulty December 2','## Previous native baseline · Raid difficulty December 2')
section='## Current native baseline · Heroic STR and shield AC December 4\n\nOwner-authorized main source 19e256a88 is deployed on OVH. Image '+r['image']+', zone '+r['binaries']['zone']+'. Twelve stable executable/process identities, zero restarts/errors and open admission verify. Stopped archive backup, saved state/market, rules, runtime files, caches/client publication and unrelated services were preserved. LocalDev separately runs a2653757 on its bag-sort baseline; do not confuse the two builds. No SQL, new rules, class layout or client/cache migration. Exact evidence/operator/rollback: E:/EQ_Local_Dev/_worktrees/heroic-shield-ac/docs/combat/heroic-shield-ac/production/. Owner encounter acceptance remains open; the December4 approval authorizes deployment, not a claim of completed gameplay QA.\n\n'
p.write_text(section+s,encoding='utf-8',newline='\n')
p=skill/'wiki.md';s=p.read_text(encoding='utf-8');mark='## Heroic STR and shield AC · December 4 deployed, wiki unpublished'
if mark not in s:s=mark+'\n\nCombat, Equipment, Features and Change Log repository sections describe the deployed post-cap heroic STR and eligible shield AC behavior. Home/Commands, item/zone numeric catalogs and other guides have no additional impact; no client download. Public wiki publication is not authorized by the main/server request. Rebase any eventual package on the actual public predecessor and preserve the separately staged Raid guide. Historical October24 review drift remains open. Evidence: E:/EQ_Local_Dev/_worktrees/heroic-shield-ac/docs/combat/heroic-shield-ac/wiki-impact.md. Owner gameplay QA remains open.\n\n'+s
p.write_text(s,encoding='utf-8',newline='\n')
subprocess.run([sys.executable,str(HERE.parent/'update_knowledge.py')],check=True)
