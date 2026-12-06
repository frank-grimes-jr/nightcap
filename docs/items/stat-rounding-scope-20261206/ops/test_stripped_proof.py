import json
import unittest
from unittest.mock import patch

import stripped_proof as subject

def encode(value):return json.dumps(value,sort_keys=True).encode()

def fixture():
    files={'zone':b'stripped','layout.json':b'compiled-layout','cache-validator':b'validator','strip_successor.py':b'reviewed-strip-source'}
    compiled=subject.digest(b'original-zone-with-debug')
    native=dict(status='PASS',candidate=compiled,exact_baseline_reproduced=True,retained_inputs_unchanged=True,retained_inputs=143,
                tests=dict(positive_contracts_per_arm=569,negative_mutations=60407))
    files['original-build.json']=encode(native)
    layout=dict(status='PASS',candidate_zone_sha256=compiled,full_native_receipt_sha256=subject.digest(files['original-build.json']),
                layout_sha256=subject.digest(files['layout.json']),header_sha256='compiled-header',paired_zone_sha256='baseline',scope='compiled-layout')
    files['original-item-layout-receipt.json']=encode(layout)
    original=dict(status='PASS',candidate=compiled,binaries={'zone':compiled},full_receipt_sha256=subject.digest(files['original-build.json']),
                  layout_receipt_sha256=subject.digest(files['original-item-layout-receipt.json']),item_layout_sha256=layout['layout_sha256'],
                  cache_validator_sha256=subject.digest(files['cache-validator']),scope='native-build',artifact_directory='original')
    files['original-operator-build.json']=encode(original)
    proof=dict(status='PASS',input_zone_sha256=compiled,zone_sha256=subject.digest(files['zone']),input_bytes=100,output_bytes=len(files['zone']),
               command=['objcopy','--strip-debug'],program_headers_unchanged=True,dynamic_symbols_unchanged=True,dependencies_unchanged=True,
               allocated_mutation_rejected=True,allocated_sections_unchanged=30,missing_config_smoke='PASS before database connection',
               removed_sections=['.debug_info'],changed_load_header_metadata_offsets=[40,60],load_segments=[{'flags':5}]*4,
               source_sha256=subject.digest(files['strip_successor.py']),original_native_receipt_sha256=subject.digest(files['original-build.json']),
               original_operator_receipt_sha256=subject.digest(files['original-operator-build.json']),
               original_layout_receipt_sha256=subject.digest(files['original-item-layout-receipt.json']))
    files['strip-proof.json']=encode(proof)
    typed=dict(layout,candidate_zone_sha256=proof['zone_sha256'],unstripped_candidate_zone_sha256=compiled,
               post_link_strip_proof_sha256=subject.digest(files['strip-proof.json']),original_layout_receipt_sha256=subject.digest(files['original-item-layout-receipt.json']))
    files['layout-provenance.json']=encode(typed)
    operator=dict(original,candidate=proof['zone_sha256'],binaries={'zone':proof['zone_sha256']},unstripped_candidate_zone_sha256=compiled,
                  post_link_strip_proof_sha256=subject.digest(files['strip-proof.json']),layout_receipt_sha256=subject.digest(files['layout-provenance.json']))
    files['candidate-build.json']=encode(operator)
    return files

class StrippedProofTests(unittest.TestCase):
    def setUp(self):
        self.files=fixture()
        self.pins={name:subject.digest(self.files[name]) for name in subject.REVIEWED}
        self.patch=patch.object(subject,'REVIEWED',self.pins);self.patch.start();self.addCleanup(self.patch.stop)

    def test_complete_chain(self):
        self.assertEqual(subject.validate(self.files)['packaged_zone_sha256'],subject.digest(self.files['zone']))

    def test_mutated_candidate(self):
        self.files['zone']+=b'corruption'
        with self.assertRaises(AssertionError):subject.validate(self.files)

    def test_mutated_proof_metadata_even_with_descendant_hash_updated(self):
        proof=json.loads(self.files['strip-proof.json']);proof['changed_load_header_metadata_offsets'].append(123)
        self.files['strip-proof.json']=encode(proof)
        for name in ['candidate-build.json','layout-provenance.json']:
            value=json.loads(self.files[name]);value['post_link_strip_proof_sha256']=subject.digest(self.files['strip-proof.json']);self.files[name]=encode(value)
        with self.assertRaisesRegex(AssertionError,'Unreviewed strip evidence'):subject.validate(self.files)

    def test_changed_original_provenance(self):
        value=json.loads(self.files['original-build.json']);value['candidate']='different'
        self.files['original-build.json']=encode(value)
        with self.assertRaisesRegex(AssertionError,'Unreviewed strip evidence'):subject.validate(self.files)

    def test_changed_derived_layout_and_rehashed_operator(self):
        value=json.loads(self.files['layout-provenance.json']);value['header_sha256']='new-header'
        self.files['layout-provenance.json']=encode(value)
        operator=json.loads(self.files['candidate-build.json']);operator['layout_receipt_sha256']=subject.digest(self.files['layout-provenance.json'])
        self.files['candidate-build.json']=encode(operator)
        with self.assertRaisesRegex(AssertionError,'Derived layout changed'):subject.validate(self.files)

    def test_changed_layout_bytes(self):
        self.files['layout.json']=b'new offsets'
        with self.assertRaises(AssertionError):subject.validate(self.files)

    def test_unreviewed_strip_source(self):
        self.files['strip_successor.py']+=b'new-code'
        with self.assertRaisesRegex(AssertionError,'Unreviewed strip evidence'):subject.validate(self.files)

    def test_missing_original_receipt(self):
        del self.files['original-operator-build.json']
        with self.assertRaisesRegex(AssertionError,'Unreviewed strip evidence'):subject.validate(self.files)

if __name__=='__main__':unittest.main()
