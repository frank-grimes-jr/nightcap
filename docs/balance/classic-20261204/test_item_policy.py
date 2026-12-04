import copy
import gzip
import json
import unittest
import item_policy as p


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(gzip.decompress((p.HERE/'production.json.gz').read_bytes()))
        cls.result, cls.summary = p.generate(cls.data)
        cls.small = copy.deepcopy(cls.data)
        cls.small['items'] = [r for r in cls.small['items'] if r['id'] % 200000 == 1302]
        cls.small['routes'] = [r for r in cls.small['routes'] if r['item'] == 1302]

    def test_reproducible_and_preserved(self):
        again, summary = p.generate(self.data)
        self.assertEqual(p.encoded(again), p.encoded(self.result))
        self.assertEqual(summary, self.summary)
        self.assertGreater(summary['changed_families'],400)
        for key, delta in again['policy'].items():
            before, after = again['before'][key], again['after'][key]
            self.assertEqual(set(before),set(after))
            self.assertEqual({f for f in before if before[f] != after[f]},set(delta))
            self.assertTrue(set(delta) <= set(p.FIELDS))
            for f,v in delta.items():
                self.assertGreaterEqual(v,before[f])
                self.assertEqual(v%5,0)
            for f in ('damage','delay','backstabdmg','focuseffect','worneffect','clickeffect','proceffect','classes','slots'):
                self.assertEqual(before[f],after[f])

    def test_reject_drift_and_malformed_identity(self):
        for field, value, row_index in [('hp',9999,0),('hp',9999,3),('Name','Custom reward',0),('Name','Bad Ascended name',3),('reqlevel',51,0)]:
            data=copy.deepcopy(self.small)
            data['items'].sort(key=lambda r:r['id'])
            data['items'][row_index][field]=value
            result,_=p.generate(data)
            self.assertFalse(result['policy'],(field,row_index))
            self.assertTrue(result['excluded_families'])

    def test_future_era_and_conditions(self):
        for field,value in [('s_min_expansion',1),('s_max_expansion',-2),('l_content_flags','unreleased'),('condition',1),('chance',0),('npc_name','The_Fabled_Control'),('trivial_min_level',51),('trivial_max_level',-1)]:
            data=copy.deepcopy(self.small)
            for route in data['routes']:
                route[field]=value
            result,_=p.generate(data)
            self.assertFalse(result['policy'],field)

    def test_service_zone_and_player_loot_window(self):
        enabled={r['flag_name'] for r in self.small['content_flags'] if r['enabled']}
        zones={r['short_name']:r for r in self.small['zones']}
        route=next(r for r in self.small['routes'] if p.route_reason(r,zones,enabled) is None)
        route=dict(route,trivial_min_level=10,trivial_max_level=20)
        self.assertIsNone(p.route_reason(route,zones,enabled))
        self.assertIsNone(p.route_reason(route,zones,enabled,20))
        self.assertEqual(p.route_reason(route,zones,enabled,21),'player loot level gate')
        zones['arena']=dict(zones[route['zone']],short_name='arena')
        route['zone']='arena'
        self.assertEqual(p.route_reason(route,zones,enabled),'service or tutorial zone')

    def test_role_and_pool_boundaries(self):
        for wisdom, expected in [(0,None),(1,5),(4,5),(5,10),(9,10),(10,15),(-1,None)]:
            b=dict(id=1,awis=wisdom,aint=0,asta=0,ac=0,hp=0,mana=0)
            r=dict(b,healamt=0,spelldmg=0,heroic_str=0)
            for tier in range(4):
                delta=p.changes(b,r,tier,25)
                self.assertEqual(delta.get('healamt'),None if expected is None else expected+5*tier)
                self.assertNotIn('spelldmg',delta)
                self.assertNotIn('hp',delta)
        b=dict(id=1,awis=5,aint=5,asta=3,ac=0,hp=0,mana=0)
        r=dict(b,healamt=100,spelldmg=100,heroic_str=1)
        for level,expected in [(25,10),(26,20),(40,20),(41,30)]:
            delta=p.changes(b,r,0,level)
            self.assertEqual(delta,dict(hp=expected,mana=expected))
        r.update(hp=-1,mana=5,healamt=-1,spelldmg=-1)
        self.assertEqual(p.changes(b,r,3,50),{})

    def test_existing_positive_rounding_bounded(self):
        b=dict(id=1,awis=0,aint=0,asta=0,ac=0,hp=1,mana=1)
        for value in (-5,0,1,4,5,18,32,99,100,101,749,750):
            r=dict(b,hp=value,mana=value,healamt=value,spelldmg=value,heroic_str=1)
            result=p.changes(b,r,0,20)
            for field in ('hp','mana','healamt','spelldmg'):
                actual=result.get(field,value)
                self.assertGreaterEqual(actual,value)
                self.assertLessEqual(actual-value,4)
                self.assertEqual(actual,value if value<=0 else ((value+4)//5)*5)
            self.assertNotIn('heroic_str',result)

    def test_nondrop_proof_required(self):
        extra=json.loads(gzip.decompress((p.HERE/'equipment-paths.json.gz').read_bytes()))
        extra['items']=[r for r in extra['items'] if r['id']%200000==21001]
        data=copy.deepcopy(self.small)
        result,_=p.generate(data,extra,None)
        self.assertNotIn('21001',result['policy'])
        proof={'families':{'21001':{'category':'crafted_armor','acquisition_verified':True,'source_level':25}}}
        result,_=p.generate(data,extra,proof)
        self.assertIn('21001',result['policy'])
        self.assertEqual(result['provenance']['21001']['source']['npc_level'],25)
        proof['families']['21001']['acquisition_verified']=False
        result,_=p.generate(data,extra,proof)
        self.assertNotIn('21001',result['policy'])
        proof['families']['21001']['acquisition_verified']=True
        proof['families']['21001']['category']='custom'
        result,_=p.generate(data,extra,proof)
        self.assertNotIn('21001',result['policy'])

    def test_heroic_small_values_not_multiplied(self):
        b=dict(id=1,awis=0,aint=0,asta=0,ac=0,hp=0,mana=0)
        for heroic,expected in [(0,None),(1,None),(4,None),(5,None),(6,10),(8,10),(13,15),(19,20),(20,None),(-1,None)]:
            r=dict(b,healamt=0,spelldmg=0,heroic_str=heroic)
            self.assertEqual(p.changes(b,r,3,50).get('heroic_str'),expected)
            self.assertNotIn('heroic_str',p.changes(b,r,2,50))

    def test_strength_floor_uses_original_stock_and_preserves_stronger(self):
        base=dict(id=1,awis=0,aint=0,asta=0,ac=0,hp=0,mana=0)
        for strength in (-1,0,4,5,10,25):
            for tier, floor in enumerate((5,5,10,10)):
                for heroic in (-1,0,4,5,10,20,25):
                    row=dict(base,healamt=0,spelldmg=0,heroic_str=heroic,astr=99)
                    delta=p.changes(dict(base,astr=strength),row,tier,50)
                    expected=max(heroic,floor) if strength>=5 and heroic>=0 else heroic
                    self.assertEqual(delta.get('heroic_str',heroic),expected)

    def test_duplicate_ids_rejected(self):
        data=copy.deepcopy(self.small)
        data['items'].append(data['items'][0])
        with self.assertRaises(ValueError):
            p.generate(data)

    def test_unpinned_custom_reward_rejected(self):
        data=copy.deepcopy(self.small)
        for route in data['routes']:
            route['item']=199999
        for row in data['items']:
            row['id']+=199999-1302
        result,_=p.generate(data)
        self.assertFalse(result['policy'])
        self.assertEqual(result['excluded_families'],[{'base_id':199999,'reason':'not pinned stock'}])


if __name__ == '__main__':
    unittest.main()
