# Generated from tools/gilded_court.py. Display and directions only.
sub EVENT_SAY {
    if ($text =~ /\bhail\b/i) {
        my $guide = quest::saylink("court", 1, "Gilded Court");
        $client->Message(15, "Orik Brightmail says, 'I keep the inventory of the great expeditions. For now, the Keeper who enrolled you still holds your spoils. Ask about the $guide.'");
    } elsif ($text =~ /^court$/i) {
        $client->Message(15, "Hail Tessa Farcoin for treasure maps. Hand over no payment or deposits. She stands on the left as you enter. Click the emerald chest by the entrance to return to the East Commonlands tunnel.");
    }
}

sub EVENT_ITEM {
    $npc->ReturnHandinItems($client);
}

1;
