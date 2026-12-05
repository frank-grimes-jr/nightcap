"""Prepare wiki source; publish nowhere. Catalog changes require a verified release."""
import argparse,json,gzip,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'tools'))
import item_stat_rounding as policy

def main():
 p=argparse.ArgumentParser();p.add_argument('--deployed',action='store_true');a=p.parse_args()
 label='Live testing; player acceptance remains open.' if a.deployed else 'Candidate; not yet deployed.'
 if a.deployed:
  receipt=json.loads((HERE/'ops/production-verified.json').read_bytes())
  assert receipt['result']=='PASS' and receipt['workers']==12 and receipt['gateway_open']
 sections={
 'equipment':'<h2 id="rounded-existing-gear">Rounded stats on existing gear</h2><p><strong>'+label+'</strong> Positive AC, HP, mana, healing amount, spell damage, ordinary attributes and heroic stats round upward to multiples of five on stock and custom equipment and augments. This includes copies already equipped or stored, every quality and later-era definitions without unlocking them. Zero and negative stats stay. No replacement item is needed; reconnect after the server refresh.</p><p>Weapon damage/delay, effects, sockets, percentage bonuses and item training progress stay. Native storage limits are respected: attributes already at 126 or 127 remain rather than overflowing. Existing invalid values are flagged separately. Recommended-level scaling, buffs and other percentage calculations can still produce uneven totals.</p>',
 'features':'<h2 id="rounded-existing-gear">Rounded equipment stats</h2><p><strong>'+label+'</strong> Stock and custom gear and augments share upward stat rounding, including items already owned. See <a href="equipment.html#rounded-existing-gear">scope and exceptions</a>.</p>',
 'recent-changes':'<h2 id="rounded-existing-gear">December 5, 2026 · Existing gear rounding</h2><p><strong>'+label+'</strong> Extends rounding to stock and custom gear and augments, including existing copies. Preserves effects, weapon damage/delay, percentage bonuses and item identity. See <a href="equipment.html#rounded-existing-gear">the policy</a>. This extends the earlier December 4 stock-only pass.</p>'}
 for slug,section in sections.items():
  path=ROOT/'wiki/articles'/(slug+'.json');d=json.loads(path.read_bytes())
  d['body']=re.sub(r'<h2 id="rounded-existing-gear">.*?(?=<h2|\Z)','',d['body'],count=1,flags=re.S)
  d['body']=section+d['body'];d['updated']='2026-12-05'
  source='docs/items/stat-rounding-20261205/README.md; '+label
  d['sources']=[s for s in d['sources'] if not s.startswith('docs/items/stat-rounding-20261205/')]+[source]
  if a.deployed and slug=='equipment':
   d['body']=d['body'].replace('Custom rewards, existing effects, sockets, weapon damage and delay remain unchanged.','The December 4 pass preserved custom rewards; the later rounding extension above also covers their stats. Existing effects, sockets, weapon damage and delay remain unchanged.')
   d['body']=d['body'].replace('Existing augments retain their definitions and normal stacking limits.','Augment stats follow the later rounding extension; normal stacking limits remain.')
  path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 if a.deployed:
  path=ROOT/'wiki/catalog.json';d=json.loads(path.read_bytes());rows={r['id']:policy.apply(r) for r in json.loads(gzip.decompress((HERE/'catalog.json.gz').read_bytes()))['items']}
  mapping={'Armor class':'ac','AC':'ac','HP':'hp','Mana':'mana','Healing Amount':'healamt','Spell Damage':'spelldmg'}
  for label,field in [('STR','astr'),('STA','asta'),('AGI','aagi'),('DEX','adex'),('WIS','awis'),('INT','aint'),('CHA','acha')]:mapping[label]=field;mapping['Heroic '+label]='heroic_'+label.lower()
  for key,field in [('magic','mr'),('fire','fr'),('cold','cr'),('disease','dr'),('poison','pr')]:mapping['Heroic '+key+' resist']='heroic_'+field
  for r in d['items']+d.get('chapterhouse',{}).get('items',[]):
   if r['id'] not in rows:continue
   after=rows[r['id']]
   for label in list(r.get('stats',{})):
    if label in mapping:r['stats'][label]=after[mapping[label]]
  d['updated']='2026-12-05';d['sources'].append('docs/items/stat-rounding-20261205/README.md; verified production rounding')
  if 'chapterhouse' in d:d['chapterhouse']['updated']='2026-12-05'
  path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(label)
if __name__=='__main__':main()
