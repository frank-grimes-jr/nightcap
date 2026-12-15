from lib import *
import re,csv,collections
zones=sql("select short_name from zone where expansion=1 and version=0").splitlines()
assert len(zones)==26 and all(n.isalnum() for n in zones)
scripts=run(g,'find',*['quests/'+n for n in zones],'-type','f').decode().splitlines()
rows=sql("""SELECT distinct z.short_name,s.id,n.id,n.name,n.level,e.chance,s._condition,s.cond_value,e.condition_value_filter,IF(s._condition=0,1,coalesce(sc.value,-1)),s.respawntime,s.spawngroupid
FROM zone z JOIN spawn2 s ON s.zone=z.short_name AND s.version IN (0,-1)
JOIN spawnentry e ON e.spawngroupID=s.spawngroupID JOIN npc_types n ON e.npcID=n.id
LEFT JOIN spawn_conditions sc ON sc.zone=s.zone AND sc.id=s._condition
WHERE z.expansion=1 and z.version=0 AND s.min_expansion<=1 AND (s.max_expansion=-1 OR s.max_expansion>=1)
AND e.min_expansion<=1 AND (e.max_expansion=-1 OR e.max_expansion>=1)
AND COALESCE(s.content_flags,'')='' AND COALESCE(s.content_flags_disabled,'')=''
AND COALESCE(e.content_flags,'')='' AND COALESCE(e.content_flags_disabled,'')='' ORDER BY 1,2,3""")
by_zone=collections.defaultdict(set)
for f in scripts:
 p=Path(f)
 if p.suffix in ('.pl','.lua'):by_zone[p.parent.name].add(p.name)
summary=[]
with (q/'Kunark-routes.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wri=csv.writer(f)
 wri.writerow(['zone','spawn','npc id','npc','level','chance','condition','threshold','filter','default','respawn seconds','group','default eligible','script candidates'])
 for z in sorted(zones):
  data=by_zone[z]; active=set();npcs=set();matches=set();crowded=set()
  for r in rows.splitlines():
   if not r.startswith(z+'\t'):continue
   parts=r.split('\t')
   zone,spawn,npc,name,level,chance,condition,minimum,filterval,value,delay,group=parts
   ok=float(chance)>0 and (not int(condition) or int(value)>=int(minimum)) and int(filterval)==int(value)
   candidates=sorted({k+ext for k in [npc,name,name.lstrip('#'),name.replace('‘','-').replace(chr(39),'-')] for ext in ['.pl','.lua']}&data)
   if ok:
    active.add(spawn);npcs.add(npc)
    if candidates:matches.add(npc)
    if len(candidates)>1:crowded.add(npc)
   wri.writerow(parts+[int(ok),' '.join(candidates)])
  summary.append([z,len(active),len(npcs),len(data),len(matches),len(crowded)])
with (q/'zone-summary.csv').open('w',newline='') as f:
 wri=csv.writer(f);wri.writerow(['zone','placements','npc types','files','matched','multiple candidates']);wri.writerows(summary)
print('zones, totals',len(summary),[sum(r[i] for r in summary) for i in range(1,6)])
print([r for r in summary if r[0]=='veeshan'])
