from lib import *
print(sql("""show tables like '%era%';show tables like '%spell%';select group_concat(column_name) from information_schema.columns where table_schema='peq' and table_name='items' and column_name regexp 'era|expansion|source';
select * from spawn_conditions where zone='veeshan';
select distinct s.zone,s._condition,s.cond_value,s.version from spawn2 s join spawnentry e on e.spawngroupID=s.spawngroupID where e.npcID between 108500 and 108517;
select count(*) from (select spawngroupID, count(*) c from spawnentry where spawngroupID in(select spawngroupID from spawnentry where npcID in(89139,103161)) group by spawngroupID having c=1) e;
select name,level,npc_spells_id,raid_target,special_abilities from npc_types where id in(89181,102126,90174,90180,90184,81126)"""))
print(run(b,'sh','-c',f'cd {w}; tail -2 pacing.log|cut -c1-90; grep -inE "spawncondition|spawn_condition" source/zone/perl*.cpp|head -10').decode())
