"""Prepare an exact installed-skill patch; apply only against reviewed preimages."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT/'docs/releases/item-attunement-20261203'
FILES = ['server-mods/code/common/item_xp_aa.h', 'server-mods/code/common/item_xp_inventory.h',
         'server-mods/code/common/nightcap_aa_policy.h', 'server-mods/code/zone/aa.cpp',
         'server-mods/code/zone/advanced_loot_inventory.cpp', 'server-mods/code/zone/advanced_loot_inventory.h',
         'config/aa-policy.json', 'tools/aa_tbs_policy.py', 'tools/item_xp_aa_client.py',
         'tools/tests/test_item_xp_aa.py', 'tools/tests/test_item_xp_aa_database.py',
         'tools/tests/test_item_xp_native.py', 'tools/tests/fixtures/item_xp_award.cpp',
         'tools/tests/test_aa_cooldown_identity.py', 'docs/releases/item-attunement-20261203/README.md',
         'docs/releases/item-attunement-20261203/build.json']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def replacements(skill, revision):
    content = {}
    source = skill/'SKILL.md'
    old = source.read_text(encoding='utf-8')
    anchor = '| Power Source item XP candidate | [Items and economy](references/items.md) / `item-xp` |'
    assert old.count(anchor) == 1
    line = '| Item Attunement AA converts points to training XP | [Items and economy](references/items.md) / `item-attunement` |'
    assert line not in old
    content[source] = old.replace(anchor, anchor+'\n'+line)

    source = skill/'references/items.md'
    old = source.read_text(encoding='utf-8')
    anchor = '## Character sale recovery'
    assert old.count(anchor) == 1
    text = '''### Item Attunement AA candidate · December 3

Source feature/aa-item-experience in E:/EQ_Local_Dev/_worktrees/aa-item-experience.
Native family30202/rank50001/string50001 adds one free-to-unlock General AA for
all17classes and17deities. Each activated use permanently spends1unspent point.
Normal XP is ceil(actual current-level span / clamped positive
AA:LevelBasedPointsPerLevel), then existing item-XP normalization/advancement.
Allocation/passive/storage-unit/rate multipliers do not multiply the conversion.
Invalid/final/ineligible items and unavailable points cost nothing; intermediate
carry remains, final-quality overflow is lost. Expended accounting preserves
conversion costs through AA refunds/class release. No real cooldown.

common/item_xp_aa.h rejects IDs/first-rank/dangling-next collisions before catalog
insertion. Exact compiled policy, zone/aa.cpp earned dispatcher and wire reuse1
pair with four new signed dbstr keys from tools/item_xp_aa_client.py. Spell8 is
presentation only. No content SQL, rule, item/spell cache, quest or DLL change.
Pair a current-source linked zone and signed text; retain existing same-zone
training-display client fix. Full EQ exit/launcher Play. Never use AA reload to
install C++. Keep native catalog resolution on rollback after rank ownership;
disable the existing training rule to stop conversions. Never restore players.

Private ApplyItemExperience shares the original item award path and preserves its
two-argument combat ABI. One autocommit InnoDB joined UPDATE checkpoints item,
session wallet, normal/partial AA XP and permanent expenditure. Exact durable
spent/expended and complete saved-item predicates reject drift/replay. Both table
engines, no triggers and no ambient transaction are checked before mutation.
No full profile save or retry. Publish memory/Points then Stats after acknowledgment;
uncertain write/publication quarantines and suppresses stale saves. As in canonical
AA purchases, one connected session owns pending earnings/quest wallet debits;
wallet-only administrative edits must be offline. Duplicate sessions unsupported.

tools/tests/test_item_xp_aa.py, test_item_xp_native.py and fixture execute policy and
actual native award faults. test_item_xp_aa_database.py passes synthetic disposable
MariaDB10.11 success/replay/item/accounting drift, pending wallet changes, XP
checkpoint, transaction rollback and late CHECK failure. AA cooldown/eligibility
regressions and both full changed translation units pass. Independent review
resolved collision and persistence findings. No linked release/installation,
signed delivery, dev/test promotion, public wiki publication or owner native/
combined-build balance acceptance. Exact proof, rollout boundaries and QA:
docs/releases/item-attunement-20261203/. Four wiki articles are staged Not released
against the retained November27 public source; historical refresh backlog remains.
Context topic item-attunement pins this candidate separately from deployed training.

'''
    content[source] = old.replace(anchor, text+anchor)

    source = skill/'references/sources.json'
    manifest = json.loads(source.read_text(encoding='utf-8'))
    label = revision+'; Item Attunement source/automated QA candidate, not deployed or owner accepted'
    entries = [{'root': ROOT.as_posix(), 'path': name, 'revision': label,
                'role': 'Reviewed Item Attunement implementation, tests or candidate evidence',
                'sha256': sha((ROOT/name).read_bytes())} for name in FILES]
    manifest['topics']['item-attunement'] = entries
    reviewed = {entry['path']: entry for entry in entries}
    for index, entry in enumerate(manifest['topics']['item-xp']):
        if entry['path'] in reviewed:
            manifest['topics']['item-xp'][index] = reviewed[entry['path']]
    manifest['observed_revisions']['item_attunement_candidate_20261203'] = label
    content[source] = json.dumps(manifest, ensure_ascii=False, indent=2)+'\n'
    return content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skill-root', type=Path, default=Path('C:/Users/verre/.codex/skills/nightcap-development'))
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    proposed = replacements(args.skill_root, revision)
    plan = [{'path': str(path), 'before': sha(path.read_bytes()), 'after': sha(text.encode('utf-8'))}
            for path, text in proposed.items()]
    path = EVIDENCE/'skill-patch-plan.json'
    if args.apply:
        assert json.loads(path.read_text()) == plan, 'Skill/revision drift; review and prepare a new exact patch'
        for target, text in proposed.items():
            target.write_bytes(text.encode('utf-8'))
        print('Updated installed Nightcap skill and reviewed fingerprints')
    else:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        patch = ''.join(''.join(difflib.unified_diff(target.read_text(encoding='utf-8').splitlines(True),
            text.splitlines(True), fromfile=str(target), tofile=str(target), n=0)) for target, text in proposed.items())
        (EVIDENCE/'nightcap-skill.patch').write_text(patch, encoding='utf-8')
        path.write_text(json.dumps(plan, indent=2)+'\n')
        print('Prepared exact skill patch; installation pending')


if __name__ == '__main__':
    main()
