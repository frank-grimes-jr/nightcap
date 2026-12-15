from setup import *
from pathlib import Path
from collections import Counter
import csv,hashlib
o=a/'round7'
doc=Path('docs/qa/kunark')
read=lambda f:list(csv.DictReader(f.open(encoding='utf-8-sig')))
def write(f,rows):
 with f.open('w',newline='',encoding='utf8') as fd:
  out=csv.DictWriter(fd,fieldnames=list(rows[0]),lineterminator='\n');out.writeheader();out.writerows(rows)
mapping={int(r['id']):r for r in read(a/'round6/candidate.csv')}
assert set(mapping)==set(map(int,json.loads((o/'verified-ids.json').read_text()))) and len(mapping)==304
classic={int(v.split('\t')[-1]) for v in (q/'rewards/installed/routes0.tsv').read_text(encoding='utf-8-sig').splitlines()}
assert not classic.intersection({i%200000 for i in mapping})
rows=json.loads((a/'round6/matrix.json').read_text())
rows=[r for r in rows if int(r['id']) in mapping]
assert len(rows)==304
profile=lambda k:{v['profile']:v for v in json.loads((o/(k+'-result.json')).read_text())['builds']}
v=profile('after');base=profile('before');full=profile('full7')
effects=[]
for i,r in mapping.items():
 effect=max(int(r['focuseffect']),int(r['worneffect']))
 if r['focuseffect']==r['before_focuseffect'] and r['worneffect']==r['before_worneffect']:continue
 key='effect'+str(i)
 attr={2191:'atk',2687:'regen',3513:'dd',3537:'mana',3525:'speed'}[effect]
 diff=v[key]['probe7'][attr]-base[key]['probe7'][attr]
 if attr=='dd':
  assert full['dd'+str(i)+'x15']['probe7']['dd']==0
  dd=[full['dd'+str(i)+'x'+str(spell)]['probe7']['dd'] for spell in [732,1658,1637,1641]]
  assert len(set(dd))==1 and dd[0]>0
  diff=dd[0]
 if attr in ['speed','dd','mana']:diff/=40
 effects.append(dict(id=i,effect=effect,attribute=attr,delta=diff))
print(Counter((x['attribute'],x['delta']) for x in effects))
assert len(effects)==44 and all(x['delta']>0 for x in effects)
write(doc/'continuity-effects.csv',effects)
sets=[]
for c in range(1,17):
 for p in ['empty','scales','heals','damage','melee']:
  key=p+str(c);u=full[key];eq=u['equipped_items']
  assert len(eq)==20 and len({i['slot'] for i in eq})==20
  assert sum(len(it['augments']) for it in eq)==(0 if p=='empty' else 8 if p=='scales' else 14)
  sets.append(dict(primary=c,variant=p,**{k:u[k] for k in ['hp','mana','ac_sum','heal_amount','spell_damage','heroic_wis','heroic_int','avoidance','shielding']}))
write(doc/'continuity-sets.csv',sets)
results=read(o/'combat.csv')+read(o/'stack7.csv')+read(o/'caster7.csv')
assert len(results)==len({(v['plan'],v['boss'],v['seed']) for v in results})==385
write(doc/'continuity-combat.csv',sorted(results,key=lambda x:(x['plan'],x['boss'],x['seed'])))
write(doc/'continuity-items.csv',[dict(r,**{k:mapping[int(r['id'])][k] for k in ['augslot3type','focuseffect','focustype','worneffect','worntype']},oldfocus=r['focuseffect'],oldworn=r['worneffect'],oldft=r['focustype'],oldwt=r['worntype']) for r in rows])
print('validated',len(sets),len(results),len(rows))
