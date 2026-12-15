from lib import *
o=q/'encounters'
src=run(g,'cat','quests/veeshan/player.pl')
assert src==(q/'rewards/scripts/veeshan/player.pl').read_bytes()
script=r"""
use Test::More;
our ($client,$entity_list,$doorid,%up,@opened);
$client=bless {}, "Client"; $entity_list=bless {}, "EntityList";
sub EntityList::IsMobSpawnedByNpcTypeID { return $up{$_[1]} }
sub Client::Message {}
sub quest::forcedooropen {push @opened, $_[0]}
"""
script+=src.decode()+r"""
for $doorid (56,57) {
 for my $case ([[],[56,57]],[[108509,108511,108512,108513,108517],[56,57]],[[108053],[]]) {
  %up=map {$_=>1} @{$case->[0]}; @opened=(); EVENT_CLICKDOOR();
  is_deeply(\@opened,$case->[1],"door $doorid with NPCs @{$case->[0]}");
 }
}
done_testing;
"""
(o/'vp.t').write_text(script)
print(run(g,'perl','-',data=script.encode()).decode())
print(sql("""select s.zone,s.id,s.respawntime,s.variance,n.name,n.id,e.chance from spawn2 s join spawnentry e on e.spawngroupID=s.spawngroupID join npc_types n on n.id=e.npcID where n.id in (81205,81206,92067,92107,79056,103200) limit 15;
select d.item_id,group_concat(distinct n.name) from npc_types n join loottable_entries te on te.loottable_id=n.loottable_id join lootdrop_entries d using(lootdrop_id) where d.item_id in (963220,963221,963222,963223,963224,963225,963226,963227,963228) group by d.item_id;"""))
print(run(b,'sh','-c',f'cd {w}/source; grep -n -E "doorid|EVENT_CLICKDOOR" zone/doors.cpp |grep -E "EVENT_CLICKDOOR" |head').decode())
