import struct
from pathlib import Path
import tempfile
import unittest

import cache_verify as cv


def items(keys, padding=0):
    count = max(keys)+1
    rows = bytearray((len(keys)+padding)*cv.ITEM_SIZE+4)
    offsets = bytearray(b'\xff'*4*count)
    for ix, key in enumerate(keys):
        struct.pack_into('<I', offsets, 4*key, ix)
        start = ix*cv.ITEM_SIZE
        struct.pack_into('<I', rows, start+cv.ITEM_ID, key)
        if key == cv.RING:
            for off, value in [(265,b'Dimensional Armory Ring'),(329,b"A key to your Magician pet's equipment"),
                               (1004,b'Open Dimensional Armory')]:
                rows[start+off:start+off+len(value)] = value
            for off, value in [(452,98304),(584,4096),(588,65535),(460,615)]:
                struct.pack_into('<I', rows, start+off, value)
            rows[start+594] = 29
            struct.pack_into('<iBBB', rows, start+808, 305,1,50,50)
    return bytearray(struct.pack('<4I', len(rows)+8+len(offsets),count,len(keys)+padding,len(keys))+offsets+rows)


def spells(formula):
    count=max(cv.BLAZES)+1
    table=bytearray(struct.pack('<II', 4+count*cv.SPELL_SIZE,count))+bytearray(count*cv.SPELL_SIZE+4)
    for n in cv.BLAZES:
        pos=8+n*cv.SPELL_SIZE
        struct.pack_into('<I',table,pos,n)
        table[pos+4:pos+23]=b'Volatile Mana Blaze'
        struct.pack_into('<II',table,pos+cv.DURATION_FORMULA,formula,10)
    return table


class CacheChecks(unittest.TestCase):
    def test_keyed_preservation_with_changed_offsets(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b = Path(tmp)/'old',Path(tmp)/'new'
            a.mkdir()
            b.mkdir()
            (a/'items').write_bytes(items([7,1],1))
            (b/'items').write_bytes(items([cv.RING,1,7],1))
            (a/'spells').write_bytes(spells(3))
            (b/'spells').write_bytes(spells(4))
            report=cv.compare(a,b)
            self.assertEqual(report['items']['added'],[cv.RING])
            self.assertEqual(report['spells']['changed'],[11069,11070])

    def test_wrong_item_click_index_or_extra_item(self):
        a,b=items([7]),items([cv.RING,7])
        start=16+(cv.RING+1)*4
        b[start+809]^=1
        with self.assertRaisesRegex(ValueError,'ring click'):cv.verify_items(a,b)
        b[start+809]^=1
        b[start+cv.ITEM_SIZE+100]^=1
        with self.assertRaisesRegex(ValueError,'Unrelated item'):cv.verify_items(a,b)
        struct.pack_into('<I',b,16+7*4,0)
        with self.assertRaisesRegex(ValueError,'mismatch'):cv.verify_items(a,b)
        with self.assertRaisesRegex(ValueError,'additional item'):cv.verify_items(a,items([cv.RING,7,3]))

    def test_spell_drift_and_wrong_rank(self):
        a,b=spells(3),spells(4)
        b[-1]=1
        with self.assertRaisesRegex(ValueError,'Unrelated spell'):cv.verify_spells(a,b)
        b[-1]=0
        b[8+11069*cv.SPELL_SIZE+cv.DURATION]=11
        with self.assertRaisesRegex(ValueError,'identity/duration'):cv.verify_spells(a,b)
        with self.assertRaisesRegex(ValueError,'duration formula'):cv.verify_spells(a,a)


if __name__=='__main__':
    unittest.main()
