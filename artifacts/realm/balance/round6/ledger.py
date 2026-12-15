from setup import *
import collections as co,csv
o=a/'round6'
saved=json.loads((a/'round5/inputs.json').read_text())['worn51']['builds'][0]['aa_rank_ids']
owned=json.loads((a/'round5/accepted.json').read_text())
actual=sql('with recursive rr as (select aa_id rid,aa_value n,1 step,aa_id base from character_alternate_abilities where id=34 union all select r.next_id,n,step+1,base from rr join aa_ranks r on rr.rid=r.id where step<n and r.next_id>0) select rid,base,step,n,r.cost,a.name from rr join aa_ranks r on r.id=rr.rid left join aa_ability a on a.first_rank_id=rr.base order by step,rid')
rows=[r.split('\t') for r in actual.splitlines()]
print('records',len(rows),'cost',sum(int(x[4]) for x in rows),'same',saved==[int(r[0]) for r in rows]*2)
print(sql('select e_expended_aa_spent,aa_points_spent_old from character_data where id=34; select sum(aa_value),count(*) from character_alternate_abilities where id=34'))
missing=co.Counter()
for r in rows:
 if int(r[0]) not in {v['rank_id'] for v in owned}:missing[r[5]]+=int(r[4])
print(missing.most_common(20))
with open(o/'ledger.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['rank_id','first','step','owned','cost','name','replayed']);w.writerows(r+[int(r[0]) in {v['rank_id'] for v in owned}] for r in rows)
