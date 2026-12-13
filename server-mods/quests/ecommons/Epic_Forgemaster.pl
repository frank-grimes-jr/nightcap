# No trade window exchange. The server pins a single pack instance before changing its ID.
my %epics = (
    'jagged blade' => [1, 10908],
    'water sprinkler' => [2, 5532],
    'fiery defender' => [3, 10099],
    'swiftwind' => [4, 20487],
    'earthcaller' => [4, 20488],
    'innoruuks curse' => [5, 14383],
    'nature walkers scimitar' => [6, 20490],
    'celestial fists' => [7, 10652],
    'singing short sword' => [8, 20542],
    'ragebringer' => [9, 11057],
    'spear of fate' => [10, 10651],
    'scythe of the shadowed soul' => [11, 20544],
    'staff of the four' => [12, 14341],
    'orb of mastery' => [13, 28034],
    'staff of the serpent' => [14, 10650],
    'primary claw' => [15, 8495],
    'secondary claw' => [15, 8496],
    'kerasian axe' => [16, 68299],
);

sub EVENT_SAY {
    if ($text =~ /^hail\b/i) {
        quest::say("The Paladin epic quest now awards Ascended Fiery Defender directly. Bring no payment. Place one original epic in a top-level pack slot.");
        my %seen;
        for my $name (sort keys %epics) {
            my ($class_id, $item) = @{$epics{$name}};
            next unless $client->CanEarnEpic($class_id);
            if (!$seen{$class_id}++) {
                quest::say("Say [track $name] to record new quest rewards in your quest window.");
            }
            if ($class_id == 13) {
                quest::say("The Master of Elements grants the Ascended Orb for the four elements. Summoned orbs cannot be exchanged.");
            } else {
                quest::say("For a free exchange, say [ascend $name].");
            }
        }
        return;
    }
    if ($text =~ /^track (.+)$/i) {
        my $entry = $epics{lc $1} or return;
        my $class_id = $entry->[0];
        return unless $client->CanEarnEpic($class_id);
        my $task = 9850 + $class_id;
        return if $client->IsTaskActive($task) || $client->IsTaskCompleted($task);
        $client->AssignTask($task, $npc->GetNPCTypeID(), 1);
        return;
    }
    return unless $text =~ /^ascend (.+)$/i;
    my $entry = $epics{lc $1} or return;
    my ($class_id, $item) = @$entry;
    return if $class_id == 13 || !$client->CanEarnEpic($class_id);
    if ($class_id == 3) { $client->AscendPaladinEpic(); }
    else { $client->AscendLegacyEpic($item); }
}

sub EVENT_ITEM {
    $npc->ReturnHandinItems($client);
    quest::say("Keep your items and coins. Hail me to see your exchanges.");
}
1;
