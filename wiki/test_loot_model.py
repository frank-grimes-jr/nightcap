import sqlite3
import unittest
from loot_model import content_passes, drop_probability, quality_outputs, project, EXTRA_STATS
from loot_capture import FIELDS, SCOPES


def capture_fixture():
    def row(kind, **values):
        result={key.lower():0 for key in FIELDS[kind][1].split()}
        result.update(min_expansion=-1,max_expansion=-1,content_flags='',content_flags_disabled='')
        result.update(values)
        return result
    raw={kind:[] for kind in FIELDS}
    raw.update(era=0,era_name='Classic',captured_at='2026-10-23T00:00:00+00:00',default_ruleset=1)
    raw['zones']=[row('zones',short_name='test',long_name='Test zone',zoneidnumber=1)]
    raw['spawns']=[row('spawns',id=1,spawngroupID=1,zone='test',respawntime=60)]
    raw['spawn_entries']=[row('spawn_entries',spawngroupID=1,npcID=1,chance=100)]
    raw['npcs']=[row('npcs',id=1,name='a_test_mob',level=10,loottable_id=1)]
    raw['tables']=[row('tables',id=1)]
    raw['links']=[row('links',loottable_id=1,lootdrop_id=1,multiplier=1,probability=100)]
    raw['drops']=[row('drops',id=1)]
    raw['entries']=[row('entries',lootdrop_id=1,item_id=1,chance=50,multiplier=1)]
    raw['items']=[row('items',id=1,name='Test sword',slots=8192,classes=1)]
    return raw


def entry(item=1, chance=50, multiplier=1, **extra):
    return dict(item_id=item, chance=chance, multiplier=multiplier, **extra)


