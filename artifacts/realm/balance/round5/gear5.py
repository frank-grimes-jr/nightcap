from setup import *
import csv,collections as co
o=a/'round5'
def write(name,rows):
 with open(o/name,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(f):return list(csv.DictReader(open(q/f,encoding='utf-8-sig')))
routes=co.defaultdict(list)
for z,n,nm,l,i in csv.reader(open(q/'rewards/installed/routes1.tsv',encoding='utf-8-sig'),delimiter='\t'):routes[int(i)].append((int(l),z,int(n),nm))
classic=set(int(s.split('\t')[-1]) for s in open(q/'rewards/installed/routes0.tsv',encoding='utf-8-sig'))
odds={(int(r['NPC_ID']),int(r['Item_ID'])):r for r in read('pacing/current/Odds.csv')}
fields='id name slots classes itemtype reqlevel reclevel hp mana healamt spelldmg ac attack damage delay haste focuseffect worneffect clickeffect proceffect augslot1type augslot2type augslot3type clicktype clicklevel2 races loregroup'.split()
ids=sorted({i+off for i in routes if 0<i<200000 for off in (0,200000,400000,600000)})
def load(local):
 data={}
 for j in range(0,len(ids),1200):
  for line in sql('select '+','.join(fields)+' from items where id in ('+','.join(map(str,ids[j:j+1200]))+')',local).splitlines():
   r={k:(v if k=='name' else int(v)) for k,v in zip(fields,line.split('\t'))};data[r['id']]=r
 return data
items=load(False);shared=load(True)
print('items',len(items),len(shared))
diff=[];rows=[];coverage=[]
for i in routes:
 if i not in items:continue
 for k in range(4):
  idx=i+200000*k
  if idx not in items:continue
  r=items[idx]
  for key in ['clickeffect','focuseffect','worneffect','proceffect','augslot1type','augslot2type','augslot3type']:
   if r[key]!=items[i][key] or idx not in shared or r[key]!=shared[idx][key]:
    diff.append(dict(item=idx,name=r['name'],field=key,normal=items[i][key],qa=r[key],local=shared[idx][key] if idx in shared else 'missing'))
 if i in classic or i+600000 not in items:continue
 r=items[i+600000]
 if not r['slots'] or r['reqlevel']>60 or not r['classes']:continue
 for l,z,n,nm in sorted(set(routes[i])):
  data=odds.get((n,i))
  if not data or float(data['Any_pct'])<=0:continue
  rows.append(dict(base=i,zone=z,npc=nm,level=l,npcid=n,any_pct=data['Any_pct'],ascended_pct=data['Ascended_pct'],**r))
write('routes.csv',rows)
if diff:write('effects.csv',diff)
print('effect diff',len(diff),co.Counter(r['field'] for r in diff),[r['item'] for r in diff if r['field']=='clickeffect' and int(r['item'])>=600000][:15])
for j,name in enumerate('Warrior Cleric Paladin Ranger ShadowKnight Druid Monk Bard Rogue Shaman Necromancer Wizard Magician Enchanter Beastlord Berserker'.split()):
 for tier in ['Dungeon','Raid','VP']:
  raid={int(x['ID']) for x in read('pacing/current/Raids.csv')}
  v={r['base']:r for r in rows if r['classes']&(1<<j) and ('VP' if r['zone']=='veeshan' else 'Raid' if r['npcid'] in raid else 'Dungeon')==tier}
  coverage.append(dict(held=name,stage=tier,families=len(v),**{k:sum(r[k]>0 for r in v.values()) for k in ['hp','mana','healamt','spelldmg','attack','focuseffect','worneffect','clickeffect','proceffect','augslot3type']}))
write('classes.csv',coverage)
print(len(rows),len(set(r['base'] for r in rows)),coverage[6:9])
print('rules',sql("select rule_name,rule_value from rule_values where rule_name in ('World:ExpansionSettings','Character:MaxLevel') and ruleset_id in (1,10)",True))
