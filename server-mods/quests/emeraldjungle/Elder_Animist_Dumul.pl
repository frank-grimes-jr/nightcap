# Temporary field camp. Only placed in Kunark and Velious. Use stock components
# and recipes so an unfinished chest still works when Shar Vahl opens.
sub EVENT_SAY {
    return unless $client->CanEarnEpic(15);
    if ($text =~ /^hail/i) {
        quest::say("King Tranix carries a Copper Medal of War. Bring it to me for a chest and a scout seal. If you have [lost the seal], ask me for another.");
        quest::say("Visit the scouts in Feerrott, Lesser Faydark, Permafrost, Emerald Jungle and Swamp of No Hope. Show me your seal for the sixth spirit. Return with six wrapped totems combined in the chest.");
    } elsif ($text =~ /^lost the seal$/i && $qglobals{bstepic} && !plugin::check_hasitem($client, 9031)) {
        quest::summonitem(9031);
    }
}

sub EVENT_ITEM {
    unless ($client->CanEarnEpic(15)) {
        $npc->ReturnHandinItems($client);
        return;
    }
    if (plugin::check_handin(\%itemcount, 4393 => 1)) {
        quest::setglobal("bstepic", 1, 5, "F");
        quest::summonitem(17361);
        quest::summonitem(9031);
        quest::say("Keep the chest. Each scout needs to see your seal. Return the spirit's totem to its scout before packing it.");
    } elsif (!$entity_list->GetNPCByNPCTypeID(100220) && plugin::check_handin(\%itemcount, 9031 => 1)) {
        quest::say("The Spirit of Torment stirs to the north. Bring its Watcher totem to me.");
        quest::summonitem(9031) unless quest::unique_spawn(100220, 0, 0, 4162, 1443, -45);
    } elsif (plugin::check_handin(\%itemcount, 9040 => 1)) {
        quest::summonitem(9031);
        quest::summonitem(9041);
    } elsif (plugin::check_handin(\%itemcount, 9044 => 1)) {
        quest::summonitem(9045);
        quest::say("Take my seal to Scout Sihmoj in Timorous Deep. Return with the sack of broken glass.");
    } elsif (plugin::check_handin(\%itemcount, 9048 => 1)) {
        quest::summonitem(9049);
        quest::say("I carry Qua's records. Return the note to me to inspect the design.");
    } elsif (plugin::check_handin(\%itemcount, 9049 => 1)) {
        quest::summonitem(9050);
        quest::say("Here is Qua's receipt. Give it back when you are ready to collect materials.");
    } elsif (plugin::check_handin(\%itemcount, 9050 => 1)) {
        quest::summonitem(17363);
        quest::say("Combine Perfect Acrylia Ore from a City of Mist black reaver, two Gems of the Void from Drolvarg warlords in Karnor's Castle and dense fungal padding from the froglok king of Lower Guk.");
    } elsif (plugin::check_handin(\%itemcount, 9051 => 1)) {
        quest::summonitem(9055);
        quest::summonitem(9056);
        quest::say("Show me both claws together to prepare for the hunt.");
    } elsif (plugin::check_handin(\%itemcount, 9055 => 1, 9056 => 1)) {
        quest::summonitem(9055);
        quest::summonitem(9056);
        quest::summonitem(9057);
        quest::summonitem(17362);
        quest::say("Hand me the seal of war to challenge Draz Nurakk. Seal both claws, his head and the returned seal in the gilded box.");
    } elsif (!$entity_list->GetNPCByNPCTypeID(157116) && plugin::check_handin(\%itemcount, 9057 => 1)) {
        if (quest::unique_spawn(157116, 0, 0, 4162, 1443, -45)) {
            quest::summonitem(9062);
            quest::say("Draz Nurakk awaits you north of the camp.");
        } else {
            quest::summonitem(9057);
        }
    } elsif ($client->CanReceiveEpic(8495) && $client->CanReceiveEpic(8496)
             && plugin::check_handin(\%itemcount, 9060 => 1)) {
        $client->GrantEpic(8495);
        $client->GrantEpic(8496);
    }
    plugin::return_items(\%itemcount);
}
1;
