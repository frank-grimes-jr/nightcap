from lib import *
o=q/'rewards'
print(sql("""select id,name,hp,mana,attack,damage,delay from items where id in (5127,605127,605149,5149);select item_id,componentcount,successcount from tradeskill_recipe_entries where recipe_id=9814;
select n.race, count(*),left(group_concat(distinct n.name),95) from npc_types n where npc_faction_id=673 group by race;
select table_name,group_concat(column_name order by ordinal_position) from information_schema.columns where table_schema='peq' and table_name in ('npc_faction','npc_faction_entries','lootdrop') group by table_name;
select group_concat(id) from npc_types where npc_faction_id=673 and race=40 and id between 78000 and 110000;
select name,id from items where id in(14787,14795,14785);"""))
print(run(g,'sh','-c','cd quests; grep -rnE "\\b(14787|14795|605127|5149|5127)\\b" --include="*.pl" --include="*.lua" |cut -c1-120|head -12').decode())
