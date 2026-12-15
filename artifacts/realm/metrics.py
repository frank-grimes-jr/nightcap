from pathlib import Path
exec((Path(__file__).parent/'summary.py').read_text().split("print('shared'")[0])
boss={102112:'Venril Sathir',89154:'Trakanon',91093:'Talendor'}
def groups(r):
 return {'All':set(r),'56+':{i for i in r if min(r[i])[0]>=56},'56+ except VP':{i for i in r if min(r[i])[0]>=56 and all(item[1]!='veeshan' for item in r[i])},'VP':{i for i in r if any(item[1]=='veeshan' for item in r[i])},'Bosses':{i for i in r if any(item[2] in boss for item in r[i])},**{name:{i for i in r if any(item[2]==n for item in r[i])} for n,name in boss.items()}}
def metrics(label,ids,t,limit):
 rows=[t[i+600000] for i in ids if i+600000 in t and t[i+600000]['reqlevel']<=limit]
 if not rows:return
 print(label,len(rows),*[sum(x[v]>0 for x in rows) for v in 'hp mana healamt spelldmg attack focuseffect worneffect'.split()],'noF/W',sum(max(row['focuseffect'],row['worneffect'])<=0 for row in rows),'medians',*[statistics.median([row[f] for row in rows if row[f]>0] or [0]) for f in 'hp mana healamt spelldmg attack ac'.split()])
for era,r,t,limit in [('classic',c,ct,50),('kunark',k,kt,60)]:
 for label,ids in groups(r).items():metrics(era+' '+label,ids,t,limit)
print('tierless',Counter(kt[i]['itemtype'] for i in k if i+600000 not in kt))
print('focus IDs',Counter(kt[i+600000]['focuseffect'] for i in groups(k)['56+'] if i+600000 in kt))
print('VP',len(groups(k)['VP']),'aged',sum(kt[i]['name'].startswith('Aged ') for i in groups(k)['VP']))
print('hp or mana without healing',[(i,kt[i]['name']) for i in groups(k)['Bosses'] if i+600000 in kt and kt[i+600000]['mana']>0 and kt[i+600000]['healamt']==0][:6])
for key in ['hp','mana','healamt','spelldmg','ac','attack','damage']:
 print(key, [sum(kt[i+off][key]>kt[i+off-200000][key] for i in groups(k)['56+'] if i+600000 in kt) for off in [200000,400000,600000]])

