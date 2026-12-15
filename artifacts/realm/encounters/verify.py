import csv,random,math
rng=random.Random(114)
odds={(r['NPC_ID'],r['Item_ID']):r for r in csv.DictReader(open('Odds.csv',encoding='utf-8-sig'))}
data=[r.strip().split('\t') for r in open('loot.tsv',encoding='utf8')]
for n,i in [('89154','4516'),('102112','4520'),('89154','963221'),('104014','1613'),('103200','5723'),('89154','6478')]:
 row=odds[n,i]
 pool=[r for r in data if r[0]==n and r[2]==row['Pools']]
 p=float(pool[0][3]);minimum=int(pool[0][6]);cap=int(pool[0][5]);w=[float(r[9]) for r in pool]
 assert minimum==cap or len(pool)==1
 count=0;asc=0;copies=0
 for k in range(50000):
  hits=0
  for repeat in range(4):
   if rng.random()*100>=p:continue
   for draw in range(cap):
    if draw>=minimum and rng.random()*100>=w[0]:continue
    x=rng.random()*sum(w)
    for r,weight in zip(pool,w):
     x-=weight
     if x<0:
      hits+=r[7]==i
      break
  count+=hits>0
  copies+=hits
  asc+=i!='963221' and any(rng.randrange(10000)<700 for _ in range(hits))
 print(row['Item'],round(count/500,3),row['Any_pct'],round(asc/500,3),row['Ascended_pct'])
 assert abs(count/500-float(row['Any_pct']))<0.8 and abs(asc/500-float(row['Ascended_pct']))<0.4
 assert abs(copies/50000-float(row['Expected_count']))<0.025
