"""Record the reviewed candidate without claiming runtime activation."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[3]
SKILL=Path('C:/Users/verre/.codex/skills/nightcap-development')
HEADER='## Narrow rounding correction candidate · December 6, 2026'
TEXT='''## Narrow rounding correction candidate · December 6, 2026

The owner corrected the December 5 scope: only HP, mana, Healing Amount and Spell
Damage round on real augments and verified upgraded equipment. AC, all ordinary
attributes and heroics restore exact authenticated pre-December-5 values. Normal
equipment restores all original values, retaining earlier intentional Classic
tuning. Do not infer originals by reversing ceil5 or restore player snapshots.

Candidate source: tools/item_bonus_scope.py, item_bonus_rounding.py and
item_bonus_bootstrap.py. Stock upgrades require a real eligible Normal base,
exact quality name, generator exclusions and the quest-epic allowlist. Custom
scope derives exact identities from Dungeon, Chapterhouse/Warhelm, Lantern and
all 168 upgraded Hunt rewards; 56 Normal Hunt counterparts remain outside.
Keep historical item_stat_rounding.py and its release packages immutable.

docs/items/stat-rounding-scope-20261206/ contains the exact-original planner,
read-only full-row projection and guarded forward/inverse migration. Source
tests and ten synthetic MariaDB atomicity cases pass. This is a candidate,
not a deployed correction. Both server baselines require their own native zone,
strict Dungeon/Lantern guards and cache validation. Preserve the December 6
Twin Grip direct-equipment production successor and signed game 2026120601.
No client change is required by rounding itself. Existing equipped/stored copies
use shared definitions after paired runtime/cache refresh and reconnect.

Runtime validation, test installation, owner gameplay acceptance and public wiki
publication are separate gates. Review Equipment/Features/Change Log and numeric
catalog projections only against verified correction evidence; preserve newer
AA and Twin Grip guides. See the candidate README and wiki-impact.md.

'''

if __name__=='__main__':
    reference=SKILL/'references/items.md'
    original=reference.read_text(encoding='utf8')
    if HEADER in original:raise SystemExit('Candidate knowledge already recorded; review before replacing')
    sources_path=SKILL/'references/sources.json'
    sources=json.loads(sources_path.read_text(encoding='utf8'))
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    paths=['tools/item_bonus_scope.py','tools/item_bonus_rounding.py','tools/item_bonus_bootstrap.py',
           'tools/item_stat_contracts.py','tools/tests/test_item_bonus_scope.py',
           'tools/tests/test_item_bonus_rounding.py','tools/tests/test_item_bonus_bootstrap.py',
           'docs/items/stat-rounding-scope-20261206/README.md',
           'docs/items/stat-rounding-scope-20261206/correction_sql.py',
           'docs/items/stat-rounding-scope-20261206/correction-sql-validation.json',
           'docs/items/stat-rounding-scope-20261206/plan_correction.py',
           'docs/items/stat-rounding-scope-20261206/wiki-impact.md']
    sources['topics']['item-stat-rounding-scope']=[dict(root=ROOT.as_posix(),path=p,
        revision=revision+' + reviewed candidate worktree',role='Narrow rounding correction candidate; no runtime activation.',
        sha256=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()) for p in paths]
    sources['observed_revisions']['item_stat_rounding_scope_20261206']='Four-stat correction candidate; source/SQL synthetic validation only. Current runtime remains broad rounding with later Twin Grip.'
    reference.write_text(TEXT+original,encoding='utf8',newline='\n')
    sources_path.write_text(json.dumps(sources,indent=2)+'\n',encoding='utf8',newline='\n')
    print('Updated candidate reference and reviewed fingerprints; deployment remains pending.')
