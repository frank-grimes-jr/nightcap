"""Prepare/apply an exact reviewed installed-knowledge patch; no server access."""
import argparse,difflib,hashlib,json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
FILES=['server-mods/code/zone/effects.cpp','server-mods/code/zone/special_attacks.cpp',
       'config/classic-stock-stats.json','tools/classic_stock_stats.py','tools/thj_stock_scaling.py',
       'tools/item_scaling_overrides.py','tools/tests/test_fast_healing.py',
       'tools/tests/test_monk_combat_reuse.py','tools/tests/test_classic_stock_stats.py',
       'docs/balance/classic-20261204/README.md','docs/balance/classic-20261204/QA.md',
       'docs/balance/classic-20261204/native/final-summary.json',
       'docs/balance/classic-20261204/item-policy-summary.json',
       'docs/balance/classic-20261204/local/boot_config.py',
       'docs/balance/classic-20261204/local/runtime.py',
       'docs/balance/classic-20261204/local/test_boot_config.py',
       'docs/balance/classic-20261204/release/release.py',
       'docs/balance/classic-20261204/release/isolated.py']
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');a=p.parse_args()
    skill=Path('C:/Users/verre/.codex/skills/nightcap-development')
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    status=json.loads((HERE/'release-status.json').read_bytes())
    boundary=status['knowledge_boundary']
    section='''## Classic rounded progression · December 4, 2026

Source: E:/EQ_Local_Dev/_worktrees/classic-balance-20261204; docs/balance/classic-20261204/.
Only verified stock definitions receive the approved five-field policy: 702 families,
2614 definitions. Positive HP/mana/HA/SD round up to multiples of five. Original
WIS/INT roles gain bounded healing/spell stats; missing role-appropriate pools gain
floors. Original stock STR>=5 receives hSTR floors5/5/10/10, preserving stronger
values. Custom definitions, weapon ratios, effects, sockets, AA ranks and encounters
are unchanged. No blanket skill/proc multiplier and no claim of build parity.

Original player direct Light Healing (17) uses max(existing item bonus, floor(HA*125/100));
Minor (200) keeps100%. Greater (15), Healing (12), other/custom IDs, procs/clicks,
periodic and excluded sources retain their formulas and eligibility. Heroic WIS
and critical ordering stay unchanged. Held qualifying classes enable trained Kick;
held Berserker receives existing Frenzy extra-round rolls in both client paths.
Preserve skill caps, Monk routing, shared timers and the explicit riposte exclusion.

Durable config/classic-stock-stats.json overlays the pinned historical stock model.
Complete old or approved vectors are accepted; unrelated drift is rejected. Never
rebaseline tier math from improved Normal rows. Fresh bootstrap applies the authored
overlay last; active forge/loot use DB/cache definitions. Unlisted later-era stock
is unchanged; Classic-origin authored rewards retain their stats after era unlock.

Validation: actual-method healing sweep HA0..750,21 combat-handler tests, guarded
full-row SQL forward/rollback/idempotence/drift faults.1910 fresh native processes
verify Greater780 same-gear cells, Paladin procs, sympathetic once5% capped48,
base750/Hunt+30 caps and strongest Dodging10. Full AI arenas preserve deaths and
timeouts; they exclude human movement/room execution and are not player acceptance.

Pair production cc1 baseline with zonea9f55235; separate LocalDev a265 baseline
with zone9010d5d2. Only two translation units changed; remaining142 inputs retained.
Apply guarded SQL plus matching rebuilt item cache during whole-runtime maintenance;
no new rule, spell, world or signed-client update. Retain Item Attunement ownership
and the current signed client. Local preimages preserve existing click differences
on610215/610338; they do not prove production click parity. Never replay activation
or restore old player snapshots. Local memory-only world Lock does not survive boot:
use the reviewed stopped-only temporary locked config and restore exact original
bytes and uid/gid/mode before explicit Unlock. The backup is root-private; restore
through an explicit root helper. Test readability as the actual runtime UID/GID,
not just root. Recovery stays closed and uses separate evidence.

STATUS_BOUNDARY

'''.replace('STATUS_BOUNDARY',boundary)
    changes={}
    for name in ('balance.md','items.md'):
        target=skill/'references'/name;old=target.read_text(encoding='utf8')
        old=re.sub(r'## Classic rounded progression · December 4, 2026\n.*?(?=\n## |\Z)','',old,flags=re.S)
        if name=='balance.md':
            # Replace superseded fast-heal section; retain distinct historical systems.
            old=re.sub(r'## Fast direct heals[^\n]*\n.*?(?=\n## |\Z)','',old,flags=re.S)
        changes[target]=section+old.lstrip()
    target=skill/'references/operations.md';old=target.read_text(encoding='utf8')
    heading='## LocalDev admission across a restart · December 4, 2026'
    old=re.sub(re.escape(heading)+r'\n.*?(?=\n## |\Z)','',old,flags=re.S)
    changes[target]=heading+'''\n\nWorld RPC Lock is memory-only. The reviewed Classic balance LocalDev operator
hash-guards the original private config while the runtime is stopped, writes a
temporary server.world.locked="true", verifies a locked zero-player boot, restores
the exact original bytes and uid/gid/mode, then explicitly Unlocks. Root-created
mode0600 files cannot be read by runtime UID1000. Use boot_config.py, its private
backup and explicit root restore, and real nonroot readability tests. Inspect both
Docker log streams. Never assume a pre-stop RPC
Lock protects the new world process. An uncertain transition stays closed and
uses separate recovery evidence; never replay activation or restore player data.
Source/tests: docs/balance/classic-20261204/local/ in the Classic balance worktree.
Production uses its separate gateway drain and stopped-backup lifecycle. Large
disposable rehearsals must respect measured root/archive headroom and never prune
unrelated releases to pass a fixed threshold.\n\n'''+old.lstrip()
    target=skill/'references/sources.json';data=json.loads(target.read_bytes())
    entries=[dict(root=ROOT.as_posix(),path=n,revision=revision,role=boundary,sha256=sha((ROOT/n).read_bytes())) for n in FILES]
    data['topics']['classic-balance']=entries
    data['topics']['fast-healing']=entries
    for topic in ('balance','items','classic-equipment'):
        replacements={e['path']:e for e in entries}
        data['topics'][topic]=[replacements.get(e['path'],e) for e in data['topics'][topic]]
    ops=[e for e in entries if '/local/' in e['path'] or '/release/' in e['path']]
    paths={e['path'] for e in ops}
    data['topics']['operations']=[e for e in data['topics']['operations'] if e['path'] not in paths]+ops
    data['observed_revisions']['classic_balance_20261204']=revision+'; '+boundary
    changes[target]=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    plan=[dict(path=str(k),before=sha(k.read_bytes()),after=sha(v.encode())) for k,v in changes.items()]
    pin=HERE/'skill-patch-plan.json'
    if a.apply:
        assert json.loads(pin.read_bytes())==plan,'Installed knowledge or source drift; re-review'
        for k,v in changes.items():k.write_bytes(v.encode())
        print('Installed reviewed knowledge patch')
    else:
        patch=''.join(''.join(difflib.unified_diff(k.read_text(encoding='utf8').splitlines(True),v.splitlines(True),fromfile=str(k),tofile=str(k))) for k,v in changes.items())
        (HERE/'nightcap-skill.patch').write_text(patch,encoding='utf8');pin.write_text(json.dumps(plan,indent=2)+'\n',encoding='utf8')
        print('Prepared exact installed knowledge patch')
if __name__=='__main__':main()
