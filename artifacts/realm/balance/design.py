from setup import *
import csv
base=Path('docs/qa/kunark')
groups={int(r['id']):r['group'] for r in csv.DictReader(open(base/'progression.csv')) if r['group'] in ('class','raid')}
groups.update(dict.fromkeys([1628,5636,5638,10821,10845,10851,10912,10913,24616,24617,24629,24648],'peak'))
classic={int(r.split()[-1]) for r in open(q/'rewards/installed/routes0.tsv')}
print('overlap',groups.keys()&classic)
assert not groups.keys()&classic
I='hp mana healamt spelldmg attack shielding focuseffect damage'.split()
N='hp mindmg maxdmg hp_regen_rate MR CR FR'.split()
ids=[n+o for n in groups for o in [0,200000,400000,600000]]
dragons={108509:(380,105,110),108510:(700,120,120),108511:(470,100,110),108512:(450,100,115),108513:(500,110,100),108517:(480,110,105)}
pets=[563,564,578,579,593,594,610,611]
rows=[]
for table,fields,keys in [('items',I,ids),('npc_types',N,list(dragons)+pets)]:
 data=query(f"select id,name,{','.join(fields)} from {table} where id in ({','.join(map(str,keys))}) order by id")
 assert len(data.splitlines())==len(keys),(len(data.splitlines()),len(keys))
 for line in data.splitlines():
  k,name,*vals=line.split('\t');k=int(k);old=dict(zip(fields,map(int,vals)));v=old.copy()
  if table=='items':
   tier,n=divmod(k,200000);kind=groups[n]
   if tier==0:continue
   f=[0,.4,.7,1][tier]
   def add(col,num):v[col]+=5*round(f*num/5)
   add('hp',dict(peak=125,raid=85,**{'class':60})[kind])
   if v['mana'] or v['healamt'] or v['spelldmg'] or kind=='peak':add('mana',100 if kind=='peak' else 60)
   if v['healamt'] or n in (10851,10912,11668,1627):add('healamt',20 if kind=='peak' else 10)
   if v['spelldmg'] or n in (10845,24629,4582):add('spelldmg',25 if kind=='peak' else 15)
   if v['attack'] or n in (10913,24616,24617,5636,5638,10821,24648):add('attack',25 if kind=='peak' else 15)
   if n in (11585,11586,11587,11588,10851,4133,4516,4565,10913) and tier>=2:v['shielding']+=2 if kind=='peak' else 1
   if n in (11668,4582,10913) and v['focuseffect']<=0:v['focuseffect']=2341
   if n in (5636,5638,10821,24617):v['damage']=max(v['damage'],round({5636:38,5638:33,10821:40,24617:39}[n]*[0,.65,.82,1][tier]))
  elif k in dragons:
   kind='dragon';v['hp_regen_rate'],v['CR'],v['FR']=dragons[k]
  else:
   kind='pet';v['hp']=round(v['hp']*1.25/50)*50
   for c in ['mindmg','maxdmg']:v[c]=round(v[c]*1.2/5)*5
  for col in fields:
   if v[col]!=old[col]:rows.append([table,k,name,kind,col,old[col],v[col]])
with open(base/'combat.csv','w',newline='',encoding='utf8') as out:
 wri=csv.writer(out,lineterminator='\n');wri.writerow('table id name group field before after'.split());wri.writerows(rows)
print(len(rows))