class LootModelTests(unittest.TestCase):
    def test_source_class_is_from_npc_and_count_matches_visible_rows(self):
        raw = capture_fixture()
        raw['npcs'][0]['class'] = 14
        for npc_id, class_id in [(2, 14), (3, 13)]:
            raw['npcs'].append(raw['npcs'][0] | {'id':npc_id, 'class':class_id, 'level':11})
            raw['spawn_entries'].append(raw['spawn_entries'][0] | {'npcID':npc_id})
        index, details = project(raw)
        self.assertEqual(index['items'][0]['sources'], 3)
        self.assertEqual(index['items'][0]['npc_count'], 2)
        self.assertEqual([s['npc_class'] for s in details['1']['sources']], [14, 14, 13])

    def test_index_uses_only_public_stats_and_preserves_sign(self):
        raw = capture_fixture()
        raw['items'][0].update(awis=10, heroic_wis=4, astr=-2, haste=22, private_note='private')
        index, details = project(raw)
        row = index['items'][0]
        self.assertEqual(index['extra_stats'], EXTRA_STATS)
        for key in EXTRA_STATS:
            self.assertEqual(row.get(key, 0), details['1'][key])
        self.assertEqual(row['astr'], -2)
        self.assertEqual(row['haste'], 22)
        self.assertNotIn('asta', row)
        self.assertNotIn('private_note', row)
        self.assertNotIn('zone_rates', row)

    def test_best_chance_is_scoped_to_selected_zone(self):
        raw = capture_fixture()
        raw['zones'].append(raw['zones'][0] | dict(short_name='other', zoneidnumber=2, ruleset=2))
        raw['spawns'].append(raw['spawns'][0] | dict(id=2, zone='other'))
        raw['rules'] = [dict(ruleset_id=2, rule_name='Zone:GlobalLootMultiplier', rule_value='2')]
        index, details = project(raw)
        row = index['items'][0]
        self.assertTrue(index['zone_rates'])
        self.assertEqual(row['zone_rates'], {'test':50, 'other':75})
        self.assertEqual(row['best_rate'], 75)
        self.assertEqual(row['sources'], len(details['1']['sources']))

    def test_scripted_heart_has_no_invented_location(self):
        raw = capture_fixture()
        raw.update(era=1)
        raw['zones'][0].update(zoneidnumber=91,short_name='skyfire')
        raw['npcs'][0].update(id=91090,loottable_id=1068)
        raw['tables'][0].update(id=1068)
        raw['links'][0].update(loottable_id=1068,lootdrop_id=22277,mindrop=1,droplimit=1)
        raw['entries'][0].update(item_id=17122,lootdrop_id=22277,chance=100)
        raw['drops'][0].update(id=22277)
        raw['items'][0].update(id=17122,slots=0,bagslots=2)
        raw['items'].append(raw['items'][0] | {'id':217122})
        index,details=project(raw)
        self.assertEqual(set(details),{'17122'})
        self.assertEqual(index['items'][0]['dragon_rates'],{91090:100})
        self.assertEqual(details['17122']['sources'][0]['locations'],[])
        raw['zones'][0]['zoneidnumber']=90
        self.assertFalse(project(raw)[1])
        raw['zones'][0]['zoneidnumber']=91
        raw['era']=0
        self.assertFalse(project(raw)[1])

    def test_dragon_material_and_bonus_require_exact_source(self):
        raw=capture_fixture()
        raw.update(era=1)
        raw['zones'][0]['zoneidnumber']=89
        raw['npcs'][0].update(id=89154,loottable_id=331)
        raw['spawn_entries'][0]['npcID']=89154
        raw['tables'][0].update(id=331)
        raw['links'][0].update(loottable_id=331)
        raw['items'][0].update(slots=0)
        raw['items'].extend([raw['items'][0] | {'id':i} for i in [7731,59904]])
        self.assertEqual(set(project(raw)[1]),{'1'})
        raw['spawns'][0]['id']=18439
        index,details=project(raw)
        self.assertEqual(set(details),{'1','7731','59904'})
        self.assertAlmostEqual(details['7731']['sources'][0]['rate'][0],20)
        self.assertAlmostEqual(details['59904']['sources'][0]['rate'][0],20)
        raw['zones'][0]['zoneidnumber']=90
        self.assertFalse(project(raw)[1])

    def test_peak_roster_uses_saved_public_condition_then_default(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE spawn2(id,zone,_condition,cond_value);
            CREATE TABLE spawn_conditions(zone,id,value);
            CREATE TABLE spawn_condition_values(zone,id,value,instance_id);
            INSERT INTO spawn2 VALUES (1,'veeshan',1,1),(2,'veeshan',2,1),
                                      (3,'veeshan',0,1),(4,'sebilis',2,1);
            INSERT INTO spawn_conditions VALUES ('veeshan',1,1),('veeshan',2,0);
            INSERT INTO spawn_condition_values VALUES ('veeshan',2,1,42);
        """)
        query = 'WITH s AS (SELECT id FROM spawn2) SELECT id FROM spawn2 WHERE ' + SCOPES['spawns']
        self.assertEqual(sorted(db.execute(query)), [(1,), (3,), (4,)])
        db.execute("INSERT INTO spawn_condition_values VALUES ('veeshan',1,0,0),('veeshan',2,1,0)")
        self.assertEqual(sorted(db.execute(query)), [(2,), (3,), (4,)])

    def test_kunark_dragon_single_rolls(self):
        raw = capture_fixture()
        raw.update(era=1, era_name='Kunark')
        raw['rules'] = [dict(ruleset_id=1,rule_name='Zone:GlobalLootMultiplier',rule_value='4')]
        raw['zones'][0]['zoneidnumber'] = 89
        raw['npcs'][0].update(id=89154,loottable_id=331)
        raw['spawn_entries'][0]['npcID'] = 89154
        raw['tables'][0]['id'] = 331
        raw['links'][0].update(loottable_id=331,lootdrop_id=990101,mindrop=1,droplimit=1,probability=20)
        raw['drops'][0]['id'] = raw['entries'][0]['lootdrop_id'] = 990101
        raw['entries'][0]['chance'] = 100
        self.assertAlmostEqual(project(raw)[1]['1']['sources'][0]['rate'][0],20)
        raw['zones'][0]['zoneidnumber'] = 90
        self.assertAlmostEqual(project(raw)[1]['1']['sources'][0]['rate'][0],59.04)
        heart = dict(id=17122, bagslots=2)
        self.assertEqual(quality_outputs(heart,{217122:{}},[2000,500,700]),{17122:1.0})

    def test_independent_rolls_use_global_multiplier(self):
        self.assertAlmostEqual(drop_probability([entry()], {1: 1}, 0, 0, 100, 1, 4), .9375)

    def test_weighted_pool_uses_all_items_including_non_equipment(self):
        self.assertAlmostEqual(drop_probability([entry(1, 10), entry(2, 90)], {1: 1}, 1, 1, 100, 1, 1), .1)

    def test_optional_weighted_rolls_and_minimum(self):
        # P(pool rolls)=1-(.9*.9)=.19; target share=.5
        self.assertAlmostEqual(drop_probability([entry(1, 10), entry(2, 10)], {1: 1}, 2, 0, 50, 1, 1), .5*(1-.905**2))
        self.assertAlmostEqual(drop_probability([entry(1, 10), entry(2, 10)], {1: 1}, 2, 1, 100, 1, 1), 1-.5*.905)

    def test_quality_is_per_copy_not_multiplied_after_at_least_one(self):
        self.assertAlmostEqual(drop_probability([entry(1, 100)], {1: .01}, 0, 0, 100, 1, 4), 1-.99**4)
        self.assertAlmostEqual(drop_probability([entry(1, 50, 3)], {1: .2}, 1, 1, 100, 1, 1), 1-.8*.9**2)

    def test_zero_and_boundary_cases(self):
        self.assertEqual(drop_probability([entry(1, 0)], {1: 1}, 1, 1, 100, 1, 1), 0)
        self.assertEqual(drop_probability([entry(1, 100)], {1: 1}, 0, 0, 0, 1, 4), 0)
        self.assertEqual(drop_probability([entry(1, 100)], {1: 1}, 1, 3, 100, 1, 1), 1)

    def test_over_100_is_a_weight_or_guaranteed_roll(self):
        self.assertAlmostEqual(drop_probability([entry(1,150),entry(2,50)],{1:1},1,0,100,1,1),.75)
        self.assertEqual(drop_probability([entry(1,150)],{1:1},0,0,100,1,1),1)

    def test_missing_quality_falls_back_to_normal(self):
        items={1: dict(id=1, slots=4, bagslots=0), 200001: dict(id=200001)}
        self.assertEqual(quality_outputs(items[1], items, [2000,500,100]), {1:.8,200001:.2})

    def test_configured_quality_band_applies_to_all_eligible_families(self):
        variants = {1, 200001, 400001, 600001}
        for item in (dict(slots=4, itemtype=10), dict(slots=4, itemtype=8),
                     dict(slots=4, itemtype=1), dict(slots=4, itemtype=29),
                     dict(slots=0, bagslots=8)):
            item['id'] = 1
            with self.subTest(item=item):
                self.assertEqual(quality_outputs(item, variants, [2000, 500, 700]),
                                 {1: .68, 200001: .20, 400001: .05, 600001: .07})
                self.assertEqual(quality_outputs(item, variants, [2000, 500, 100]),
                                 {1: .74, 200001: .20, 400001: .05, 600001: .01})
                self.assertEqual(quality_outputs(item, variants - {600001}, [2000, 500, 700]),
                                 {1: .75, 200001: .20, 400001: .05})
        self.assertEqual(quality_outputs(dict(id=1, slots=0), variants, [2000, 500, 700]), {1: 1})

    def test_content_flags_all_for_runtime_any_for_sql(self):
        row=dict(min_expansion=-1,max_expansion=0,content_flags='a,b',content_flags_disabled='c')
        self.assertFalse(content_passes(row,0,{'a'},{'c'}))
        self.assertTrue(content_passes(row,0,{'a'},{'c'},sql=True))
        self.assertFalse(content_passes(row,1,{'a','b'},{'c'}))
        self.assertFalse(content_passes(dict(content_flags_disabled='unknown'),0,set(),set()))

    def test_projection_preserves_source_and_excludes_nonpublic_fields(self):
        raw=capture_fixture();raw['items'][0]['private_note']='must not escape'
        index,details=project(raw)
        self.assertEqual(len(index['items']),1)
        self.assertEqual(details['1']['sources'][0]['rate'],[50,50])
        self.assertEqual(details['1']['sources'][0]['npc'],'a test mob')
        self.assertNotIn('private_note',details['1'])
        self.assertNotIn('minstatus',details['1'])

    def test_disabled_and_out_of_era_paths_cannot_expose_items(self):
        for kind,change in [('disabled_spawns',{'spawn2_id':1,'disabled':1}),
                            ('spawns',{'min_expansion':1}),('drops',{'content_flags':'unavailable'}),
                            ('zones',{'min_status':80}),('items',{'minstatus':80})]:
            raw=capture_fixture()
            if kind=='disabled_spawns':raw[kind].append(change)
            else:raw[kind][0].update(change)
            self.assertEqual(project(raw)[0]['items'],[],kind)

    def test_global_zero_filters_are_unrestricted_and_levels_are_resolved(self):
        raw=capture_fixture();raw['npcs'][0].update(loottable_id=0,maxlevel=11,rare_spawn=1,raid_target=1)
        raw['global_loot']=[dict(id=1,loottable_id=1,enabled=1,min_level=11,max_level=0,
            rare=0,raid=0,hot_zone=0,zone='',race='',**{'class':'','bodytype':''})]
        index,details=project(raw)
        self.assertEqual(details['1']['sources'][0]['rate'],[0,50])
        raw['npcs'][0]['skip_global_loot']=1
        self.assertEqual(project(raw)[0]['items'],[])

    def test_native_large_pool_default_precedes_missing_definitions(self):
        raw=capture_fixture();raw['links'][0].update(mindrop=1,droplimit=0)
        raw['entries'] += [raw['entries'][0]|{'item_id':100+i} for i in range(100)]
        raw['items'].append(raw['items'][0]|{'id':2,'slots':0})
        raw['entries'].append(raw['entries'][0]|{'item_id':2})
        # A mandatory roll followed by nine optional weighted rolls, even though
        # the available pool is small. Counting only existing items gives 50%.
        self.assertAlmostEqual(project(raw)[1]['1']['sources'][0]['rate'][0],100*(1-.5*.625**9))


if __name__=='__main__': unittest.main()
