from lib import *
import re
src=run(g,'cat','quests/skyfire/player.pl')
(q/'skyfire-stock.pl').write_bytes(src)
s=src.decode()
anchor='  if($doorid == 135) {'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
    # The original Ganak key is an additional route only for Kunark.
    my $original = quest::get_rule("Expansion:CurrentExpansion") eq "1";
    if ($original && !$client->KeyRingCheck(20884) && plugin::check_hasitem($client, 20884)) {
      $client->KeyRingAdd(20884);
    }''').replace('if($client->KeyRingCheck(69311) ||','if(($original && $client->KeyRingCheck(20884)) || $client->KeyRingCheck(69311) ||')
p=Path('server-mods/quests/skyfire/player.pl')
p.parent.mkdir(exist_ok=True)
assert not p.exists()
p.write_bytes(s.encode())
print(sql("""select id,name from items where (classes=64 or classes=32768) and slots in(131072,262144) and id in (select distinct item_id from lootdrop_entries) and id<20000 limit 9;
select id,zone,doorid,dest_zone,keyitem,lockpick from doors where id in(7145,7739,7408);
select group_concat(column_name) from information_schema.columns where table_name='loottable_entries' and table_schema='peq';
select id,name,augslot3type,augslot3visible,augslot3unk2 from items where id in(4516,604516) or slots=131072 and augslot3type=22 limit 4;
select count(*) from inventory where item_id between 963220 and 963228;
select column_name from information_schema.columns where table_schema='peq' and table_name='items' and column_name in ('source','created','updated','verified','minstatus','lorefile');"""))
print(run(g,'sha256sum','quests/skyfire/player.pl').decode())
print(run(g,'sh','-c','ls quests/skyfire/*player*;head -14 plugins/check_hasitem.pl').decode())
