from lib import *
src=(q/'extract.py').read_text().split('assert sql(')[0]
exec(src)
fields+=['bardtype','bardvalue','clicktype','clicklevel2','augrestrict','itemclass','races','aagi','astr','awis','aint','asta','adex','acha']
q=q/'progression'
for era in (0,1):
 s=route.replace('z.expansion=1','z.expansion='+str(era)).replace('<=1','<='+str(era)).replace('>=1','>='+str(era))
 s=s.replace(" AND i.itemtype NOT IN(27,54)"," AND i.itemtype NOT IN(27,54) AND (d.npc_min_level<=0 OR d.npc_min_level<=n.level) AND (d.npc_max_level<=0 OR d.npc_max_level>=n.level)")
 s=s.replace(' WHERE z.expansion=',""" LEFT JOIN spawn_conditions sc ON sc.zone=s.zone AND sc.id=s._condition
 WHERE (s._condition=0 OR sc.value>=s.cond_value) AND e.condition_value_filter=IF(s._condition=0,1,sc.value) AND z.expansion=""")
 r=sql(s)
 keys=sorted({int(row.split('\t')[-1]) for row in r.splitlines()})
 print(era,len(keys),flush=True)
 (q/f'routes{era}.tsv').write_text(r,encoding='utf8')
 ids=','.join(str(k+off) for k in keys for off in [0,200000,400000,600000])
 data=sql('select '+','.join('i.'+f for f in fields)+' from items i where id in ('+ids+') order by id')
 (q/f'items{era}.tsv').write_text('\t'.join(fields)+'\n'+data,encoding='utf8')



