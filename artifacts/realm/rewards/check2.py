from lib import *
print(sql("""select * from npc_faction where id in(673,9632);select * from npc_faction_entries where npc_faction_id=673;
select * from lootdrop where id in(777,963229);select * from loottable_entries where loottable_id=337;select * from lootdrop_entries where lootdrop_id=777 and item_id=1610;
select group_concat(id) from npc_types where loottable_id=337;
select id,name from items where id between 14780 and 14795 or id between 3053 and 3064;
select id,name from items where id in (5147,5148,5149,605148,605147);
select count(*) from npc_types where npc_faction_id=9632;select count(*) from loottable_entries where lootdrop_id=963229;select count(*) from lootdrop_entries where lootdrop_id=963229;
select group_concat(column_name) from information_schema.columns where table_schema='peq' and table_name='loottable_entries';"""))
print(run(g,'sh','-c','cd quests; grep -rnE "\\b4978\\b|\\b1478[34567]\\b" --include="*.pl" --include="*.lua" |cut -c1-115|head -19; which lua || true').decode())
