from data import *
rows=list(csv.DictReader((out/'ranks.csv').open(encoding='utf-8-sig')))
masks=list(csv.DictReader((out/'combinations.csv').open(encoding='utf-8-sig')))
aa={x['family']:x for x in rows}
print('cost',collections.Counter((i['kind'],int(i['cost'])>0) for i in rows))
print('top',[(n,min(int(r['PermanentCost']) for r in masks if r['Classes'].count('/')==n),max(int(r['PermanentCost']) for r in masks if r['Classes'].count('/')==n)) for n in range(3)])
print('mask',[(i,x['name'],x['mask'],x['ordinal']) for i,x in aa.items() if i in ('215','334','3837','150','30205')])
for level in (50,56,60):
 providers={classes[int(r['class'])-1] for r in csv.DictReader(open('tools/tests/fixtures/kunark_skill_caps.csv')) if r['skill']=='76' and int(r[str(level)])}
 cases=[r['Classes'] for r in masks if {'BRD','BST'}&set(r['Classes'].split('/'))]
 print(level,providers,len(cases),collections.Counter(k.count('/')+1 for k in cases if not providers&set(k.split('/'))))
print('grants/missing',len(set(x['family'] for x in rows if x['kind']=='grant')),len(set(x['id'] for x in rows if int(x['spell'])>0 and int(x['spell'])<65535)))
print('max lvl',collections.Counter(int(r['stocklevel']) for r in rows))
print('raw',sum(51<=r['level_req']<=60 and r['id'] not in P for r in R.values()))
print('raw enabled roots',[(v['id'],v['name']) for v in A.values() if v['enabled'] and v['first_rank_id'] in R and 51<=R[v['first_rank_id']]['level_req']<=60 and v['first_rank_id'] not in P][:10])
