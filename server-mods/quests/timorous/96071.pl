sub EVENT_SAY { plugin::dock_translocator($client, $npc, $text); }
sub EVENT_ITEM { $npc->ReturnHandinItems($client); }
1;
