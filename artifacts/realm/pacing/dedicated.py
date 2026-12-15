import collections
groups=collections.defaultdict(list)
for row in open('encounters/loot.tsv',encoding='utf8'):
 r=row.split('\t');groups[tuple(r[:3])].append(r)
for k,rs in groups.items():
 r=rs[0]
 if len(rs)==1 and r[3]=='100' and r[9]=='100' and (int(r[7]) in (7276,3887,3889,18170,30992,30989,7256,19952,19951,30993,19956,7236,69306,69308) or 19953<=int(r[7])<=19964):
  print(*k,r[5],r[6],r[7],r[8])
