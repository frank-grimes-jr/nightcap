from lib import *
print(sql("""select zoneid,gridid,group_concat(number order by number) from grid_entries where zoneid=81 and gridid=134 group by zoneid,gridid;
select id,name,slots,classes,itemtype,reqlevel from items where id in (52009,20476,12448,612448,19953);
select n.name,n.qglobal,n.npc_faction_id from npc_types n where n.name like '%Doval%' or n.id in (81126,81205);
select id,name,base from faction_list where id in (441,440);"""))
print(run(b,'sh','-c',f'cd {w}; sed -n "288,326p" source/zone/loot.cpp; grep -in "summonitem(" source/zone/questmgr.cpp |head -6').decode())
