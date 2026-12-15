from lib import *
o=q/'encounters'
print(sql("""select s.spawn2_id,s.npc_id,n.name,s.enabled,s.hp,s.respawn_time,s.variance from zone_state_spawns s join npc_types n on s.npc_id=n.id where zone_id=108 and instance_id=0 and n.raid_target=1;
select n.id,n.name,n.skip_global_loot,n.attack_speed,n.attack_delay from npc_types n where n.raid_target=1 and n.id in (select e.npcID from spawnentry e join spawn2 s on s.spawngroupID=e.spawngroupID join zone z on s.zone=z.short_name where z.expansion=1 and z.version=0) and (n.id<108000 or n.id>108500) limit 24;
select id,name,level,hp,maxdmg,raid_target,loottable_id from npc_types where id in(90184,81126,90185,90186,102099);"""))
print(run(b,'sh','-c',f"""cd {w}/source; grep -nE "CheckGlobalLootTables|DropsGlobalLoot|skip_global_loot|global_loot" zone/loot.cpp zone/npc.cpp | head -15; grep -n 'GetSpecialAbility(SpecialAbility::QuadrupleAttack' zone/*.cpp|head""").decode())
for name in ['global/global_npc.pl','global/global_npc.lua']:
 (o/name.split('/')[-1]).write_bytes(run(g,'sh','-c',f'cat quests/{name} 2>/dev/null || true'))
