from lib import *
o=q/'encounters'
l=sorted(set(int(i) for r in (o/'lists.tsv').read_text().splitlines() for i in [r.split('\t')[j] for j in [3,5,6]] if int(i)>0))
(o/'procs.tsv').write_text(sql('select id,name,targettype,aoerange,resisttype,resistdiff,effectid1,effectid2,effectid3 from spells_new where id in ('+','.join(map(str,l))+')'))
print(sql("""select n.id,n.name,n.level,n.hp,n.maxdmg,n.attack_delay from npc_types n where n.name regexp '^(#)?(Lord_Nagafen|Lady_Vox|Cazic_Thule|Master_Yael|Innoruuk|Eye_of_Veeshan)$' and n.level>=50 and n.id<78000;
select * from global_loot where loottable_id=990001;
select te.loottable_id,te.lootdrop_id,te.probability,te.multiplier,te.droplimit,te.mindrop,d.item_id,d.chance,d.multiplier from loottable_entries te join lootdrop_entries d using(lootdrop_id) where te.loottable_id=990001;
select z.short_name,count(*),sum(s.is_corpse),sum(s.enabled=0) from zone_state_spawns s join zone z on z.zoneidnumber=s.zone_id and z.version=0 where z.expansion=1 and s.instance_id=0 group by z.short_name;"""))
print(run(b,'sh','-c',f'cd {w}/source; grep -nE "LoadRules\\(|default_ruleset|ruleset_id" common/rulesys.cpp|head -16; grep -l "Zone::GetLootTableEntries" zone/*.cpp').decode())
