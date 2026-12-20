"""Validate against the read-only stock RoF2 equipment data, when available."""
import os
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from classic_model_archives import read_pfs, wld_parts
from classic_model_materials import _Wld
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

    def test_preserve_the_live_effect_and_every_unrelated_record(self):
        self.assertEqual(self.output.keys(), self.original.keys())
        for name, data in self.original.items():
            if name != 'gequip.wld':
                self.assertTrue(self.output[name] == data, name)
        # Reconstruct the entire live 2026121901 WLD independently.
        stock = bytearray(self.original['gequip.wld'])
        struct.pack_into('<I', stock, 58400, 100)
        struct.pack_into('<f', stock, 80628, 0.5)
        old = _Wld(bytes(stock))
        new = _Wld(self.output['gequip.wld'])
        self.assertEqual(new.trailer, old.trailer)
        self.assertTrue(new.strings.startswith(old.strings))
        self.assertEqual(len(new.fragments), len(old.fragments) + 48)
        for i, data in enumerate(old.fragments, 1):
            if i not in (4067, 4807, 4808):
                self.assertTrue(new.fragments[i - 1] == data, i)
                # No original record outside this chain may consume a reused ID.
                for ref in (4067, 4807, 4808):
                    self.assertNotIn(struct.pack('<I', ref), data[12:], i)
        self.assertEqual(new.fragments[-1][:44], old.fragments[4807][:44])
        self.assertEqual(new.fragments[-1][48:], old.fragments[4807][48:])
        self.assertEqual(new.fragments[-2][16:], old.fragments[4806][16:])
        self.assertEqual(self.audit['frame_delay_ms'], 100)
        self.assertEqual(self.audit['particle_scale'], 0.5)
        self.assertEqual(self.audit['paired_flame_positions'], 24)

    def test_two_matched_rows_from_guard_to_tip(self):
        w = _Wld(self.output['gequip.wld'])
        old = _Wld(self.original['gequip.wld'])
        actor, = w.by_name['IT160_ACTORDEF']

        def follow(index, pos, kind):
            ref, = struct.unpack_from('<I', w.fragments[index - 1], pos)
            self.assertTrue(0 < ref < index)
            self.assertEqual(w.kind(ref), kind)
            return ref

        skeleton = follow(follow(actor, 44, 0x11), 12, 0x10)
        self.assertEqual(w.by_name['IT160_HS_DEF'], [skeleton])
        tree = w.fragments[skeleton - 1]
        base = old.fragments[4066]
        self.assertEqual(struct.unpack_from('<II', tree, 12), (2, 50))
        self.assertEqual(tree[20:44], base[20:44])
        self.assertEqual(struct.unpack_from('<50I', tree, 44), (49, *range(1, 50)))
        self.assertEqual(tree[244:744], base[148:])  # hilt and 24 original leaves
        self.assertEqual(len(tree), 244 + 49 * 20)

        def transform(n):
            offset = 244 + n * 20
            name, _, track, cloud, children = struct.unpack_from('<i4I', tree, offset)
            self.assertEqual((cloud, children), (815, 0))
            self.assertTrue(0 < track < skeleton)
            self.assertEqual(w.kind(track), 0x13)
            key = follow(track, 12, 0x12)
            prefix = w.string(name).removesuffix('_DAG')
            self.assertEqual(w.by_name[prefix + '_TRACK'], [track])
            self.assertEqual(w.by_name[prefix + '_TRACKDEF'], [key])
            return struct.unpack_from('<8h', w.fragments[key - 1], 20)

        row = [transform(n) for n in range(1, 25)]
        self.assertEqual(len(set(p[4] for p in row)), 24)
        self.assertEqual(sorted(p[4] for p in row)[::23], [161, 1032])
        for i, original in enumerate(row, 25):
            a, b, c, d, x, y, z, size = original
            other = transform(i)
            self.assertGreater(z, 1)
            self.assertLess(other[6], 1)
            self.assertEqual((other[4], other[5] + y, other[6] + z, other[7]), (x, 0, 2, size))
            self.assertEqual(other[:4], (b, -a, d, -c))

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
        self.assertEqual(users, [b'IT160_HS_DEF'] * 48)

    def test_rebuild_is_repeatable_and_refuses_double_patch(self):
        self.assertEqual(defender_archive(SOURCE.read_bytes())[0], self.result)
        with self.assertRaisesRegex(ValueError, 'Unreviewed'):
            defender_archive(self.result)
