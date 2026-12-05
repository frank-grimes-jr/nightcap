"""Record verified evidence only. Validate every input before any document write."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile

import aa_baseline

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DELTA = 'e49a47ba8f0f845341b23c0a5698176b244cb93b'
AA_SOURCE = '32313f239e7a385b71d6095b8b42b5d07689904a'
AA_EVIDENCE = '7339d404990a5631cfc3f9787888570dc1be65ba'
PACKAGING = '4c4e7ce1a5124e50bbb51ac1eb0ffa5f54934fbc'
AA_ZONE = '1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef'
RETRY_SOURCE = '69fcaa3667f4a22e9eba9a51f2900ed0c10dfdf8'
RETRY_HELPER = '5e09a5fa62b11a1108530f870947e7a3daa83096b45e4483bd39daee79a81bde'
RETRY_VERIFIER = '805f3544ca3e20b6296877eccbc56a2519358d30a73c04b60143d427dba5e3d5'
RETRY_FILES = dict(manifest='manifest.json', image_built='image-built.json',
    original_request='prepare-request.json', failed_log='prepare.log', helper='prepare_retry_v7_remote.py',
    request='request.json', started='started.json', terminal='terminal.json', prepared='prepared.json')
ADAPTER_PATH = 'docs/items/stat-rounding-20261205/verify_rounded_production_v1.py'
HISTORICAL_PATH = '/opt/nightcap/releases/augment-audit-20261106-v1/rollout.py'
HISTORICAL_FILES = {'rollout.py':'74405efab6770a17e0b00eb368a39cfa974036e5186df12258ee52c5a8b4aeb1',
    'manifest.json':'9bcb69acbef62ecaecbe6f4983a26621f68eb3dc8f17ef1566aeda30d662bc95',
    'item-preimages.json':'aab03552de59cb5d3ac884a864b2c539d6ae6eefbc90f35fed408a01aa8318e4',
    'zone-preimages.json':'32735e67b1ab8ed970dc3871ca80614e81b89fd71be8091c340a02b64ec73803'}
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


def reviewed_replacement(text, before, after):
    """Replace one reviewed passage, or accept its exact already-finalized form."""
    if before in text:
        assert text.count(before) == 1, 'Ambiguous superseded evidence passage'
        return text.replace(before,after,1)
    assert text.count(after) == 1, 'Reviewed evidence passage changed; inspect before finalizing'
    return text


def finalized_readme(text):
    text = reviewed_replacement(text, 'Candidate; not deployed.',
        'Installed and independently verified on LocalDev and production. Player acceptance remains open.')
    text = reviewed_replacement(text,
        'authoritative. The initial data-only release was held on test: compiled dungeon\n'
        'and Last Lantern reward checks also require matching rounded expectations.\n'
        'The corrected release must pair those native contracts with the item data while\n'
        'preserving the newer AA implementation and signed client.',
        'authoritative. The initial data-only activation held safely on LocalDev because\n'
        'compiled dungeon and Last Lantern reward checks require matching rounded\n'
        'expectations. The completed release pairs those native contracts with the item\n'
        'data and preserves the newer production AA implementation and signed client.')
    text = reviewed_replacement(text,'### Initial test hold','### Initial LocalDev hold')
    text = reviewed_replacement(text,'The first test activation matched','The first LocalDev activation matched')
    return reviewed_replacement(text,
        'The v1 package and receipts remain immutable. Guarded inverse recovery restores\n'
        'the previous item definitions without restoring player snapshots. Native contract\n'
        'regeneration, regression tests and a paired release are required before promotion.\n'
        'See `contract-failure.json` and the eventual recovery/deployment receipts.',
        'The v1 package and receipts remain immutable. Guarded inverse recovery restored\n'
        'the previous item definitions without restoring player snapshots. The subsequent\n'
        'paired release regenerated the strict native contracts, passed their regression\n'
        'tests and completed independent runtime verification. See `contract-failure.json`,\n'
        '`local-verified.json`, `ops/production-verified.json` and `RUNTIME-RELEASE.md`.')


def finalized_milestone(text):
    text = reviewed_replacement(text,'The candidate changes216965of269661\neligible definitions.',
        'The release changes 216,965 definitions among 269,661 eligible LocalDev\n'
        'definitions (269,662 on production, including the unchanged AA ring).')
    return reviewed_replacement(text,
        'Validation completed: six policy tests; ten synthetic MariaDB migration, rollback\n'
        'and atomic-failure cases; stock/bootstrap regressions; independent source review;\n'
        'fifteen wiki checks; 420 native cases; and separate LocalDev/production full-cache\n'
        'forward/replay/rollback rehearsals. Each cache checks 324,798 records, with 216,965\n'
        'changed and 107,833 unchanged. Runtime verification is a separate gate. Source is on dev/test;\n'
        'main and runtime deployment status live in the release-status record.',
        'Validation completed: policy and stock/bootstrap regressions; ten synthetic MariaDB\n'
        'migration, rollback and atomic-failure cases; independent source review; and wiki\n'
        'projection checks. The 420 pre-AA native cases remain historical; a separate\n'
        '36-case current-AA matrix and four controlled Mana Blaze landings retain their\n'
        'outcomes and limitations in\n'
        '`docs/items/stat-rounding-20261205/balance/current-aa/RESULTS.md`.\n\n'
        'Both environments completed isolated forward/replay/rollback/forward rehearsals\n'
        'and independent runtime verification. Each changed 216,965 definitions. LocalDev\n'
        'verified 324,798 cache records (107,833 unchanged); production verified 324,799\n'
        '(107,834 unchanged), including the additional unchanged AA ring. Exact source\n'
        'roles and environment-specific receipts remain in the release-status record.')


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
        'baseline, with outcomes and limitations retained in its report. Four additional controlled '
        'Mana Blaze cases verify native landing and resource scaling; interrupted raid casts '
        'are retained separately. Production preserves '
        'the current AA world, loader, client and character data. Player acceptance and public '
        'wiki publication remain open.')
    evidence = (
        'See `local-verified.json`, `ops/production-verified.json`, '
        '`production-paired-v7-prepare-status.json` and '
        '`balance/current-aa/matrix-result.json`, `balance/current-aa/mana-blaze-result.json` '
        'and `balance/current-aa/RESULTS.md`. '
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
                  current_aa_native_cases=count, current_aa_controlled_landings=4,
                  local_cache=dict(records=324798, changed=216965, unchanged=107833),
                  production_cache=dict(records=324799, changed=216965, unchanged=107834),
                  local_runtime='verified PASS; 12 workers; admission open',
                  production_runtime='verified PASS on retained AA baseline; 12 workers; gateway open')
    updates[here/'release-status.json'] = json.dumps(status, indent=2)+'\n'
    path = here/'README.md'
    text = finalized_readme(path.read_text(encoding='utf8'))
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
    text = finalized_milestone(path.read_text(encoding='utf8'))
    updates[path] = section(text, 'Completed release evidence',
        '## Completed release evidence\n\n'+boundary+'\n\n'+evidence+'\n\n'+provenance, append=True)
    return updates


def validate_blaze(result, build, matrix_sha, build_sha):
    assert result['status']=='PASS' and result['complete'] is True and result['native_damage_landed'] is True
    expected={arm+'-'+profile+'-mana-blaze' for arm in ('before','after') for profile in ('aug-palwarwiz','war-clr-wiz')}
    assert len(result['cases'])==result['count']==result['expected_count']==4 and set(result['cases'])==expected
    assert result['matrix_receipt_sha256']==matrix_sha and result['controlled_build_receipt_sha256']==build_sha
    assert build['status']=='PASS' and result['baseline_zone']==build['baseline_zone']==AA_ZONE
    assert result['diagnostic_zone_sha256']==build['diagnostic_zone']


def validate_bindings(local, prod, matrix, evidence):
    """Bind successful summaries to authenticated packages and real public artifacts."""
    pm, lm = evidence['production_manifest'], evidence['local_manifest']
    assert local['manifest_sha256'] == evidence['local_manifest_sha256']
    assert prod['manifest_sha256'] == evidence['production_manifest_sha256']
    assert local['source'] == lm['source'] == pm['source'] == DELTA
    assert pm['source_provenance'] == prod['source_provenance']
    aa_baseline.validate(pm['baseline'])
    assert local['binaries'] == dict(lm['baseline']['binaries'], **lm['binaries'])
    assert prod['binaries'] == dict(pm['baseline']['binaries'], **pm['binaries'])
    for name in ('world', 'shared_memory'):
        assert prod['binaries'][name] == aa_baseline.BINARIES[name]
    assert local['native_user_probe_sha256'] == pm['files']['native_world_probe.py'] == evidence['native_user_probe_sha256']
    resolution = evidence['local_resolution']
    assert set(resolution) == {'native_user_probe_sha256','native_user_probe_source',
        'continuation_v2_manifest_sha256','continuation_v2_terminal_sha256','continuation_v2_helper_sha256'}
    for key, value in resolution.items():
        assert local[key] == value, 'Unbound LocalDev hold resolution: '+key
    aa = evidence['aa_catalog']
    assert aa['baseline_sha256'] == pm['files']['baseline-capture.json']
    assert aa['preimages_sha256'] == pm['files']['preimages.json.gz']
    assert aa['provenance'] == aa_baseline.provenance(pm['source_provenance']['capture_source'])
    assert set(aa['tables']) == {'aa_ability','aa_ranks','aa_rank_effects','aa_rank_prereqs'}
    assert prod['aa_catalog_preservation'] == dict(status='PASS',
        manifest_sha256=evidence['production_manifest_sha256'], tables=aa['tables'])
    assert matrix['selected_input_sha256'] == evidence['selected_sha256']
    assert matrix['analysis_sha256'] == evidence['analysis_sha256']
    selected = evidence['selected']['builds']
    assert len(selected) == 3 and len({b['profile'] for b in selected}) == 3
    expected = set()
    for b in selected:
        assert b['level'] == 50 and b['aa_budget'] == 200
        expected.add(b['profile']+'-direct')
        for mode in (('sustain','blaze') if 12 in b['classes'] else ('sustain',)):
            expected.update(b['profile']+'-'+mode+'-'+str(seed) for seed in (1,2,3))
    assert set(matrix['cases']) == {arm+'-'+case for arm in ('before','after') for case in expected}
    assert set(matrix['case_hashes']) == set(matrix['cases'])
    for name in matrix['cases']:
        assert matrix['case_hashes'][name] == evidence['case_hashes'][name], 'Archived matrix case drift: '+name
    analysis = evidence['analysis']
    assert len(analysis['encounters']) == 30 and len(analysis['direct']) == 3
    assert {r['case'] for r in analysis['encounters']} == {c for c in matrix['cases'] if not c.endswith('-direct')}
    assert {r['profile'] for r in analysis['direct']} == {b['profile'] for b in selected}
    for pair in analysis['direct']:
        left, right = pair['spells_before'], pair['spells_after']
        assert len(left) == len(right) and any(x['spell_id'] == 15 for x in left)
        for a, b in zip(left, right):
            assert a['spell_id'] == b['spell_id'] and a['raw_cast_ms'] == b['raw_cast_ms'] and a['raw_mana'] == b['raw_mana']
            assert b['mean'] >= a['mean'], 'Direct healing/spell mean decreased'
    blaze, controlled = evidence['blaze'], evidence['controlled_build']
    validate_blaze(blaze, controlled, evidence['matrix_sha256'], evidence['controlled_build_sha256'])
    assert controlled['wrong_directory_refused'] is True
    assert len(blaze['rows']) == 4 and {row['case'] for row in blaze['rows']} == set(blaze['cases'])
    wizards = {b['profile'] for b in selected if 12 in b['classes']}
    assert len(wizards) == 2
    assert set(blaze['cases']) == {arm+'-'+profile+'-mana-blaze' for arm in ('before','after') for profile in wizards}
    for row in blaze['rows']:
        assert row['profile'] in wizards and row['aa_spent'] == 200
        assert row['mana_spent'] == row['max_mana']*40//100 > 0
        assert row['damage'] == row['mana_spent']*48//10 > 0
        assert row['landing_ms'] > row['begin_ms']
        assert {k:row[k] for k in ('input_sha256','output_sha256')} == evidence['case_hashes'][row['case']]
    for profile in wizards:
        a, b = (next(r for r in blaze['rows'] if r['case'] == arm+'-'+profile+'-mana-blaze') for arm in ('before','after'))
        assert a['raw_cast_ms'] == b['raw_cast_ms'] and b['damage'] >= a['damage']


def archive_hashes(archive, cases):
    wanted = {'results/'+case+suffix:(case,key) for case in cases
              for suffix,key in (('.input.json','input_sha256'),('.json','output_sha256'))}
    hashes, seen = {case:{} for case in cases}, set()
    with tarfile.open(archive,'r:gz') as tar:
        for member in tar:
            parts = Path(member.name).parts
            assert parts and parts[0] == 'results' and '..' not in parts and not Path(member.name).is_absolute()
            if member.isdir():continue
            assert member.isfile() and member.name not in seen
            seen.add(member.name)
            if member.name in wanted:
                case,key = wanted[member.name]
                with tar.extractfile(member) as stream:hashes[case][key] = hashlib.file_digest(stream,'sha256').hexdigest()
    assert set(wanted) <= seen and all(set(row) == {'input_sha256','output_sha256'} for row in hashes.values())
    return hashes


def load_bindings(root, here, matrix):
    """No runtime calls: authenticate immutable files, hold receipts and exported traces."""
    import paired_binding_v7
    import verify_local_v3_continued_v2
    art = root/'artifacts/stat-rounding-20261205'
    production, local = art/'release-production-v7', art/'release-local-v3'
    pm, _, aa = paired_binding_v7.package(production)
    lm = paired_binding_v7.manifest_files(local)
    folder = here/'balance/current-aa'
    exported = read(folder/'export-result.json')
    expected_files = {'matrix-result.json','mana-blaze-result.json','build-result.json','controlled-build-result.json',
        'analysis.json','selected.json','baseline-caches.json','before-caches.json','after-caches.json'}
    assert exported['status'] == 'PASS' and exported['public_synthetic_only'] is True
    assert set(exported['files']) == expected_files
    for name, pin in exported['files'].items():
        assert sha(folder/name) == pin, 'Exported artifact drift: '+name
    archive = art/'balance/current-aa/native-results.tar.gz'
    assert archive.stat().st_size == exported['archive_bytes'] and sha(archive) == exported['archive_sha256']
    blaze = read(folder/'mana-blaze-result.json')
    hashes = archive_hashes(archive, set(matrix['cases']) | set(blaze['cases']))
    return dict(production_manifest=pm, production_manifest_sha256=sha(production/'manifest.json'), aa_catalog=aa,
        local_manifest=lm, local_manifest_sha256=sha(local/'manifest.json'),
        local_resolution=verify_local_v3_continued_v2.resolution_gate(local),
        native_user_probe_sha256=sha(here/'native_world_probe.py'),
        selected=read(folder/'selected.json'), selected_sha256=sha(folder/'selected.json'),
        analysis=read(folder/'analysis.json'), analysis_sha256=sha(folder/'analysis.json'),
        matrix_sha256=sha(folder/'matrix-result.json'), case_hashes=hashes, blaze=blaze,
        controlled_build=read(folder/'controlled-build-result.json'),
        controlled_build_sha256=sha(folder/'controlled-build-result.json'))


def validate_retry(prod, prepared, files, verifier):
    """Require the exact completed retry, not a status-only preparation claim."""
    resolution = verifier(files)
    assert prepared['retry_verifier_sha256'] == RETRY_VERIFIER
    assert prepared['retry_resolution'] == resolution
    assert prod['retry_verifier_sha256'] == RETRY_VERIFIER
    assert prod['retry_resolution'] == resolution
    assert resolution['status'] == 'PASS' and resolution['reviewed_source'] == RETRY_SOURCE
    assert resolution['hashes']['helper'] == RETRY_HELPER
    assert resolution['manifest_sha256'] == prepared['manifest_sha256'] == prod['manifest_sha256']
    assert resolution['prepared_sha256'] == hashlib.sha256(files['prepared']).hexdigest()
    actual = json.loads(files['prepared'])
    assert actual['manifest'] == resolution['manifest_sha256']
    assert actual['image'] == resolution['image'] == prod['image']
    assert actual['rehearsal'] == prepared['rehearsal'] == prod['cache']
    assert actual['storage'] == prepared['storage']
    assert json.loads(files['manifest'])['source_provenance'] == prepared['source_provenance'] == prod['source_provenance']
    return resolution


def require_retry_ancestor(root, main):
    assert re.fullmatch('[0-9a-f]{40}', main)
    result = subprocess.run(['git','merge-base','--is-ancestor',RETRY_SOURCE,main],
                            cwd=root, capture_output=True, timeout=30)
    assert result.returncode == 0, 'Reviewed preparation retry source is not an ancestor of verified production main'


def load_retry(root, here, prod, prepared):
    # Authenticate executable verifier bytes before importing it; all inputs are
    # retained local files collected by the separate read-only status command.
    assert sha(here/'verify_prepare_retry_v7.py') == RETRY_VERIFIER
    import verify_prepare_retry_v7
    folder = root/'artifacts/stat-rounding-20261205/production-v7-prepare-retry-proof'
    files = {}
    for key,name in RETRY_FILES.items():
        path = folder/name
        assert path.is_file() and not path.is_symlink(), 'Missing retry proof file: '+name
        files[key] = path.read_bytes()
    resolution = validate_retry(prod,prepared,files,verify_prepare_retry_v7.verify)
    require_retry_ancestor(root,prod['main'])
    return resolution


def validate_independent(prod, manifest, retry, source, committed):
    proof = prod['independent_verification']
    assert re.fullmatch('[0-9a-f]{40}',prod['verification_source'])
    assert source == committed, 'Independent verifier differs from its recorded source revision'
    assert proof['adapter_sha256'] == hashlib.sha256(source).hexdigest()
    assert proof['status'] == 'PASS' and proof['workers'] == prod['workers'] == 12
    assert proof['manifest_sha256'] == prod['manifest_sha256'] == retry['manifest_sha256']
    assert prod['source'] == manifest['source'] == DELTA
    assert proof['prepared_sha256'] == retry['prepared_sha256']
    assert re.fullmatch('[0-9a-f]{64}',proof['deployed_sha256'])
    assert proof['policy_sha256'] == manifest['files']['item_stat_rounding.py']
    assert proof['preimages_sha256'] == manifest['files']['preimages.json.gz']
    assert manifest['helpers'][HISTORICAL_PATH] == HISTORICAL_FILES['rollout.py']
    assert proof['historical_sources'] == HISTORICAL_FILES
    historic = proof['historical_guard']
    assert {k:historic[k] for k in ('items','zones','changed_items','changed_stat_fields')} == dict(
        items=232,zones=56,changed_items=230,changed_stat_fields=839)
    assert re.fullmatch('[0-9a-f]{64}',historic['projection_sha256'])
    checks = proof['contracts']
    assert checks == prod['cache']['timings'][-1]['checks']
    assert checks['schema'] == 51 and checks['content'] == 671
    assert checks['native_storage'] == dict(innodb_tables=15,triggers=0,minimum_group_concat=4096)
    assert checks['lantern'] == dict(items=128,tasks=16,task_activities=64,npc_types=19)
    assert proof['aa_catalog_preservation'] == prod['aa_catalog_preservation']
    assert isinstance(proof['started'],str) and proof['started']
    assert proof['scope'] == 'Read-only exact after-state verification; no lifecycle action'
    assert proof['original_failure'] == dict(path=HISTORICAL_PATH,function='owned(True)',
        message='Exact augment/config preimage or afterimage drift')


def load_independent(root, prod, manifest, retry):
    revision = prod['verification_source']
    assert re.fullmatch('[0-9a-f]{40}',revision)
    path = root/ADAPTER_PATH
    assert path.is_file() and not path.is_symlink()
    source = path.read_bytes()
    committed = subprocess.check_output(['git','show',revision+':'+ADAPTER_PATH],cwd=root,timeout=30)
    validate_independent(prod,manifest,retry,source,committed)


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
    blaze_path=matrix_path.with_name('mana-blaze-result.json')
    controlled_build=matrix_path.with_name('controlled-build-result.json')
    validate_blaze(read(blaze_path),read(controlled_build),sha(matrix_path),sha(controlled_build))
    bindings = load_bindings(ROOT,HERE,matrix)
    validate_bindings(local,prod,matrix,bindings)
    retry = load_retry(ROOT,HERE,prod,prepared)
    load_independent(ROOT,prod,bindings['production_manifest'],retry)
    refs = {name:subprocess.check_output(['git','rev-parse','origin/'+name], cwd=ROOT, text=True).strip()
            for name in ('dev', 'test')}
    updates = render(ROOT, HERE, local, prod, matrix, refs)
    for path, text in updates.items():
        path.write_text(text, encoding='utf8')
    print('Recorded independently verified deployment and current-AA matrix; player QA and public wiki publication remain open')


if __name__ == '__main__':
    main()
