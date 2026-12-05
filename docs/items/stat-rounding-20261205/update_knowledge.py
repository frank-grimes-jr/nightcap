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
source/client, including the December 5 THJ AA release. The reviewed rounding
delta e49a47b is not the complete production source: the retained AA native base
is 32313f2, with deployed evidence at 7339d40. Package provenance separately binds
delta, baseline, capture and packaging revisions; never label old balance tests
as validation of a newer AA implementation.

Custom item stats are also compiled into dungeon and Last Lantern reward guards.
Regenerate both strict native catalogs and their SQL expectations from authored
inputs through tools/item_stat_contracts.py; never just bless observed live rows
or loosen the guards. Pair the rebuilt zone with its rounded data. Preparation
must exercise all schema/content checks on the disposable rounded fixture and
the candidate's compiled CacheMatches against the actual generated item cache.
The first data-only activation failed safely on LocalDev because it omitted this
consumer check; retain its hold/recovery receipts and never replay activation.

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
 path=SKILL/'references/operations.md';old=path.read_text(encoding='utf8');ops_title='## Paired item rounding operations · December 5, 2026'
 if ops_title in old:
  start=old.index(ops_title);end=old.find('\n## ',start+len(ops_title));old=old[:start]+(old[end+1:] if end>=0 else '')
 ops_text='''

Item rounding requires paired strict Dungeon/Lantern native contracts and item
data; unchanged cache geometry does not imply that an old zone accepts new stats.
The corrected operator in docs/items/stat-rounding-20261205/ops/PAIRED-RELEASE.md
runs all schema/content checks and compiled cache consumers on an isolated public
fixture before activation. Ownership/progress tables are schema-only in fixtures.
Never replay the held v1 activation or treat its hash/cache pass as runtime QA.
MariaDB dumps shorten FLOAT coordinates. The public_float.py companion captures
DOUBLE-promoted values under complete non-null unique keys, verifies unchanged
source values, restores only the disposable fixture, and compares full promoted
values. Ownership tables remain schema-only; original content tolerances stay.
Final storage gates still apply after a successful fixture. Production v4 passed
its fixture but lacked headroom at final preparation. Its original full-row
fingerprint for unchanged DB rows existed only in memory, so synthesizing a
prepared receipt would lose provenance; use a fresh attempt. Retain old release
bytes and metadata on the mounted archive with guarded canonical-path symlinks;
never prune active/helper-referenced or unverified backup data to clear a gate.

Production changed to the THJ AA release during preparation. The old production
candidate must not replace it. Fresh capture authenticates its complete runtime,
signed client, item before-images and four public AA tables (ability, ranks,
effects, prerequisites). The versioned AA wrapper preserves the original release
core and verifies those catalogs at every snapshot, including before reopening.
Build the rounding zone from the retained AA native inputs with exact baseline
reproduction, then compile only the affected reward-contract consumers. Current-AA
balance evidence belongs in balance/current-aa; the earlier 420 cases are historical.

LocalDev's Compose file has separate database, game and FTP image selectors.
Select only the unique eqemu-server service and preserve all other bytes. A held
post-SQL attempt must not replay its SQL or restore old player snapshots. A new
versioned continuation must authenticate retained receipts and afterimages, take
a fresh backup, and complete every closed/open verification gate independently.

Delayed initial Docker health is handled by one Compose start followed by a
bounded 600-second observation of the same image/container/generation, zero
restarts/OOM/exit, preserved admission lock and complete native readiness. It
does not retry startup or SQL. A healthy container alone is not release acceptance.
Market rotation is anchored to the authenticated native world process start
(unique executable/hash, PID and /proc start ticks), which must fall within the
container's 600-second boot window. The original +1 epoch, 60-second rotation,
price/offer/capacity checks remain; world/container identity is rechecked afterward.
This avoids confusing time spent loading shared memory with a late world rotation.
The native process probe must run as the authenticated container user 1000:1000.
Root without ptrace capability cannot read that user's /proc executable links;
this was reproduced in an isolated read-only, no-network candidate container.
native_world_probe.py preserves the pinned capture code and native hash/PID/start
checks, verifies user/container/generation before and after, and reports bounded
stderr. The v7 AA wrapper and LocalDev continuation-v2 share this exact helper;
production promotion requires its hash to match the independently verified local
receipt. The continuation resolves both retained failures without replaying SQL,
reselecting the image, restoring player snapshots, or rewriting failed receipts.
If an isolated preparation stops after image construction but before any fixture,
retain its failed evidence. The reviewed v7 preparation continuation authenticates
and reuses the exact existing image under the original deployment/GM locks, then
repeats the complete preparation with fresh snapshots and outside-row fingerprints.
Its nine-file resolution binds the actual prepared file to a successful terminal
and committed helper. Activation requires this proof and reviewed-source ancestry;
never synthesize preparation success from an earlier partial attempt. Current
procedure: docs/items/stat-rounding-20261205/RUNTIME-RELEASE.md.

After rounding, the historical augment-audit initializer rejects its old stat
literals even though activation's existing runtime verified successfully. Use
collect_production_v7_v2.py with verify_rounded_production_v1.py for independent
verification. The separate authenticated adapter executes the original 232 full
item and 56 config predicates with only approved stat expectations projected;
all current full-row/cache/content/native and AA checks remain. It changes no
runtime state or immutable helper/package bytes. Preserve its committed source,
hash and actual verification proof; never suppress the historical guard.

'''+boundary+'\n\n'
 changes[path]=ops_title+ops_text+old.lstrip()
 path=SKILL/'references/balance.md';old=path.read_text(encoding='utf8');balance_title='## Existing equipment rounding · December 5, 2026'
 if balance_title in old:
  start=old.index(balance_title);end=old.find('\n## ',start+len(balance_title));old=old[:start]+(old[end+1:] if end>=0 else '')
 balance_text='''

Rounding changes shared item definitions, including existing stock/custom worn,
bagged and augmented copies. Combat and spell formulas, Greater Healing base
strength, casts and AA ranks remain unchanged. Evaluate the rounded loadouts with
the actual shipping AA native base; the original 420 cases predate that release.
Current evidence is docs/items/stat-rounding-20261205/balance/current-aa/.
Separate direct healing, raid windows, Tenacity activation and controlled Mana
Blaze landings. Raid cast starts that interrupt are not landed-damage evidence.
Respect the recorded sample/controller limitations and actual legal AA spend;
native measurements and deployment verification do not establish player acceptance.
The 30 paired raid-pressure windows recorded no boss kills and mixed death
outcomes, not a universal survival gain. All raid Mana Blaze attempts interrupted;
four separate controlled landings used a passive target without encounter AI.
Augmented Blaze damage rose 17.72% through its unchanged max-mana formula.
Abundant Healing and sympathetic contributions were not separately isolated.

'''+boundary+'\n\n'
 changes[path]=balance_title+balance_text+old.lstrip()
 path=SKILL/'references/wiki.md';old=path.read_text(encoding='utf8');wiki_title='## Existing equipment rounding · December 5, 2026'
 if wiki_title in old:
  start=old.index(wiki_title);end=old.find('\n## ',start+len(wiki_title));old=old[:start]+(old[end+1:] if end>=0 else '')
 wiki_text='''

Review Equipment, Features and Recent changes plus Hunt/Chapterhouse, reachable
Last Lantern, raid augment and Ashen numeric projections. wiki_update.py gates
numeric writes on the release-specific verified production receipt; it preserves
public membership, effects, sockets, acquisition and other non-stat fields.
Raid values use a public stat overlay without rewriting gameplay configuration.
Loot Finder remains a separate production projection. The existing timer's fresh
December 5 capture matches all 19 supported fields across six sampled items;
five heroic resistances remain outside its UI. See loot-public-after.json.
Do not manually trigger publication from a read-only verification task.
Build Lab uses regenerated catalog values but is not
native balance certification. Home, commands and other guides have no new mechanic.
Server deployment does not authorize public wiki publication. Preserve the latest
AA articles and actual public predecessor when preparing any publication; the
repository mirror and historical October24 source-review ledger can lag. Do not
advance unrelated ledger entries to silence that backlog. Source/review:
docs/items/stat-rounding-20261205/wiki-impact.md and the release status record.
The separate v2 public package is built, not published. Its 24 site tests retain
exactly two inherited combat-language failures with unchanged label inventory;
new rounding prose and numeric checks pass. Numeric fixture pins advance only
after full allowed-stat/protected-data comparison. Do not claim all site tests pass.

'''+boundary+'\n\n'
 changes[path]=wiki_title+wiki_text+old.lstrip()
 path=SKILL/'references/sources.json';data=json.loads(path.read_bytes())
 ops_files=['docs/items/stat-rounding-20261205/ops/'+f for f in ('PAIRED-RELEASE.md','paired_release.py','paired_runtime.py','world_start.py','public_float.py','test_public_float_db.py','test_paired_ops.py')]
 ops_files += ['docs/items/stat-rounding-20261205/'+f for f in ('retention_candidates_remote.py','test_retention_candidates.py','retention-candidates-verified.json','preparation-v4-finalizer-rejected.json')]
 ops_files += ['docs/items/stat-rounding-20261205/'+f for f in ('aa_baseline.py','aa_catalog.py','aa_catalog_check.py','aa_preserving_runtime.py','package_production_aa.py','release_aa.py','native_world_probe.py','test_native_world_probe.py','world-probe-permission-proof.json','continue_local_v3_v2.py','verify_local_v3_continued_v2.py','test_continue_local_v3_v2.py','paired_binding_v7.py','test_paired_binding_v7.py','AA-BASELINE.md')]
 ops_files += ['docs/items/stat-rounding-20261205/ops/'+f for f in ('content.py','contract_pair.py','lantern_contract.py','paired_package.py')]
 ops_files += ['docs/items/stat-rounding-20261205/'+f for f in ('capture_aa.py','capture_production_aa.py','activate_production_v7.py','build_production_aa_v7.py','local-verified.json','ops/production-verified.json','release-status.json','finalize_evidence.py','test_finalize_evidence.py')]
 ops_files += ['docs/items/stat-rounding-20261205/'+f for f in ('RUNTIME-RELEASE.md','prepare_retry_v7_remote.py','start_prepare_retry_v7.py','verify_prepare_retry_v7.py','prepare_retry_status_v7.py','production-paired-v7-prepare-status.json','test_prepare_retry_v7.py','test_verify_prepare_retry_v7.py','retention_extra_v7.py','retention-extra-v7-switch.json','transport-v7.md')]
 ops_files += ['docs/items/stat-rounding-20261205/'+f for f in ('collect_production_v7_v2.py','verify_rounded_production_v1.py','test_collect_production_v7_v2.py','test_verify_rounded_production_v1.py')]
 balance_files=['docs/items/stat-rounding-20261205/balance/current-aa/'+f for f in ('RESULTS.md','matrix-result.json','build-result.json','analyze.py','analysis.json','selected.json','mana-blaze-result.json','controlled-build-result.json','controlled.py','export-result.json','aa-catalog-comparison.json','capture.json','fixture-result.json')]
 wiki_files=['docs/items/stat-rounding-20261205/'+f for f in ('wiki_update.py','test_wiki_update.py','wiki-impact.md','prepare_public_wiki.py','test_prepare_public_wiki.py','check_loot_snapshot.py','test_check_loot_snapshot.py','loot-public-after.json','wiki-review-final.json')]+['wiki/raid_augment_catalog.py']
 files=['tools/item_stat_rounding.py','tools/rounded_item_migration.py','tools/item_scaling_overrides.py','tools/item_stat_contracts.py','tools/dungeon_refresh_contract.py','tools/last_lantern_content.py','server-mods/code/common/dungeon_contract.h','server-mods/code/common/last_lantern_catalog.h','tools/tests/test_item_stat_rounding.py','docs/items/stat-rounding-20261205/README.md','docs/items/stat-rounding-20261205/test_sql.py','docs/items/stat-rounding-20261205/sql-validation.json']+ops_files
 files+=['docs/dungeons/runtime-contract.json']+balance_files+wiki_files
 entries=[dict(root=ROOT.as_posix(),path=f,revision=revision,role=boundary,sha256=sha((ROOT/f).read_bytes())) for f in files]
 data['topics']['item-stat-rounding']=entries
 data['topics']['items']=[e for e in data['topics']['items'] if e['path'] not in files]+entries
 data['topics']['operations']=[e for e in data['topics']['operations'] if e['path'] not in ops_files]+[e for e in entries if e['path'] in ops_files]
 data['topics']['balance']=[e for e in data['topics']['balance'] if e['path'] not in balance_files]+[e for e in entries if e['path'] in balance_files]
 data['topics']['wiki']=[e for e in data['topics']['wiki'] if e['path'] not in wiki_files]+[e for e in entries if e['path'] in wiki_files]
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
