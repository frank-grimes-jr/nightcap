from lib import *
o=q/'encounters'
for name,s in {
 'extra':"""select ruleset_id,rule_name,rule_value from rule_values where ruleset_id in (0,20) and rule_name regexp 'GlobalLootMultiplier|LootTier|Expansion:Current';select description,loottable_id,min_expansion,max_expansion,zone from global_loot where enabled=1;
select s.zone,d.* from spawn2 s join spawn2_disabled d on d.spawn2_id=s.id join zone z on z.short_name=s.zone and z.version=0 where z.expansion=1;
select count(*) from nightcap_dungeon_spawns where zone_id in (select zoneidnumber from zone where expansion=1 and version=0);
select count(*) from zone_state_spawns where zone_id in (select zoneidnumber from zone where expansion=1 and version=0) and instance_id=0;
select group_concat(distinct spawngroupid) from spawnentry where npcid in(108509,108510,108511,108512,108513,108517);
select count(*) from items where id between 963220 and 963228;
select count(*) from rule_values where ruleset_id=20;""",
 'proc':"""select id,name,targettype,aoerange,resisttype,resistdiff,effectid1,effectid2,effectid3 from spells_new where id in (select attack_proc from npc_spells union select defensive_proc from npc_spells union select range_proc from npc_spells)""",
 'timers':"""select t.id,t.duration,t.expire_at from respawn_times t join spawn2 s on s.id=t.id join zone z on z.short_name=s.zone and z.version=0 where z.expansion=1 and t.instance_id=0""",
 'classic':"""select distinct n.id,n.name,n.level,n.hp,n.maxdmg,n.attack_delay,n.special_abilities,n.npc_spells_id from zone z join spawn2 s on s.zone=z.short_name join spawnentry e on e.spawngroupID=s.spawngroupID join npc_types n on n.id=e.npcID where z.expansion=0 and z.version=0 and n.name regexp 'Lord_Nagafen|Lady_Vox|Cazic_Thule|Master_Yael|Innoruuk|Eye_of_Veeshan' and n.level>=50""",
 'checkloot':"""select lootdrop_id,count(*) from lootdrop_entries where disabled_chance>0 group by lootdrop_id""",
 'mechanics':"""select id,name,level,hp,maxdmg,npc_spells_id,raid_target,loottable_id from npc_types where id between 108000 and 108599 and name regexp 'Phara_Dar|Silverwing|Druushk|Nexona|Hoshkar|Xygoz'"""
}.items():(o/(name+'.tsv')).write_text(sql(s),encoding='utf8')
for p in ['common/rulesys.cpp','zone/zone_loot.cpp','zone/zone_loot_tables.cpp','zone/zone_lootdrops.cpp','zone/zone_lootdrop.cpp']:
 (o/p.split('/')[-1]).write_bytes(run(b,'sh','-c',f'cat {w}/source/{p} 2>/dev/null || true').replace(b'\r',b''))
