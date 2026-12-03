"""Refresh only reviewed heroic/shield AC knowledge and fingerprints."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[3]
SKILL=Path('C:/Users/verre/.codex/skills/nightcap-development')
REF=SKILL/'references/balance.md'
MARK='## Heroic STR and shield AC — December 3, 2026'
text=REF.read_text(encoding='utf-8')
section=MARK+"""

Players with NightcapTHJBehaviors enabled receive cached heroic_str_shield_ac once after mitigation caps, shielded or not. Default conversion is one AC per ten heroic STR, preserving HeroicStrengthMultiplier and StrShieldAC buckets. No wholesale THJ mitigation rewrite is established. Existing shield cap-extension and four-thirds conversion are preserved; GetShieldACBonus matches accepted base/augment AC and individual host-recommended-level rounding. Worn effects do not become protected shield AC. Bots/NPCs, flag-off behavior, custom content, class returns and food ordering are unchanged.

Source: server-mods/code/zone/{attack.cpp,bonuses.cpp,mob.h,tune.cpp}. Regression runner tools/tests/test_heroic_shield_ac.py extracts actual functions; 7,544 assertions pass with 1,264 failing shipping contract cases. Dependencies are stubs; actual inventory events and encounters need owner QA. Both exact baseline binaries reproduce and candidate units compile/link with 141/144 inputs retained. Production-baseline candidate 6652f9ed; LocalDev-baseline candidate a2653757. See docs/combat/heroic-shield-ac/ for full hashes, build scripts, QA, wiki impact and activation status.

Source is on dev/test, not main. LocalDev installation is verified with 12 workers, admission open, unchanged caches/quests and other binaries; stopped backup recorded. Production is untouched. Main/production promotion requires current owner sign-off; no prior deployment authorization is reused. Native zone rollout only: no class layout, new rule, SQL, item cache or client asset change; preserve paired world/quests/client. Production and LocalDev supervisors restart the entire runtime on child exit. Use the supported guarded image rollout. Wiki guide source is candidate/unpublished and historical refresh drift stays open. GetRawACNoShield remains a raw diagnostic, while MIT and display use corrected calculations.

"""
if MARK in text:
 start=text.index(MARK);end=text.find('\n## ',start+len(MARK));text=text[:start]+(text[end+1:] if end>=0 else '')
REF.write_text(section+text,encoding='utf-8',newline='\n')
p=SKILL/'references/sources.json';data=json.loads(p.read_text(encoding='utf-8'))
data['observed_revisions']['heroic_shield_ac_20261203']='feature 887e0a811; dev 52f3e65fd; test 54e0918bb; main/production unchanged; owner QA open'
paths=['server-mods/code/zone/'+n for n in ['attack.cpp','bonuses.cpp','mob.h','tune.cpp']]+['tools/tests/test_heroic_shield_ac.py','tools/tests/heroic_shield_ac_fixture.cpp']+[str(x.relative_to(ROOT)).replace('\\','/') for x in (ROOT/'docs/combat/heroic-shield-ac').glob('*') if x.suffix in ['.md','.json','.py'] and x.name!='update_knowledge.py']
entries=[dict(root=str(ROOT).replace('\\','/'),path=n,role='Reviewed heroic/shield AC implementation and validation; owner QA open, not production',revision='feature/heroic-shield-ac reviewed working tree 2026-12-03',sha256=hashlib.sha256((ROOT/n).read_bytes()).hexdigest()) for n in paths]
data['topics']['heroic-shield-ac']=entries
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Updated balance reference and',len(entries),'reviewed fingerprints')
