"""Validate against the read-only stock RoF2 equipment data, when available."""
import os
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from classic_model_archives import read_pfs, wld_parts
from fiery_defender_flames import defender_archive
from test_classic_model_pfs import read_with_native_block_capacity


SOURCE = Path(os.environ.get('NIGHTCAP_ROF2_SOURCE',
              'E:/EQ_Local_Dev/Client_RoF2_Dev/everquest_rof2')) / 'gequip.s3d'


class GuardTests(unittest.TestCase):
    def test_unknown_archive_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unreviewed'):
            defender_archive(b'wrong client')


@unittest.skipUnless(SOURCE.is_file(), 'requires original RoF2 GEQUIP archive')
class FlameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = SOURCE.read_bytes()
        cls.result, cls.audit = defender_archive(source)
        cls.original = read_pfs(source)
        cls.output = read_with_native_block_capacity(cls.result)

    def test_only_two_fields_change_across_entire_archive(self):
        # Independent offsets in the pinned input. This protects all geometry,
        # attachments, animations, textures, other actors and string tables.
        expected = self.original.copy()
        wld = bytearray(expected['gequip.wld'])
        self.assertEqual(struct.unpack_from('<I', wld, 58400)[0], 150)
        self.assertAlmostEqual(struct.unpack_from('<f', wld, 80628)[0], 0.4)
        struct.pack_into('<I', wld, 58400, 100)
        struct.pack_into('<f', wld, 80628, 0.5)
        expected['gequip.wld'] = bytes(wld)
        self.assertEqual(self.output.keys(), expected.keys())
        for name, data in expected.items():
            self.assertTrue(self.output[name] == data, name)
        self.assertEqual(self.audit['frame_delay_ms'], 100)
        self.assertEqual(self.audit['particle_scale'], 0.5)

    def test_only_defender_uses_adjusted_emitter_and_sprite(self):
        wld = self.output['gequip.wld']
        names, fragments = wld_parts(wld)

        def refs(kind, offset, target):
            return [i for i, (start, _, typ, _) in enumerate(fragments, 1)
                    if typ == kind and struct.unpack_from('<I', wld, start + 12 + offset)[0] == target]

        # Bitmap animation -> sprite reference -> particle sprite -> cloud.
        self.assertEqual(refs(0x05, 0, 187), [188])
        self.assertEqual(refs(0x26, 4, 188), [189])
        self.assertEqual(refs(0x34, 80, 189), [815])
        users = []
        for start, _, kind, name in fragments:
            if kind != 0x10:
                continue
            flags, count = struct.unpack_from('<II', wld, start + 12)
            node = start + 24 + (12 if flags & 1 else 0) + (4 if flags & 2 else 0)
            for _ in range(count):
                model, children = struct.unpack_from('<II', wld, node + 12)
                if model == 815:
                    users.append(names[-name:].split(b'\0', 1)[0])
                node += 20 + children * 4
        self.assertEqual(users, [b'IT160_HS_DEF'] * 24)

    def test_rebuild_is_repeatable_and_refuses_double_patch(self):
        self.assertEqual(defender_archive(SOURCE.read_bytes())[0], self.result)
        with self.assertRaisesRegex(ValueError, 'Unreviewed'):
            defender_archive(self.result)
