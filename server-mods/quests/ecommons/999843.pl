# Generated from tools/gilded_court.py. Display and directions only.
sub EVENT_SAY {
    if ($text =~ /\bhail\b/i) {
        my $guide = quest::saylink("court", 1, "Gilded Court");
        $client->Message(15, "Vael Orris says, 'Steel remembers every blow. Place a piece in your Power Source slot and use #itemxp to see how much it has learned. Ask about the $guide.'");
    } elsif ($text =~ /^court$/i) {
        $client->Message(15, "Hail Tessa Farcoin for treasure maps. Hand over no payment or deposits. She stands with the Quartermaster and Jeweler, across from the Provisioner, Stablemaster and Guildmaster. The Artificer, Collector, Court Chronicler and Archivist gather by the seal.");
    }
}

sub EVENT_ITEM {
    $npc->ReturnHandinItems($client);
}

1;
