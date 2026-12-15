import csv,statistics as st
R=list(csv.DictReader(open('deep.csv')))
for b,p,m in sorted(set((r['boss'],r['plan'],r['mode']) for r in R)):
 v=[r for r in R if (r['boss'],r['plan'],r['mode'])==(b,p,m)]
 def s(k):return sum(float(x[k]) for x in v)
 def med(k):return round(st.median(float(x[k]) for x in v),1)
 print(b[-2:],m if p=='cast' else p,sum(x['result']=='npc_death' for x in v),sum(x['result']=='player_death' for x in v),med('s'),med('left'),med('mana'),*[round(s(k)/s('s'),1) for k in ['gross','recovered','inc','dot']],*[round(q,2) for q in ([s('dd')/max(1,s('mana_dd')),s('hits'),s('paid'),s('casts')] if p=='cast' else [s('auto')/s('s'),med('debuff'),med('cures'),s('over')/max(1,s('healed')+s('over'))])])
