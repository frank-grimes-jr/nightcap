"""Prepare exact installed-knowledge updates from the terminal production proof."""
import difflib
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SKILL = Path('C:/Users/verre/.codex/skills/nightcap-development')
OUT = ROOT / 'artifacts/item-attunement-visible-20261204/knowledge'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def section(text, marker, replacement):
    start = text.index(marker)
    match = re.search(r'^## ', text[start + len(marker):], re.M)
    end = start + len(marker) + match.start() if match else len(text)
    return text[:start] + replacement.rstrip() + '\n\n' + text[end:]


def main():
    proof = json.loads((HERE / 'ops/production-verified.json').read_bytes())
    assert proof['workers'] == 12 and not any(proof['errors'].values())
    assert proof['binaries']['zone'].startswith('79fe4d56') and proof['gateway_open']
    OUT.mkdir(parents=True, exist_ok=True)
    base = ROOT.as_posix()
    location = base + '/docs/releases/item-attunement-visible-20261204/'
    refs = SKILL / 'references'
    texts = {name: (refs / name).read_text(encoding='utf-8')
             for name in ('items.md', 'operations.md', 'wiki.md', 'sources.json')}
    old = dict(texts)
    items = texts['items.md']
    start = items.index('### Item Attunement AA')
    end = items.index('\n## ', start)
    current = items[start:end]
    current = current.replace('### Item Attunement AA · deployed after AC/STR',
                              '### Item Attunement AA · RoF2 visibility corrected December 4')
    current = current.replace('Source feature/aa-item-experience in E:/EQ_Local_Dev/_worktrees/aa-item-experience.',
                              'Source feature/item-attunement-visible in ' + base + '.')
    current = current.replace('family30202/rank50001/string50001', 'family30202/rank49998/string50001')
    current = current.replace('all17classes and17deities.', 'all17server classes and17deities.')
    mark = current.index('Main1e39f8598')
    current = current[:mark] + (
        'The owner reported the original RoF2 list missing on Palwar. Its native AA window\n'
        'enumerates only0..49998; oldrank50001 was unreachable. Type1 selects General;\n'
        'the original type3 selected Class. Newrank49998/type1 retains family30202 and\n'
        'all signed SID50001 text. The SHA-pinned x86 listing regression reproduces red\n'
        'and green using actual loop, tab and class instructions; no protected client\n'
        'is launched or edited. Stock native class17 display remains a separate boundary.\n\n'
        'Production zone79fe4d56/imagef3ae1425 deploys over exactly reproduced Classic\n'
        'balance a9f55235;143/144 native inputs remain. All12mapped worker identities\n'
        'and zero errors/restarts, fresh stopped backup and preserved saved-state/market,\n'
        'rules, quests, caches, other binaries/services and signed channel341dd996 verify.\n'
        'Both old/new allocations had zero ownership and no content/history collisions;\n'
        'the operator checks again while stopped. After any49998unlock, retain a compatible\n'
        'catalog for recovery. No SQL migration or new client publication. Reconnect and\n'
        'reset AA filters/Recommended to find General. Existing game2026120301 text stays\n'
        'paired. LocalDev remains on its separate Classic build without this AA.\n'
        'Visible purchase, training, relog and combined-build acceptance stay OPEN.\n'
        'Source, actual-client red/green, native build,29Windows+29Linux rollout checks,\n'
        'operator, storage refusal/recovery and verified production receipt: ' + location + '\n'
        'Wiki sources are corrected; public publication remains pending.\n')
    texts['items.md'] = items[:start] + current.rstrip() + '\n' + items[end:]
    texts['operations.md'] = section(texts['operations.md'],
        '## Current native baseline · Item Attunement after AC/STR',
        '## Current native baseline · Item Attunement RoF2 visibility correction\n\n'
        'Main5c382efc, image' + proof['image'] + ', zone' + proof['binaries']['zone'] + '. '
        'Twelve stable mapped workers, zero native/quest/database errors and open admission verify. '
        'Preserves the currently deployed Classic balance a9f55235; do not build from the older cc1 baseline. '
        'Rank49998/type1 fixes the native RoF2 enumeration/tab defect; family30202/SID50001 and signed '
        'channel341dd996/game2026120301 remain. Both abandoned50001 and replacement49998 allocations '
        'were unowned and collision-free, rechecked after the clean stop. After any replacement ownership '
        'use a catalog-compatible forward recovery. LocalDev is unchanged. Owner visible QA remains open.\n\n'
        'V1 preflight refused disk headroom without changing services. Its eight files are hash-retained '
        'on the distinct mounted archive. V2 stages there and reuses the verified immutable image without '
        'a rebuild/tag fallback, rechecks native hashes/dependencies/crypto and measures1200MiB immediately '
        'before admission changes. Fresh stopped backup goes to the archive;1GiB runtime floor remains. '
        'Never prune unrelated releases, replay activation, restore players or assume rollback is safe '
        'after rank ownership. Exact receipts, reviewed operator and QA: ' + location)
    texts['wiki.md'] = section(texts['wiki.md'],
        '## Item Attunement',
        '## Item Attunement · RoF2 visibility corrected, wiki sources unpublished\n\n'
        'Production79fe4d56 fixes the absent original-client list entry with rank49998/type1. '
        'Existing signed text and one-point conversion remain. Player acceptance stays open. '
        'The current source updates Item upgrades discovery/reset-filter instructions, Features/Multiclass '
        'source provenance and Recent changes; item/zone catalogs, prices, XP rates, Home and commands '
        'have no mechanic changes. Preserve concurrent Classic balance and Raid notes. '
        'The earlier unpublished AA package predates this fix: rebase on the actual public predecessor '
        'and revalidate before publication. The public site is not updated by this server deployment. '
        'Historical October24 refresh drift stays REVIEW REQUIRED. Scope/tests/evidence: ' + location)
    data = json.loads(texts['sources.json'])
    rows = data['topics']['item-attunement']
    added = [str(p.relative_to(ROOT)).replace('\\', '/') for p in (
        HERE / 'README.md', HERE / 'build.py', HERE / 'build.json', HERE / 'approved.patch',
        HERE / 'verification.json', HERE / 'headroom-review.json', HERE / 'preflight-v1-retained.json',
        HERE / 'ops/control.py', HERE / 'ops/release.py', HERE / 'ops/test_release.py',
        HERE / 'ops/production-verified.json', HERE / 'wiki-impact.md', HERE / 'wiki-refresh.json',
        HERE / 'update_knowledge.py', ROOT / 'tools/tests/test_item_attunement_list_native.py',
        ROOT / 'eq-client-dll/tests/aa-item-attunement-list-native.cpp')]
    known = {row['path'] for row in rows}
    rows += [dict(path=name, role='Reviewed RoF2 visibility fix, native regression or operational evidence')
             for name in added if name not in known]
    for row in rows:
        row['root'] = base
        row['revision'] = '5c382efc plus reviewed verified RoF2 visibility correction; owner QA and public wiki publication open'
        row['sha256'] = digest((ROOT / row['path']).read_bytes())
    texts['sources.json'] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    plan, patch = [], []
    for name, text in texts.items():
        target = refs / name
        after = text.encode('utf-8')
        (OUT / name).write_bytes(after)
        plan.append(dict(target=str(target), prepared=str(OUT / name),
                         before=digest(target.read_bytes()), after=digest(after)))
        patch += list(difflib.unified_diff(old[name].splitlines(True), text.splitlines(True),
                                          fromfile=str(target), tofile=str(target)))
    (HERE / 'installed-skill.patch').write_text(''.join(patch), encoding='utf-8', newline='\n')
    (HERE / 'skill-plan.json').write_text(json.dumps(plan, indent=2) + '\n', encoding='utf-8')
    print('Prepared four exact installed reference updates and', len(rows), 'reviewed source entries.')


if __name__ == '__main__':
    main()
