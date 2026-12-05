"""Prepare/apply the owner-required installed knowledge patch after review."""
import argparse,hashlib,json,difflib,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];SKILL=Path('C:/Users/verre/.codex/skills/nightcap-development')
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');a=p.parse_args()
 status=json.loads((HERE/'release-status.json').read_bytes());boundary=status['boundary'];revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 title='## Existing equipment rounding · December 5, 2026'
 text='''

The owner explicitly extended rounding to stock AND custom gear/augments, including
already-equipped/stored copies. Positive AC/HP/mana/HA/SD, seven ordinary attributes
and twelve currently used heroics round upward to multiples of five. The separate
heroic-corruption field is zero across the eligible catalog; future introduction
must extend the policy and typed-cache tests. Zero/negative stats stay;
no new stats are invented. Native primary attributes use signed int8: preserve
126/127 and separately flag preexisting out-of-range fields rather than wrap or
reduce them. Damage/delay, effects, sockets, percentages, acquisition, encounters,
AA ownership and inventory metadata stay. Later-era definitions are covered but
not unlocked. Rounded definitions apply to old/new copies through regenerated
item cache and whole-runtime refresh; never rewrite inventories or replace items.

Source: tools/item_stat_rounding.py, tools/rounded_item_migration.py and the final
fresh-bootstrap block in item_scaling_overrides.py. Do not rerun whole historical
bootstrap on live data. Live SQL uses fresh complete-row before/after hashes,
locks all targets before writes, changes only24fields, and rolls back atomically
on drift, missing rows or mismatched afterimages. Native int8/int32 cache layouts
must be proved from each environment's actual compiler source root/VFS and loader;
a probe compiled against another checkout is not evidence. Preserve each active
image/client, including the newer production Item Attunement all-points build.

Evidence and player QA: docs/items/stat-rounding-20261205/ in the item-stat-rounding-20261205
worktree. Tests separate policy, MariaDB atomic failure, native loadout balance,
cache rehearsal, runtime deployment and human acceptance. Calculated totals may
remain uneven due to percentages/recommended levels. Wiki catalog overlaps custom
rewards; update values only after verified deployment and verify any publication.

'''+boundary+'\n\n'
 changes={};path=SKILL/'references/items.md';old=path.read_text(encoding='utf8')
 if title in old:
  start=old.index(title);end=old.find('\n## ',start+len(title));old=old[:start]+(old[end+1:] if end>=0 else '')
 changes[path]=title+text+old.lstrip()
 path=SKILL/'references/sources.json';data=json.loads(path.read_bytes())
 files=['tools/item_stat_rounding.py','tools/rounded_item_migration.py','tools/item_scaling_overrides.py','tools/tests/test_item_stat_rounding.py','docs/items/stat-rounding-20261205/README.md','docs/items/stat-rounding-20261205/test_sql.py','docs/items/stat-rounding-20261205/sql-validation.json']
 entries=[dict(root=ROOT.as_posix(),path=f,revision=revision,role=boundary,sha256=sha((ROOT/f).read_bytes())) for f in files]
 data['topics']['item-stat-rounding']=entries
 data['topics']['items']=[e for e in data['topics']['items'] if e['path'] not in files]+entries
 data['observed_revisions']['item_stat_rounding_20261205']=revision+'; '+boundary
 changes[path]=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
 plan=[dict(path=str(k),before=sha(k.read_bytes()),after=sha(v.encode())) for k,v in changes.items()];pin=HERE/'skill-patch-plan.json'
 if a.apply:
  assert json.loads(pin.read_bytes())==plan,'Knowledge/source drift; re-review'
  for k,v in changes.items():k.write_bytes(v.encode())
  print('Installed reviewed rounding knowledge')
 else:
  (HERE/'nightcap-skill.patch').write_text(''.join(''.join(difflib.unified_diff(k.read_text(encoding='utf8').splitlines(True),v.splitlines(True),fromfile=str(k),tofile=str(k))) for k,v in changes.items()),encoding='utf8')
  pin.write_text(json.dumps(plan,indent=2)+'\n',encoding='utf8');print('Prepared exact knowledge patch')
if __name__=='__main__':main()
