"""Offline release-evidence gates; never reads or writes runtime receipts."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('finalize_evidence', Path(__file__).with_name('finalize_evidence.py'))
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


def receipts():
    check = dict(schema=51, content=671)
    cache = dict(records=324798, changed=216965, unchanged=107833,
                 native_contract=dict(status='PASS', dungeon=441, lantern=128, item_size=1332),
                 checks_before=check,
                 timings=[dict(action=a, checks=check) for a in ['forward', 'forward', 'rollback', 'forward']])
    local = dict(result='PASS', workers=12, admission_open=True, errors=dict(native=0, quest=0, database=0), source=m.DELTA, cache=cache)
    local['native_user_probe_source'] = 'docs/items/stat-rounding-20261205/native_world_probe.py'
    for key in ('native_user_probe_sha256', 'continuation_v2_manifest_sha256', 'continuation_v2_terminal_sha256', 'continuation_v2_helper_sha256'):
        local[key] = 'a'*64
    prod = copy.deepcopy(local)
    prod.update(gateway_open=True, manifest_sha256='a'*64, main='b'*40,
                source_provenance=dict(rounding_delta_source=m.DELTA, baseline_source=m.AA_SOURCE,
                    baseline_evidence_source=m.AA_EVIDENCE, packaging_source=m.PACKAGING, capture_source='c'*40),
                source_semantics='source identifies reviewed rounding delta; baseline_source identifies retained AA native base',
                aa_catalog_preservation=dict(status='PASS'))
    prod['cache'].update(records=324799, unchanged=107834)
    prepared = dict(prepared=True, result='PASS', manifest_sha256=prod['manifest_sha256'],
                    rehearsal=copy.deepcopy(prod['cache']), source_provenance=copy.deepcopy(prod['source_provenance']))
    suffixes = []
    for profile in ['aug-palwar', 'aug-palwarwiz', 'war-clr-wiz']:
        suffixes.append(profile+'-direct')
        for mode in ['sustain'] if profile == 'aug-palwar' else ['sustain', 'blaze']:
            suffixes.extend(profile+'-'+mode+'-'+str(seed) for seed in range(1, 4))
    matrix = dict(status='PASS', complete=True, expected_count=36, count=36,
                  cases=[arm+'-'+s for arm in ['before', 'after'] for s in suffixes],
                  baseline_zone=m.AA_ZONE, build_receipt_sha256='d'*64,
                  diagnostic_zone_sha256='e'*64, selected_input_sha256='f'*64)
    build = dict(status='PASS', wrong_directory_refused=True, baseline_zone=m.AA_ZONE, diagnostic_zone='e'*64)
    return local, prod, prepared, matrix, build, 'd'*64


class EvidenceTests(unittest.TestCase):
    def test_valid_separate_environment_receipts(self):
        m.validate(*receipts())

    def test_rejects_stale_partial_or_unbound_evidence(self):
        mutations = [
            (0, lambda x: x.update(admission_open=False)),
            (0, lambda x: x.update(continuation_v2_terminal_sha256='')),
            (1, lambda x: x['cache'].update(records=324798, unchanged=107833)),
            (1, lambda x: x['aa_catalog_preservation'].update(status='FAIL')),
            (1, lambda x: x['source_provenance'].update(baseline_source=m.DELTA)),
            (2, lambda x: x.update(prepared=False)),
            (2, lambda x: x.update(manifest_sha256='0'*64)),
            (3, lambda x: x.update(complete=False)),
            (3, lambda x: x.update(build_receipt_sha256='0'*64)),
            (3, lambda x: x.update(count=420, expected_count=420)),
            (3, lambda x: x['cases'].__setitem__(0, 'before-wrong-direct')),
            (4, lambda x: x.update(baseline_zone='0'*64)),
            (4, lambda x: x.update(wrong_directory_refused=False)),
        ]
        for index, mutate in mutations:
            with self.subTest(index=index, mutation=mutate):
                args = list(receipts()); mutate(args[index])
                with self.assertRaises(AssertionError): m.validate(*args)

    def test_named_section_preserves_aa_and_is_idempotent(self):
        aa = '# Status\n\n## December 5, 2026 · THJ AA deployed\n\nExact AA evidence.\n\n'
        tail = '## Older release\n\nPreserved.\n'
        original = aa+'## December 5, 2026 · Existing gear rounding candidate\n\nPending.\n\n'+tail
        replacement = '## December 5, 2026 · Existing gear rounding deployed\n\nVerified.'
        actual = m.section(original, m.ROUNDING_HEADING, replacement)
        self.assertTrue(actual.startswith(aa)); self.assertTrue(actual.endswith(tail))
        self.assertEqual(actual, m.section(actual, m.ROUNDING_HEADING, replacement))
        appended = m.section('Existing\n', 'Evidence', '## Evidence\n\nDone.', append=True)
        self.assertEqual(appended, m.section(appended, 'Evidence', '## Evidence\n\nDone.', append=True))

    def test_missing_or_duplicate_section_refused(self):
        for text in ['## Other\n', '## Target\nA\n## Target\nB\n']:
            with self.assertRaises(AssertionError): m.section(text, 'Target', '## Target\nDone')

    def test_main_missing_receipt_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); sentinel = root/'CHANGES.md'; sentinel.write_text('Untouched')
            with patch.object(m, 'HERE', root), patch.object(m, 'ROOT', root):
                with self.assertRaises(FileNotFoundError): m.main()
            self.assertEqual(sentinel.read_text(), 'Untouched')

    def test_render_all_docs_keeps_aa_and_separates_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); here = root/'docs/items/stat-rounding-20261205'; here.mkdir(parents=True)
            (root/'docs/milestones').mkdir()
            aa = '# Status\n\n## THJ AA deployed\n\nAA evidence stays exact.\n\n'
            rounding = '## December 5, 2026 · Existing gear rounding candidate\n\nPending.\n'
            (root/'CHANGES.md').write_text(aa+rounding, encoding='utf8')
            (root/'docs/status.md').write_text(aa+rounding, encoding='utf8')
            (here/'release-status.json').write_text('{}')
            (here/'README.md').write_text('Candidate; not deployed.\n')
            (root/'docs/milestones/phase-20261205-item-stat-rounding-report.md').write_text('# Report\n')
            local, prod, _, matrix, _, _ = receipts()
            updates = m.render(root, here, local, prod, matrix, dict(dev='a'*40, test='b'*40))
            self.assertEqual(len(updates), 5)
            for path in [root/'CHANGES.md', root/'docs/status.md']:
                self.assertTrue(updates[path].startswith(aa))
                self.assertEqual(path.read_text(encoding='utf8'), aa+rounding)
            report = updates[here/'README.md']
            for phrase in ['v7-prepare', '324,798', '324,799', '420 pre-AA', '36-case current-AA', m.AA_SOURCE, m.DELTA]:
                self.assertIn(phrase, report)
            status = json.loads(updates[here/'release-status.json'])
            self.assertEqual(status['current_aa_native_cases'], 36)
            self.assertNotEqual(status['local_cache'], status['production_cache'])


if __name__ == '__main__':
    unittest.main()
