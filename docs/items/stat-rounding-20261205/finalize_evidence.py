"""Record verified evidence only. Validate every input before any document write."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DELTA = 'e49a47ba8f0f845341b23c0a5698176b244cb93b'
AA_SOURCE = '32313f239e7a385b71d6095b8b42b5d07689904a'
AA_EVIDENCE = '7339d404990a5631cfc3f9787888570dc1be65ba'
PACKAGING = '4c4e7ce1a5124e50bbb51ac1eb0ffa5f54934fbc'
AA_ZONE = '1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef'
ROUNDING_HEADING = r'December 5, 2026 · Existing gear rounding[^\n]*'


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def section(text, pattern, replacement, *, append=False):
    """Replace only the named H2 section, never a neighboring AA section."""
    matches = list(re.finditer(r'^## '+pattern+r'\n', text, re.M))
    assert len(matches) <= 1, 'Ambiguous evidence section'
    if not matches:
        assert append, 'Expected evidence section missing: '+pattern
        return text.rstrip()+'\n\n'+replacement.rstrip()+'\n'
    found = matches[0]
    following = re.search(r'^## ', text[found.end():], re.M)
    end = found.end()+following.start() if following else len(text)
    return text[:found.start()]+replacement.rstrip()+ ('\n\n'+text[end:] if end < len(text) else '\n')


def validate(local, prod, prepared, matrix, build, build_sha):
    assert local['native_user_probe_source'] == 'docs/items/stat-rounding-20261205/native_world_probe.py'
    for key in ('native_user_probe_sha256', 'continuation_v2_manifest_sha256',
                'continuation_v2_terminal_sha256', 'continuation_v2_helper_sha256'):
        assert re.fullmatch('[0-9a-f]{64}', local[key]), 'Missing authenticated LocalDev continuation evidence'
    for row, open_key, total, unchanged in (
            (local, 'admission_open', 324798, 107833),
            (prod, 'gateway_open', 324799, 107834)):
        assert row['result'] == 'PASS' and row['workers'] == 12 and row[open_key] is True
        assert row['errors'] == dict(native=0, quest=0, database=0)
        assert row['source'] == DELTA
        cache = row['cache']
        assert (cache['records'], cache['changed'], cache['unchanged']) == (total, 216965, unchanged)
        assert cache['records'] == cache['changed']+cache['unchanged']
        assert cache['native_contract'] == dict(status='PASS', dungeon=441, lantern=128, item_size=1332)
        assert [r['action'] for r in cache['timings']] == ['forward', 'forward', 'rollback', 'forward']
        for check in [cache['checks_before']]+[r['checks'] for r in cache['timings']]:
            assert check['schema'] == 51 and check['content'] == 671
    assert prepared['prepared'] is True and prepared['result'] == 'PASS'
    assert prepared['manifest_sha256'] == prod['manifest_sha256']
    assert prepared['rehearsal'] == prod['cache']
    provenance = prod['source_provenance']
    assert provenance['rounding_delta_source'] == DELTA
    assert provenance['baseline_source'] == AA_SOURCE
    assert provenance['baseline_evidence_source'] == AA_EVIDENCE
    assert provenance['packaging_source'] == PACKAGING
    assert re.fullmatch('[0-9a-f]{40}', provenance['capture_source'])
    assert prepared['source_provenance'] == provenance
    assert prod['source_semantics'] == 'source identifies reviewed rounding delta; baseline_source identifies retained AA native base'
    assert prod['aa_catalog_preservation']['status'] == 'PASS'
    assert re.fullmatch('[0-9a-f]{40}', prod['main'])
    assert matrix['status'] == 'PASS' and matrix['complete'] is True
    cases = matrix['cases']
    assert len(cases) == len(set(cases)) == matrix['count'] == matrix['expected_count'] == 36
    assert all(c.startswith(('before-', 'after-')) for c in cases)
    before = {c.removeprefix('before-') for c in cases if c.startswith('before-')}
    after = {c.removeprefix('after-') for c in cases if c.startswith('after-')}
    assert before == after and len(before)*2 == len(cases), 'Incomplete current-AA pairs'
    assert sum(c.endswith('-direct') for c in before) == 3
    assert sum(not c.endswith('-direct') for c in before) >= 9
    assert build['status'] == 'PASS' and build['wrong_directory_refused'] is True
    assert build['baseline_zone'] == matrix['baseline_zone'] == AA_ZONE
    assert matrix['build_receipt_sha256'] == build_sha
    assert matrix['diagnostic_zone_sha256'] == build['diagnostic_zone']
    assert re.fullmatch('[0-9a-f]{64}', matrix['selected_input_sha256'])


def render(root, here, local, prod, matrix, refs):
    count = matrix['count']
    boundary = (
        'Deployed to LocalDev and production after paired native reward-contract tests, '
        'forward/replay/rollback rehearsals, full typed-cache/content checks and independent '
        'post-open verification. Both runtimes have 12 verified workers, open admission and '
        'zero checked native/quest/database errors. The 420 pre-AA combat cases are historical '
        f'evidence; a separate {count}-case current-AA matrix completed against the AA shipping '
        'baseline, with outcomes and limitations retained in its report. Production preserves '
        'the current AA world, loader, client and character data. Player acceptance and public '
        'wiki publication remain open.')
    evidence = (
        'See `local-verified.json`, `ops/production-verified.json`, '
        '`production-paired-v7-prepare-status.json` and '
        '`balance/current-aa/matrix-result.json` / `balance/current-aa/RESULTS.md`. '
        'Each environment changed 216,965 definitions. LocalDev verified 324,798 cache records '
        '(107,833 unchanged); production verified 324,799 (107,834 unchanged), retaining the '
        'additional AA-release item. These are separate environment receipts, not identical '
        'cache snapshots. `balance/RESULTS.md` retains the historical pre-AA measurements. '
        'No universal build parity, all-content solo or player-acceptance claim is made.')
    provenance = ('Source roles remain distinct: rounding delta `'+DELTA+'`; retained AA native '
        'base `'+AA_SOURCE+'`; live AA evidence `'+AA_EVIDENCE+'`; reviewed packaging `'+PACKAGING+'`.')
    updates = {}
    status = read(here/'release-status.json')
    status.update(boundary=boundary, feature=DELTA, dev=refs['dev'], test=refs['test'], main=prod['main'],
                  source_provenance=prod['source_provenance'], historical_native_cases=420,
                  current_aa_native_cases=count,
                  local_cache=dict(records=324798, changed=216965, unchanged=107833),
                  production_cache=dict(records=324799, changed=216965, unchanged=107834),
                  local_runtime='verified PASS; 12 workers; admission open',
                  production_runtime='verified PASS on retained AA baseline; 12 workers; gateway open')
    updates[here/'release-status.json'] = json.dumps(status, indent=2)+'\n'
    path = here/'README.md'
    text = path.read_text(encoding='utf8').replace('Candidate; not deployed.',
        'Installed and independently verified on LocalDev and production. Player acceptance remains open.')
    updates[path] = section(text, 'Completed release evidence',
        '## Completed release evidence\n\n'+boundary+'\n\n'+evidence+'\n\n'+provenance, append=True)
    path = root/'CHANGES.md'
    changes = ('## December 5, 2026 · Existing gear rounding deployed\n\n'
        'Positive AC, HP, mana, healing, spell damage, seven attributes and twelve heroics on '
        'stock/custom gear and augments round upward to multiples of five. Zero, negative, '
        'native-boundary and legacy-overflow values remain; weapon damage/delay, effects, '
        'percentages and inventory identity are preserved. The original data-only attempt '
        'safely held and was recovered; its activation must not be replayed. Exact dungeon '
        'and Last Lantern guards now pair the rounded data with matching zone binaries.\n\n'
        +boundary+' [Scope and evidence](docs/items/stat-rounding-20261205/README.md).')
    updates[path] = section(path.read_text(encoding='utf8'), ROUNDING_HEADING, changes)
    path = root/'docs/status.md'
    updates[path] = section(path.read_text(encoding='utf8'), ROUNDING_HEADING,
        '## December 5, 2026 · Existing gear rounding deployed\n\n'+boundary+
        ' [Scope and player checks](items/stat-rounding-20261205/README.md).')
    path = root/'docs/milestones/phase-20261205-item-stat-rounding-report.md'
    text = path.read_text(encoding='utf8').replace('The candidate changes216965of269661',
        'The release changes 216,965 of 269,661').replace(
        'Runtime verification is a separate gate. Source is on dev/test;\nmain and runtime deployment status live in the release-status record.',
        'Independent runtime verification passed; exact source roles and runtime receipts remain in the release-status record.')
    updates[path] = section(text, 'Completed release evidence',
        '## Completed release evidence\n\n'+boundary+'\n\n'+evidence+'\n\n'+provenance, append=True)
    return updates


def main():
    if not __debug__:
        raise RuntimeError('Evidence assertions must remain enabled')
    local = read(HERE/'local-verified.json')
    prod = read(HERE/'ops/production-verified.json')
    prepared = read(HERE/'production-paired-v7-prepare-status.json')
    matrix_path = HERE/'balance/current-aa/matrix-result.json'
    build_path = matrix_path.with_name('build-result.json')
    matrix, build = read(matrix_path), read(build_path)
    assert matrix_path.with_name('RESULTS.md').is_file(), 'Current-AA outcome/limitation report missing'
    validate(local, prod, prepared, matrix, build, sha(build_path))
    refs = {name:subprocess.check_output(['git','rev-parse','origin/'+name], cwd=ROOT, text=True).strip()
            for name in ('dev', 'test')}
    updates = render(ROOT, HERE, local, prod, matrix, refs)
    for path, text in updates.items():
        path.write_text(text, encoding='utf8')
    print('Recorded independently verified deployment and current-AA matrix; player QA and public wiki publication remain open')


if __name__ == '__main__':
    main()
