# Generated from tools/gilded_court.py. Tessa's map ledger is server-owned.
sub EVENT_SAY {
    if ($text =~ /^(?:hail.*|weathered|gilded|royal|maps?|hint|claim|court)$/i) {
        $client->TreasureMap($npc->GetID(), lc($text) eq "court" ? "maps" : $text);
    }
}

sub EVENT_ITEM {
    $npc->ReturnHandinItems($client);
}

1;
