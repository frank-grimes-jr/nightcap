# The trial still costs 1000 platinum. Viewing the medal never transfers it.
sub EVENT_SAY {
    return unless $text =~ /hail/i && $ulevel >= 46 && $client->CanEarnEpic(16);
    quest::say("Show me your Medal of Mastery first. Once I return it, keep it in your pack and give me exactly 1000 platinum alone for the trial.");
}

sub EVENT_ITEM {
    my $key = "medal-$charid";
    if ($ulevel < 46 || !$client->CanEarnEpic(16) || $qglobals{raving}
        || $entity_list->GetNPCByNPCTypeID(79127) || $entity_list->GetNPCByNPCTypeID(79126)) {
        $npc->ReturnHandinItems($client);
        return;
    }
    if ($itemcount{60210}) {
        $npc->SetEntityVariable($key, "shown");
        $npc->ReturnHandinItems($client);
        quest::say("Keep the medal. Hand me exactly 1000 platinum alone to begin.");
        return;
    }
    unless (($npc->GetEntityVariable($key) || "") eq "shown" && plugin::check_hasitem($client,60210)
        && !$item1 && !$item2 && !$item3 && !$item4 && $platinum == 1000 && !$gold && !$silver && !$copper) {
        $npc->ReturnHandinItems($client);
        return;
    }
    $npc->SetEntityVariable($key, "");
    my $spawned = quest::spawn2(79127,0,0,395.2,888.8,-212,370);
    unless ($spawned) {
        $npc->ReturnHandinItems($client);
        return;
    }
    quest::say("Good timing. Me can hear him giggling. Go down to da stream's end where it opens into a big river between da cliffs. Crazy goblin is usually in dat area stirring up troubles. Go tell him dat you are a berserker and be ready. He go nuts. Good lucks. Me go find help.");
    quest::setglobal("raving",1,0,"M59");
    quest::depop_withtimer();
}
1;
