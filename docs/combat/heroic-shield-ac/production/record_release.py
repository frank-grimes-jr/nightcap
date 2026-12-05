"""Record a verified authorized production release, retaining open gameplay QA."""
from pathlib import Path
import json,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
receipt=json.loads((HERE/'production-verified.json').read_bytes())
assert receipt['gateway_open'] and receipt['workers']==12 and receipt['restarts']==0
zone=receipt['binaries']['zone']
assert zone=='6652f9ed72fcff8998281cf69b447c00234ab6c54da4730d829ea6f6b57b9fd9'
p=HERE.parent/'README.md'
s=p.read_text(encoding='utf-8')
s='# Heroic STR and shield AC — production December 4, 2026\n\nOwner-authorized main/server promotion completed. Production is running zone `'+zone+'` with 12 stable verified workers, zero restarts and open admission. Stopped backup, saved state, rules, caches, runtime files, client publication and unrelated services were preserved. See [production receipt](production/production-verified.json). Reconnect; no client download is required. Actual encounter acceptance remains open; deployment approval is not a claim of completed player QA.\n\n'+s
s=s.replace('In-game acceptance, main promotion and production activation remain pending.','This section records the original candidate boundary; main and production were subsequently authorized and verified on December 4. In-game acceptance remains open.')
s=s.replace('Main is unchanged.','Main promotion was subsequently authorized and completed on December 4.')
p.write_text(s,encoding='utf-8',newline='\n')
for n,entry in [('CHANGES.md','Heroic STR hard AC and eligible shield protection are deployed to production after the owner requested main/server promotion. The verified zone preserves existing shield soft-cap protection, custom content, other binaries, rules, quests, caches and client publication. Reconnect; no download. Encounter QA remains open. [Receipt](docs/combat/heroic-shield-ac/production/production-verified.json)'),('docs/status.md','Main source 19e256a88 is deployed on OVH with 12 stable workers, zero restarts and open admission. LocalDev retains its separately built AC-only variant. No item, spell, AA or client data changes. [Verified production deployment](combat/heroic-shield-ac/production/production-verified.json) · [Player QA](combat/heroic-shield-ac/QA.md)')]:
 p=ROOT/n;p.write_text('## December 4, 2026 · Heroic STR and shield AC live\n\n'+entry+'\n\n'+p.read_text(encoding='utf-8'),encoding='utf-8',newline='\n')
p=HERE.parent/'QA.md';s=p.read_text(encoding='utf-8').replace('December 3, 2026: installed on LocalDev/test. Owner in-game acceptance and main/production promotion are OPEN.','December 4, 2026: installed on LocalDev and production after explicit owner authorization. Native/runtime validation passed; actual owner in-game acceptance remains OPEN.').replace('Owner sign-off remains required before main/production promotion under the current branch policy; record observations and any failures here or in linked dated evidence.','The owner explicitly authorized main/production promotion on December 4. Record actual gameplay observations and any failures here; that authorization is not evidence of completed encounter QA.');p.write_text(s,encoding='utf-8',newline='\n')
texts={
 'combat':'<h2 id="heroic-shield-ac-candidate">Heroic Strength and shields</h2><p>At default scaling, each complete ten heroic Strength gives players one mitigation AC after armor caps, with or without a shield. This is mitigation, not avoidance or a flat damage-reduction percentage.</p><p>Shield AC retains its existing soft-cap protection. Eligible shield and augment AC uses the same requirements and recommended-level rounding as ordinary equipment bonuses. Player encounter testing remains open.</p>',
 'equipment':'<h2 id="heroic-shield-ac-candidate">Shield AC and heroic Strength</h2><p>Shield soft-cap protection counts eligible shield and augment item AC, with each contribution scaled and rounded using the host item recommended level. Worn-effect AC remains ordinary AC. Heroic Strength supplies its own post-cap mitigation bonus with or without a shield. Use Inventory MIT when comparing mitigation; the ordinary displayed AC uses a different presentation formula.</p>',
 'features':'<h3 id="heroic-shield-ac-candidate">Heroic Strength and shield protection</h3><p>Heroic Strength adds mitigation AC after caps with or without a shield. Shield protection preserves eligible item and augment AC. See <a href="combat.html#heroic-shield-ac-candidate">Combat</a>. Player testing remains open.</p>',
 'recent-changes':'<h2 id="heroic-shield-ac-candidate">December 4 · Heroic Strength and shield AC</h2><p>Heroic Strength now supplies its mitigation AC after caps even without a shield. Shield protection preserves its existing benefit and correctly accounts for eligible augment AC and recommended-level rounding. Reconnect after maintenance; no client download is required. Player testing remains open.</p>'}
for slug,body in texts.items():
 p=ROOT/'wiki/articles'/f'{slug}.json';d=json.loads(p.read_text(encoding='utf-8'))
 match=re.search(r'<h[23] id="heroic-shield-ac-candidate">', d['body']);assert match
 start=match.start()
 assert '<h2 ' not in d['body'][start+4:], 'Expected task-owned terminal section'
 d['body']=d['body'][:start]+body;d['updated']='2026-12-04'
 d['sources']=[v for v in d['sources'] if 'heroic-shield-ac/' not in v]+['docs/combat/heroic-shield-ac/production/production-verified.json; December 4 deployed, encounter acceptance open']
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
p=HERE.parent/'wiki-impact.md';p.write_text('## December 4 deployment review\n\nThe four task-owned sections now describe deployed behavior, while retaining open gameplay testing. Home, Commands, Launcher, multiclass/pets, acquisition and numeric item/zone catalogs have no changed instructions or values. Public publication remains pending; this request authorizes main/server deployment only. Historical source drift remains review-required. The earlier candidate review below is retained as dated evidence.\n\n'+p.read_text(encoding='utf-8'),encoding='utf-8',newline='\n')
print('Recorded verified production deployment and scoped wiki source updates')
