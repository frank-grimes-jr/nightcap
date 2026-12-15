from setup import *
import csv,collections as co
o=a/'round6'
csvread=lambda f:list(csv.DictReader(open(f,encoding='utf-8-sig')))
routes={int(r['base']):r for r in csvread(a/'round5/routes.csv')}
classic={int(row.split('\t')[-1]) for row in (q/'rewards/installed/routes0.tsv').read_text(encoding='utf-8-sig').splitlines()}
groups={int(r['id']):r['group'] for r in csvread('docs/qa/kunark/progression.csv')}
groups.update({10913:'peak',24616:'peak'})
effects={4543:3537,4564:3537,4529:3525,4571:3525,1608:3537,1629:3513,5819:3525,1611:2687,4133:2687,62233:2191,55498:2191}
ids=sorted(i for i in groups if i in routes and i not in classic and int(routes[i]['slots']) in (4,128,4096,131072,262144,524288))
assert effects.keys()<=set(ids)
where=','.join(str(i+offset) for i in ids for offset in [0,200000,400000,600000])
fields='id,name,slots,classes,augslot3type,augslot3visible,augslot3unk2,focuseffect,focustype,worneffect,worntype,clickeffect,proceffect,augtype,itemclass'
s=f'select {fields} from items where id in ({where}) order by id'
assert query(s)==sql(s)
rows=[dict(zip(fields.split(','),line.split('\t'))) for line in query(s).splitlines()]
print(len(ids),len(rows),co.Counter((r['augslot3type'],r['augslot3visible'],r['augslot3unk2']) for r in rows))
for r in rows:
 i=int(r['id'])%200000
 if i in effects and (int(r['focuseffect'])>0 or int(r['worneffect'])>0 or int(r['worntype']) or int(r['focustype'])):print(r['name'],r['focuseffect'],r['worneffect'],r['worntype'],r['focustype'])
print('scope',[(i,routes[i]['name']) for i in ids if groups[i]=='raid'])
(o/'matrix.json').write_text(json.dumps(rows))
