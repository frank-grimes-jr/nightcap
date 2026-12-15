from lib import *
o=q/'encounters'
print(sql("""select ruleset,group_concat(short_name) from zone where version=0 and expansion=1 group by ruleset;
select * from rule_sets; select * from variables where varname='RuleSet';
select table_name,group_concat(column_name) from information_schema.columns where table_schema='peq' and table_name in ('global_loot','spawn2_disabled','nightcap_dungeon_spawns','zone_state_spawns') group by table_name;
select s.zone,count(*) from spawn2 s join spawn2_disabled d on d.spawn2_id=s.id join zone z on z.short_name=s.zone and z.version=0 where z.expansion=1 group by s.zone;
select count(*) from global_loot where enabled=1;
select count(*) from (select te.loottable_id,te.lootdrop_id from loottable_entries te join npc_types n on n.loottable_id=te.loottable_id where n.raid_target=1 and n.id between 78000 and 109000 group by te.loottable_id,te.lootdrop_id,n.id having count(*)>1)t;"""))
print(sql("select * from global_loot where enabled=1 limit 4")[:520])
print(run(b,'sh','-c',f'cd {w}/source; grep -rinE "96322[0-8]|NightcapRaidAugment" zone/*.cpp common/*.h |head -12').decode())
