"""Add public AA preservation to every original snapshot, without changing it."""
import hashlib
import aa_catalog
from aa_catalog_check import authenticate
from paired_runtime import Runtime as OriginalRuntime


class Runtime(OriginalRuntime):
    def __init__(self, stage, manifest, save):
        checked, proof = authenticate(stage, hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest())
        assert checked == manifest
        self.aa_expected = proof['tables']
        super().__init__(stage, manifest, save)

    def snapshot(self):
        value = super().snapshot()
        aa_catalog.verify(self.sql, self.aa_expected)
        return value
