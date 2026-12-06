"""Offline production adapter checks; no Docker, SQL or network calls."""
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import production_release as release


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.row=dict(id=1,hp=111,ac=7)
        self.correction=SimpleNamespace(rows={1:dict(before=dict(hp=115,ac=10),after=dict(hp=115,ac=7))})
        self.apply=lambda r:dict(r,hp=115,ac=10)

    def test_exact_original_projects_before_and_after(self):
        before=release.expected_originals(None,self.correction,self.apply,'before')
        after=release.expected_originals(None,self.correction,self.apply,'after')
        self.assertEqual(before(self.row),dict(id=1,hp=115,ac=10))
        self.assertEqual(after(self.row),dict(id=1,hp=115,ac=7))
        self.assertEqual(self.row,dict(id=1,hp=111,ac=7))

    def test_corrected_delta_must_begin_at_exact_broad_afterimage(self):
        self.correction.rows[1]['before']['ac']=9
        for state in ('before','after'):
            with self.assertRaises(AssertionError):release.expected_originals(None,self.correction,self.apply,state)(self.row)

    def test_unchanged_definition_retains_prior_broad_policy(self):
        self.correction.rows={}
        self.assertEqual(release.expected_originals(None,self.correction,self.apply,'after')(self.row),self.apply(self.row))

    def test_unknown_projection_state_refuses(self):
        with self.assertRaises(AssertionError):release.expected_originals(None,self.correction,self.apply,'either')

    def test_exact_source_loader_ignores_bytecode(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'x.py';p.write_text('answer=17\n')
            (Path(directory)/'x.pyc').write_bytes(b'invalid')
            self.assertEqual(release.load('fixture_exact',p).answer,17)

    def test_existing_stage_receipt_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            stage=Path(directory);(stage/'prepared.json').write_text('{}')
            rt=SimpleNamespace(stage=stage)
            with self.assertRaises(AssertionError):release.prepare(rt,None,{},'a'*64)

    def test_production_runtime_preserves_aa_on_every_snapshot(self):
        class Base:
            m={'aa_catalog':{'a':'pin'}}
            sql=lambda _,q:q
            def snapshot(self):return {'example':'snapshot'}
        aa=SimpleNamespace(capture=lambda q:{'a':'pin'})
        rt=release.runtime_class(Base,None,aa)()
        self.assertEqual(rt.snapshot(),{'example':'snapshot'})
        aa.capture=lambda q:{'a':'changed'}
        with self.assertRaises(AssertionError):rt.snapshot()

    def test_native_world_probe_delegates_without_root_override(self):
        calls=[]
        native=SimpleNamespace(capture=lambda rt,c:(calls.append(c),{'uid':1000})[1])
        rt=release.runtime_class(object,native,None)()
        self.assertEqual(rt.world_start_evidence('container'),{'uid':1000})
        self.assertEqual(calls,['container'])

if __name__=='__main__':unittest.main()
