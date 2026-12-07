import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master_yael as yael


class YaelPlan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=Path(__file__).resolve().parents[2]/'docs/quests/master-yael/test-preimage.json'
        cls.before=json.loads(path.read_bytes())
        # Deliberately synthetic pure-plan test point, not deployment evidence.
        cls.placement=dict(status='PASS',zone='hole',position=dict(x=210,y=733,z=-893,heading=0))

    def test_only_three_spawn_rows_change(self):
        after=yael.plan(self.before,self.placement)
        changed=[t for t in after['rows'] if after['rows'][t]!=self.before['rows'][t]]
        self.assertEqual(set(changed),set(yael.KEYS))
        spawn=after['rows']['spawn2'][0]
        self.assertEqual((spawn['zone'],spawn['version'],spawn['min_expansion'],spawn['max_expansion']),('hole','0','0','5'))
        self.assertEqual((spawn['respawntime'],spawn['variance']),('259200','43200'))
        self.assertEqual(after['rows']['spawnentry'][0]['npcID'],'39138')

    def test_unknown_or_unvalidated_placement_rejected(self):
        for field,value in [('x',999),('y',-733),('z',0),('heading',512),('z',float('nan'))]:
            point=copy.deepcopy(self.placement);point['position'][field]=value
            with self.subTest(field=field,value=value),self.assertRaises(ValueError):yael.plan(self.before,point)
        with self.assertRaises(ValueError):yael.plan(self.before,dict(self.placement,status='PENDING'))

    def test_fractional_coordinates_match_native_float_storage(self):
        placement=copy.deepcopy(self.placement)
        placement['position']['z']=-892.9
        row=yael.plan(self.before,placement)['rows']['spawn2'][0]
        self.assertEqual(row['z'],'-892.900024')

    def test_written_sql_matches_rehearsed_bytes_on_windows(self):
        _,forward,inverse=yael.generate(self.before,self.placement)
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'package'
            yael.write_package(self.before,self.placement,output)
            self.assertEqual((output/'forward.sql').read_bytes(),forward.encode('utf8'))
            self.assertEqual((output/'rollback.sql').read_bytes(),inverse.encode('utf8'))

    def test_collisions_and_existing_state_rejected(self):
        for table in yael.SCOPES:
            b=copy.deepcopy(self.before);b['rows'][table]=[{'id':'occupied'}]
            with self.subTest(table=table),self.assertRaises(ValueError):yael.plan(b,self.placement)
        for field in yael.CHECKS:
            b=copy.deepcopy(self.before);b['checks'][field]=1
            with self.subTest(field=field),self.assertRaises(ValueError):yael.plan(b,self.placement)

    def test_loot_and_identity_drift_rejected(self):
        for table in ['loottable_entries','lootdrop_entries']:
            b=copy.deepcopy(self.before);b['rows'][table].pop()
            with self.subTest(table=table),self.assertRaises(ValueError):yael.plan(b,self.placement)
        b=copy.deepcopy(self.before)
        next(n for n in b['rows']['npc_types'] if n['id']=='39138')['loottable_id']='0'
        with self.assertRaises(ValueError):yael.plan(b,self.placement)

    def test_no_loot_or_npc_writes_and_guarded_inverse(self):
        _,forward,inverse=yael.generate(self.before,self.placement)
        for sql in [forward,inverse]:
            for table in yael.PROTECTED:
                self.assertNotIn(f'INSERT INTO `{table}`',sql)
                self.assertNotIn(f'UPDATE `{table}`',sql)
                self.assertNotIn(f'DELETE FROM `{table}`',sql)
            self.assertIn('Yael runtime state requires review',sql)
            self.assertIn('Yael protected row drift',sql)


if __name__=='__main__':unittest.main()
