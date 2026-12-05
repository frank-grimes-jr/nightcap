"""Prepare exact installed references from verified full-wallet release evidence."""
import difflib
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SKILL = Path('C:/Users/verre/.codex/skills/nightcap-development')
OUT = ROOT / 'artifacts/item-attunement-all-20261204/knowledge'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def replace_section(text, marker, replacement):
    start = text.index(marker)
    match = re.search(r'^## ', text[start + len(marker):], re.M)
    end = start + len(marker) + match.start() if match else len(text)
    return text[:start] + replacement.rstrip() + '\n\n' + text[end:]


def main():
    proof = json.loads((HERE / 'ops/production-verified.json').read_bytes())
    hosted = json.loads((HERE / 'client/hosted-verification.json').read_bytes())
    assert proof['workers'] == 12 and proof['gateway_open'] and not any(proof['errors'].values())
    assert proof['binaries']['zone'].startswith('17ee7fc2')
    assert proof['channel_sha256'] == hosted['channel_sha256']
    assert hosted['release'] == 2026120401 and hosted['managed_files'] == 150 and hosted['hosted']
    OUT.mkdir(parents=True, exist_ok=True)
    refs = SKILL / 'references'
    old = {name: (refs / name).read_text(encoding='utf-8')
           for name in ('items.md', 'operations.md', 'wiki.md', 'sources.json')}
    texts = dict(old)
    base = ROOT.as_posix()
    location = base + '/docs/releases/item-attunement-all-20261204/'
    texts['items.md'] = replace_section(texts['items.md'], '### Item Attunement AA',
        '### Item Attunement AA · all unspent points in one activation\n\n'
        'The owner confirmed original RoF2 General-list visibility on Palwar, then requested '
        'one click spending the full unspent AA wallet without confirmation. Family30202, '
        'rank49998, SID50001, type1 General and the free single-rank unlock remain. The '
        'stock window enumerates only0..49998; never restore the unreachable50001 allocation '
        'or type3 Class placement. Stock primary-class17 display is a separate boundary.\n\n'
        'AttuneItem snapshots GetPP().aapoints as uint32; GetAAPoints() returns signed int '
        'and must not narrow this snapshot. ExperienceForPoints multiplies the unchanged '
        'ceil(current-level normal-XP span / clamped positive AA:LevelBasedPointsPerLevel) '
        'by all points with uint64 overflow protection. Existing item normalization and '
        'bounded tier advancement apply once; no per-point loop, dialog, amount entry or '
        'queue. AA allocation/passive/storage/rate multipliers do not multiply conversion. '
        'Valid training spends all points even when final-quality excess is lost. Empty, '
        'invalid, ineligible or already-final items, zero points and overflow spend nothing. '
        'Partial AA XP stays. No real cooldown or refund of converted points.\n\n'
        'Private ApplyItemExperience takes the exact uint32 debit snapshot; zero retains '
        'the original two-argument combat award ABI and free combat training. Require '
        'matching session wallet and enough uint32 room in both spent counters. One '
        'autocommit InnoDB joined inventory/character_data UPDATE sets wallet0, adds all '
        'points to spent and expended, and checkpoints normal/partial AA XP and the complete '
        'item. Guard durable counters and every saved item field except regenerated runtime '
        'GUID; preserve metadata/augments/dye/ornaments/binding. Check engines, triggers and '
        'transaction mode first. Publish memory and Points/Stats only after acknowledgment; '
        'uncertain write or publication quarantines and suppresses stale saves. No retry '
        'or full profile save. Pending wallet earnings remain session-owned as in canonical '
        'AA purchases; wallet-only admin edits must be offline.\n\n'
        'Actual native fixture covers3/55/fulluint32 wallets, exact XP, repeat0, counter '
        'overflow, wallet mismatch, metadata/lore and write/publication faults. Generated '
        'SQL passes9disposable MariaDB cases including replay, rollback, late CHECK, item '
        'and counter drift, both directions of pending wallet, and UINT32_MAX. Native '
        'original-client listing and22cooldown checks pass. Full source-paired candidate '
        '17ee7fc2 reproduces shipping79fe4d56 and retains142/144inputs; Classic balance '
        'and the prior visibility correction remain.\n\n'
        'Production image906dbf29/zone17ee7fc2 has12stable workers, zero errors and open '
        'admission. Fresh stopped backup, closed AA ownership/wallet/XP hashes, saved-state/'
        'market, rules, runtime files, caches, other binaries/services and pairing verify. '
        'Signed game2026120401/channel0102cc8e changes only50001/type4;149assets/URLs remain '
        'and all150HTTPS files verify. Fully exit EQ and normal launcher Play: an already '
        'running RoF2 process can retain stale one-point text. LocalDev is unchanged. '
        'Owner list visibility is accepted; bulk training/relog and combined-build acceptance '
        'remain OPEN. Operator tests32Windows+32Linux, publisher20Linux, signed pair and '
        'reviewed source/evidence: ' + location + '\n'
        'Wiki source is updated, public publication pending. Use the current full-wallet '
        'operator, not older zero-owner allocation/visibility rollouts. Never replay '
        'activation, restore players or refund conversions; recovery needs a reviewed '
        'catalog/accounting-compatible forward release with matching signed text.')
    texts['operations.md'] = replace_section(texts['operations.md'],
        '## Current native baseline · Item Attunement RoF2 visibility correction',
        '## Current native baseline · Item Attunement full-wallet activation\n\n'
        'Main346d31975; image' + proof['image'] + '; zone' + proof['binaries']['zone'] + '. '
        'Twelve stable mapped workers, zero native/quest/database errors and open admission '
        'verify. The full-wallet/no-confirmation behavior preserves current Classic balance '
        'and General rank49998 ownership. No schema/rule/cache/quest/world migration. '
        'Signed game2026120401/channel0102cc8e updates one description line and preserves '
        '149assets/URLs; all150hosted files verify. Fully close EQ/launcher Play for new text. '
        'LocalDev is unchanged; owner bulk-training QA remains open.\n\n'
        'Stage/context/backups use the verified distinct mounted archive. Preflight image '
        'and immediate admission gates measure1200MiB root free; retain1GiB after stopped '
        'backup. Hold deployment/GM locks, drain and stop the entire runtime cleanly, '
        'then snapshot all earned AA and wallet/XP hashes. Existing49998owners are allowed; '
        'abandoned50001 is forbidden. Recheck closed progression before selection, after '
        'boot and after final runtime verification immediately before opening. Publish '
        'paired text while closed. After15second worker-identity checks, re-pin observed '
        'channel to publication receipt and manifest. Preserve saved-state/market, compiled '
        'contract, rules, runtime files, caches, other binaries/services. Forward-only '
        'recovery retains progress, spending and signed pairing; never replay activation '
        'or restore old players/channel. Exact operator, backup, receipts and QA: ' + location)
    texts['wiki.md'] = replace_section(texts['wiki.md'], '## Item Attunement',
        '## Item Attunement · full-wallet sources, public wiki unpublished\n\n'
        'The owner confirmed the General entry and requested all unspent points in one '
        'click without confirmation. Production17ee7fc2 and signed text2026120401 are '
        'verified; bulk player acceptance stays open. Four source articles are current: '
        'Features, Multiclass, Item upgrades and Recent changes. Explain whole-wallet '
        'spending, permanent expenditure, unchanged per-point XP, no charge for invalid '
        'training and loss of final-quality excess. Fully exit EQ/Play before testing '
        'the new description; reconnect alone can keep the old cached text. Home, commands, '
        'generated item/zone catalogs, prices and tuning values have no mechanic changes. '
        'Preserve Classic/Raid notes and historical October24 refresh backlog. Public '
        'publication is not part of server deployment; earlier unpublished AA packages '
        'must be rebased on actual current public source and revalidated. Review/tests: '
        + location)
    data = json.loads(texts['sources.json'])
    rows = data['topics']['item-attunement']
    extras = [p for p in HERE.rglob('*') if p.is_file() and p.name in {
        'README.md', 'build.py', 'finish_build.py', 'build.json', 'approved.patch',
        'verification.json', 'control.py', 'release.py', 'test_release.py',
        'production-verified.json', 'candidate.json', 'hosted-verification.json',
        'publish.py', 'test_publish.py', 'wiki-impact.md', 'wiki-refresh.json', 'update_knowledge.py'}]
    extras += [ROOT / 'tools/prepare_item_attunement_all_client.py',
        ROOT / 'eq-launcher/cmd/item-attunement-all-release-prepare/main.go',
        ROOT / 'eq-launcher/cmd/item-attunement-all-release-verify/main.go',
        ROOT / 'docs/adr/0079-item-attunement-aa.md']
    known = {row['path'] for row in rows}
    for path in sorted(extras):
        name = path.relative_to(ROOT).as_posix()
        if name not in known:
            rows.append(dict(path=name, role='Reviewed full-wallet activation, regression, pairing or verified operational evidence'))
            known.add(name)
    for row in rows:
        row['root'] = ROOT.as_posix()
        row['revision'] = '346d31975 plus reviewed full-wallet deployment/client evidence; visibility accepted, bulk player QA and wiki publication open'
        row['sha256'] = digest((ROOT / row['path']).read_bytes())
    texts['sources.json'] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    plan, patch = [], []
    for name, text in texts.items():
        target = refs / name
        raw = text.encode('utf-8')
        (OUT / name).write_bytes(raw)
        plan.append(dict(target=str(target), prepared=str(OUT / name),
                         before=digest(target.read_bytes()), after=digest(raw)))
        patch.extend(difflib.unified_diff(old[name].splitlines(True), text.splitlines(True),
                                         fromfile=str(target), tofile=str(target)))
    (HERE / 'installed-skill.patch').write_text(''.join(patch), encoding='utf-8', newline='\n')
    (HERE / 'skill-plan.json').write_text(json.dumps(plan, indent=2) + '\n', encoding='utf-8')
    print('Prepared four exact installed reference updates and', len(rows), 'reviewed source entries.')


if __name__ == '__main__':
    main()
