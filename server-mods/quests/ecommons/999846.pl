# Generated from tools/gilded_court.py. Display and directions only.
sub EVENT_SAY {
    if ($text =~ /\bhail\b/i) {
        my $guide = quest::saylink("court", 1, "Gilded Court");
        $client->Message(15, "Pim Fineprint says, 'I found three portraits of the same traveler under three names. All paid in full. That is all the proof I require. Ask about the $guide.'");
    } elsif ($text =~ /^court$/i) {
        $client->Message(15, "Hail Tessa Farcoin for treasure maps. Hand over no payment or deposits. She stands with the Quartermaster and Jeweler, across from the Provisioner, Stablemaster and Guildmaster. The Artificer, Collector, Court Chronicler and Archivist gather by the seal.");
    }
}

sub EVENT_ITEM {
    $npc->ReturnHandinItems($client);
}

1;
