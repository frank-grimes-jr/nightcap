"""Prepare wiki source; publish nowhere. Catalog changes require a verified release."""
import argparse,json,gzip,re,sys,hashlib
from copy import deepcopy
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'tools'))
import item_stat_rounding as policy

SNAPSHOT_SHA256='1ac07e89fe86af87d1855d6657ced0b0d03c8b86cbb36a88e3c7d1e2ca1017ca'
POLICY_SHA256='35641da5dfda6937f3afa81a79dd6fef3c04756bd1adc647351d861823850711'
SOURCE='docs/items/stat-rounding-20261205/README.md; verified production rounding'

def stat_field(label):
 key=' '.join(label.casefold().split())
 mapping={'armor class':'ac','ac':'ac','hp':'hp','mana':'mana','healing amount':'healamt','heal amount':'healamt','spell damage':'spelldmg'}
 for short in ('str','sta','agi','dex','wis','int','cha'):
  mapping[short]='a'+short;mapping['heroic '+short]='heroic_'+short
 for word,short in [('magic','mr'),('fire','fr'),('cold','cr'),('disease','dr'),('poison','pr')]:
  for suffix in ('resist','resistance'):mapping['heroic '+word+' '+suffix]='heroic_'+short
  mapping['heroic '+short]='heroic_'+short
 return mapping.get(key)

def approved_rows():
 data=(HERE/'catalog.json.gz').read_bytes()
 assert hashlib.sha256(data).hexdigest()==SNAPSHOT_SHA256,'Public snapshot changed; review required'
 assert hashlib.sha256((ROOT/'tools/item_stat_rounding.py').read_bytes()).hexdigest()==POLICY_SHA256,'Policy changed; review required'
 items=json.loads(gzip.decompress(data))['items']
 rows={r['id']:policy.apply(r) for r in items}
 assert len(rows)==len(items),'Duplicate snapshot IDs'
 return rows

def refresh_catalog(catalog, rows, native=False):
 """Preserve the exact public membership and all non-policy values."""
 result=deepcopy(catalog)
 groups=[result['items']]
 if 'chapterhouse' in result:groups.append(result['chapterhouse']['items'])
 for group in groups:
  assert len({r['id'] for r in group})==len(group),'Duplicate public IDs'
  for item in group:
   assert item['id'] in rows,('Missing public item',item['id'])
   target=rows[item['id']]
   if native:
    for field in policy.FIELDS & item.keys():item[field]=target[field]
   else:
    for label in item.get('stats',{}):
     field=stat_field(label)
     if field:item['stats'][label]=target[field]
 result['updated']='2026-12-05'
 result['sources']=list(dict.fromkeys(result['sources']+[SOURCE]))
 if 'chapterhouse' in result:
  result['chapterhouse']['updated']='2026-12-05'
  result['chapterhouse']['sources']=list(dict.fromkeys(result['chapterhouse']['sources']+[SOURCE]))
 return result

def raid_projection(config, config_bytes, rows):
 assert len({r['id'] for r in config})==len(config),'Duplicate raid IDs'
 return dict(updated='2026-12-05',source=SOURCE,
  config_sha256=hashlib.sha256(config_bytes).hexdigest(),
  items={str(item['id']):{field:rows[item['id']][field]
   for field in item['stats'] if field in policy.FIELDS} for item in config})

def refresh_ashen(article, rows, ident):
 assert article['slug']=='item-'+str(ident) and 961020<=ident<=961023
 assert ident in rows,'Missing Ashen item'
 result=deepcopy(article);seen=set();ids=[]
 def replace(match):
  label,value=match.group(2),match.group(4)
  if label=='Item ID':ids.append(int(value))
  field=stat_field(label)
  if not field:return match[0]
  assert field not in seen,('Duplicate stat label',label)
  assert re.fullmatch(r'-?\d+',value),('Noninteger stat cell',label)
  seen.add(field)
  return match.group(1)+label+match.group(3)+str(rows[ident][field])+match.group(5)
 result['body']=re.sub(r'(<tr><th scope="row">)([^<]+)(</th><td>)([^<]*)(</td></tr>)',replace,result['body'])
 assert ids==[ident] and seen=={'ac','hp','mana','heroic_sta','heroic_int'},'Ashen public table shape changed'
 result['updated']='2026-12-05';result['sources']=list(dict.fromkeys(result['sources']+[SOURCE]))
 return result

def catalog_updates(rows):
 updates={}
 for name,native in [('catalog.json',False),('last-lantern-catalog.json',True)]:
  path=ROOT/'wiki'/name;updates[path]=refresh_catalog(json.loads(path.read_bytes()),rows,native)
 raw=(ROOT/'config/classic-raid-augments.json').read_bytes()
 updates[ROOT/'wiki/raid-augment-stats.json']=raid_projection(json.loads(raw),raw,rows)
 for ident in range(961020,961024):
  path=ROOT/'wiki/articles'/f'item-{ident}.json'
  updates[path]=refresh_ashen(json.loads(path.read_bytes()),rows,ident)
 return updates

def main():
 p=argparse.ArgumentParser();p.add_argument('--deployed',action='store_true');a=p.parse_args()
 label='Live testing; player acceptance remains open.' if a.deployed else 'Candidate; not yet deployed.'
 if a.deployed:
  receipt=json.loads((HERE/'ops/production-verified.json').read_bytes())
  assert receipt['result']=='PASS' and receipt['workers']==12 and receipt['gateway_open']
  updates=catalog_updates(approved_rows())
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
  for path,data in updates.items():path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

 print(label)
if __name__=='__main__':main()
