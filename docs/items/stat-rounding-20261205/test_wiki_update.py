"""Public rounding projections preserve reachable rewards and protected data."""
import copy,json,sys,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'wiki'))
import wiki_update as update
import last_lantern_catalog,raid_augment_catalog

class PublicProjectionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows=update.approved_rows()
 def test_lantern_missing_catalog_regression_and_rendered_values(self):
  old=json.loads((ROOT/'wiki/last-lantern-catalog.json').read_bytes())
  new=update.refresh_catalog(old,self.rows,native=True)
  self.assertEqual(len(new['items']),100)
  self.assertEqual([r['id'] for r in old['items']],[r['id'] for r in new['items']])
  changed=0
  for before,after in zip(old['items'],new['items']):
   for field in before:
    if field in update.policy.FIELDS:self.assertEqual(after[field],self.rows[after['id']][field])
    else:self.assertEqual(before[field],after[field],field)
   changed+=before!=after
  self.assertGreater(changed,0)
  first=new['items'][0];self.assertEqual((first['ac'],first['hp'],first['mana'],first['aint']),(5,10,15,5))
  page=next(p for p in last_lantern_catalog.articles(new) if p['slug']=='item-964000')
  self.assertIn('>AC</th><td>5</td>',page['body'])
  self.assertIn('>Magic resist</th><td>2</td>',page['body'])
  self.assertEqual(update.refresh_catalog(new,self.rows,True),new)
 def test_label_variants_and_protected_stats(self):
  item=self.rows[964000]
  old=dict(items=[dict(id=964000,stats={'Armor class':4,'AC':4,'mana':12,'Heroic cold resistance':1,'HEROIC MR':1,'Cold resist':2,'Shielding (%)':2,'Damage':7,'Delay':23})],sources=[],updated='old')
  new=update.refresh_catalog(old,self.rows)
  stats=new['items'][0]['stats']
  self.assertEqual((stats['AC'],stats['Armor class'],stats['mana']),(5,5,15))
  self.assertEqual(stats['Heroic cold resistance'],item['heroic_cr'])
  for label in ['Cold resist','Shielding (%)','Damage','Delay']:self.assertEqual(stats[label],old['items'][0]['stats'][label])
  with self.assertRaises(AssertionError):update.refresh_catalog(old,{})
 def test_raid_projection_does_not_change_config_or_protected_effects(self):
  raw=(ROOT/'config/classic-raid-augments.json').read_bytes();config=json.loads(raw);before=copy.deepcopy(config)
  projection=update.raid_projection(config,raw,self.rows)
  self.assertEqual(projection['items']['963200'],{'healamt':10,'heroic_wis':5})
  self.assertEqual(projection['items']['963213'],{})
  self.assertEqual(config,before)
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'projection.json';p.write_text(json.dumps(projection))
   self.assertEqual(raid_augment_catalog.verified_stats(p,config,raw),projection['items'])
   with self.assertRaises(AssertionError):raid_augment_catalog.verified_stats(p,config,raw+b' ')
   projection['items'].pop('963200');p.write_text(json.dumps(projection))
   with self.assertRaises(AssertionError):raid_augment_catalog.verified_stats(p,config,raw)
 def test_ashen_table_rejects_identity_or_label_drift(self):
  old=json.loads((ROOT/'wiki/articles/item-961020.json').read_bytes())
  new=update.refresh_ashen(old,self.rows,961020)
  self.assertIn('>AC</th><td>5</td>',new['body'])
  self.assertEqual(old['body'].split('<h2 id="source">')[1],new['body'].split('<h2 id="source">')[1])
  broken=copy.deepcopy(old);broken['body']=broken['body'].replace('>AC</th>','>Armor mystery</th>')
  with self.assertRaises(AssertionError):update.refresh_ashen(broken,self.rows,961020)
  with self.assertRaises(AssertionError):update.refresh_ashen(old,self.rows,961021)
 def test_raid_renderer_uses_public_stats_and_preserves_nonstat_rules(self):
  raw=(ROOT/'config/classic-raid-augments.json').read_bytes();config=json.loads(raw)
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);(root/'wiki').mkdir();(root/'config').mkdir()
   (root/'config/classic-raid-augments.json').write_bytes(raw)
   (root/'wiki/raid-augment-stats.json').write_text(json.dumps(update.raid_projection(config,raw,self.rows)))
   pages=[dict(slug='zone-'+z,title=z,body='') for z in set(raid_augment_catalog.ZONES.values())|{'hateplaneb'}]+[dict(slug='items',body='')]
   with patch.object(raid_augment_catalog,'__file__',str(root/'wiki/raid_augment_catalog.py')):
    result={p['slug']:p for p in raid_augment_catalog.add_raid_rewards(pages)}
   self.assertIn('+10 Healing Amount',result['item-963200']['body'])
   self.assertIn('+4 ATK',result['item-963201']['body'])
   self.assertIn('Lady Vox',result['item-963200']['body'])
   self.assertIn('25%',result['item-963200']['body'])
   self.assertIn('120-point rune',result['item-963213']['body'])
   self.assertEqual(result['item-963200']['updated'],'2026-12-05')
 def test_deployed_gate_precedes_projection_or_article_writes(self):
  with tempfile.TemporaryDirectory() as td,patch.object(update,'HERE',Path(td)),patch.object(sys,'argv',['wiki_update.py','--deployed']),patch.object(update,'catalog_updates') as plan:
   with self.assertRaises(FileNotFoundError):update.main()
   plan.assert_not_called()
 def test_all_catalog_updates_plan_without_writes(self):
  plans=update.catalog_updates(self.rows)
  self.assertEqual(len(plans),7)
  self.assertIn(ROOT/'wiki/last-lantern-catalog.json',plans)
  self.assertIn(ROOT/'wiki/raid-augment-stats.json',plans)

if __name__=='__main__':unittest.main()
