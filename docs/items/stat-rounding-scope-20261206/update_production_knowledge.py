"""Maintain installed knowledge only after independent production verification."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[3]
SKILL=Path('C:/Users/verre/.codex/skills/nightcap-development')
DOC=Path(__file__).resolve().parent

def main():
    from finalize_production import wiki_receipt
    wiki_receipt()
    receipt=json.loads((DOC/'production-verified.json').read_bytes())
    assert receipt['status']=='PASS' and receipt['workers']==12
    path=SKILL/'references/items.md';text=path.read_text(encoding='utf8')
    assert text.startswith('## Narrow rounding correction on LocalDev/test')
    end=text.index('## Existing equipment rounding · December 5, 2026')
    section='''## Narrow rounding correction deployed · December 6, 2026

Only HP, mana, Healing Amount and Spell Damage round on actual augments and
verified upgraded equipment. AC, ordinary attributes and heroics restore exact
authenticated pre-December-5 values. Normal gear restores all original values,
retaining earlier intentional tuning. Do not reverse ceil5 to guess originals.
Never restore player snapshots or replay the old blanket migration.

Source: tools/item_bonus_scope.py, item_bonus_rounding.py, item_bonus_bootstrap.py,
item_stat_contracts.py and paired Dungeon/Lantern guards. Stock upgrades require
the real eligible base, exact quality identity/exclusions and epic allowlist.
Custom scope includes verified Dungeon, Chapterhouse/Warhelm, Lantern grades and
all 168 upgraded Hunt rewards; the 56 Normal Hunt rewards remain outside rounding.

Main PR 552 is merged. LocalDev and production independently verified: 207,225
definitions corrected in each; 117,573 local and 117,574 production unchanged.
Approved bonuses have zero losses on eligible equipment; excluded fields match
originals. Saved state, AA catalogs, market, complete content/cache checks and
guarded forward/replay/inverse rehearsals pass. Production preserves the later
Twin Grip Dual Wield/animation native inputs and signed game release 2026120602.
World/loader/cache geometry and spell formulas including Greater Healing stay.
Existing worn/stored copies use shared definitions after reconnect; no client
download is required for this correction. Derived stats can change when restoring
unintentionally rounded attributes/heroics; percentage-adjusted totals may be odd.

Evidence: docs/items/stat-rounding-scope-20261206/production-verified.json,
local-verified.json, stats-preservation-audit.json, native/successor-native-audit.json
and ops/PRODUCTION.md. Native build preserves 143 link inputs, with 569 positive
contracts and 60,407 mutation checks. The production release uses a new immutable
stage and exact historical guard projection; prior packages stay untouched.
Keep admission/backup/current-state/AA/signed-client gates. Never replay an uncertain
activation or inverse after opening. Two inactive releases were verified and
relocated to archive with metadata and canonical symlinks retained, not pruned.

Owner authorized deployment; manual equipment/encounter acceptance is still open.
Wiki source uses the independently verified production receipt gate. Public
publication remains pending; retain historical source-review/Build Lab ledger drift.

'''
    path.write_text(section+text[end:],encoding='utf8',newline='\n')
    path=SKILL/'references/operations.md';text=path.read_text(encoding='utf8')
    end=text.index('## Paired item rounding operations')
    assert text.startswith('## Current production runtime · Twin Grip automatic Dual Wield, December 6, 2026'), 'Review concurrent production knowledge before replacing it'
    section=f'''## Current production runtime · Four-stat correction, December 6, 2026

Main PR 552 is merged; production independently verified on image
{receipt['image']} and zone
{receipt['binaries']['zone']}. Twelve workers, current saved state, AA catalogs,
market and complete item/cache/native checks pass. Signed game 2026120602 and
Twin Grip Dual Wield/animation behavior are preserved. LocalDev also verified.
See docs/items/stat-rounding-scope-20261206/production-verified.json and
ops/PRODUCTION.md. Only four approved added stats remain rounded on eligible
augments/upgrades; other fields/Normal gear restore originals. Reconnect for item
definitions; no new client package. Manual QA and public wiki publication remain open.
Use fresh immutable stages and main ancestry checks; never replay activation or
restore old players. Historical augment checks execute all232 item/56 config
predicates with exact before/after stat projection. Full storage thresholds stay.
The verified archive relocation retains canonical paths and metadata for two
inactive releases; do not prune active/helper-referenced content.
Three closed public-only fixture databases are retained in a roundtrip-verified
compressed archive with explicit restoration support. Their dumps, caches, logs
and receipts remain. The deployed zone strips debug metadata only; the strict
postprocessing proof preserves executable code and original native provenance.

'''
    path.write_text(section+text[end:],encoding='utf8',newline='\n')
    path=SKILL/'references/wiki.md';text=path.read_text(encoding='utf8')
    header='## Four-stat rounding correction · December 6 source updated, public unpublished\n\n'
    assert header not in text
    path.write_text(header+'''Equipment, Features, Recent changes and numeric Hunt/Chapterhouse, Lantern,
raid augment and Ashen projections use the four-stat correction. The source-only
updater requires the exact production manifest/prepared/deployed/independent
verification chain, twelve workers and full protected-data comparison. The 624-page
build, links/anchors/assets, search, equipment and Build Lab JavaScript checks pass.
One old effects.cpp provenance mismatch also fails on unchanged wiki source;
retain the ledger backlog. Public publication is pending and must preserve the
actual public predecessor plus current AA/Twin Grip guidance. Source/evidence:
docs/items/stat-rounding-scope-20261206/wiki_update_scope.py and wiki-impact.md.

'''+text,encoding='utf8',newline='\n')
    path=SKILL/'references/sources.json';sources=json.loads(path.read_text(encoding='utf8'))
    entries=sources['topics']['item-stat-rounding-scope'];paths=[e['path'] for e in entries]
    paths += ['docs/items/stat-rounding-scope-20261206/'+n for n in
        ('production-verified.json','production-successor-review.json','ops/production_release.py',
         'ops/package_production.py','ops/production_transport.py','ops/test_production_release.py',
         'native/successor_build.py','native/successor_export.py','native/successor-native-audit.json',
         'native/strip_successor.py','native/stripped-successor-audit.json',
         'ops/stripped_proof.py','ops/test_stripped_proof.py','ops/archive_fixture.py','ops/test_archive_fixture.py',
         'wiki_update_scope.py','test_wiki_update_scope.py')]
    rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    sources['topics']['item-stat-rounding-scope']=[dict(root=ROOT.as_posix(),path=p,
        revision=rev+' + reviewed production verification evidence',
        role='Main and both servers independently verified; owner gameplay/public wiki acceptance separate.',
        sha256=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()) for p in dict.fromkeys(paths)]
    sources['observed_revisions']['item_stat_rounding_scope_20261206']='Main PR552; LocalDev and production independently verified December6. Manual gameplay QA/public wiki publication open.'
    path.write_text(json.dumps(sources,indent=2)+'\n',encoding='utf8',newline='\n')
    print('Updated reviewed production knowledge; publication and gameplay acceptance remain separate.')

if __name__=='__main__':main()
