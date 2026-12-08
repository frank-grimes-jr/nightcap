# Presentation only. Native task/death checks own progress and persisted credentials.
use strict;
use warnings;

sub personal_era_completed {
    my ($character_id) = @_;
    return unless defined($character_id) && $character_id =~ /^\d+$/ && $character_id > 0;
    my $result;
    my $ok = eval {
        my $db = Database->new();
        my $statement = $db->prepare(
            'SELECT COUNT(*) AS earned FROM completed_tasks WHERE charid=? AND taskid=9840 AND activityid=-1'
        ) or die 'prepare failed';
        $statement->execute($character_id); # Native execute returns void.
        my $row = $statement->fetch_hashref() or die 'missing result';
        die 'invalid result' unless defined($row->{earned}) && $row->{earned} =~ /^\d+$/;
        $result = $row->{earned} > 0 ? 1 : 0;
        1;
    };
    if (!$ok) {
        warn '[PersonalEra] Completion lookup failed; offer refused.';
        return;
    }
    return $result;
}

sub personal_era_dialogue {
    my ($client, $npc) = @_;
    return unless $client && $npc && $npc->GetNPCTypeID() == 999220;
    if ($client->GetLevel() < 50) {
        $client->Message(15, 'Return at level 50 to begin The Road to Kunark.');
        return;
    }
    my $earned = personal_era_completed($client->CharacterID());
    if (!defined($earned)) {
        $client->Message(13, 'Your record could not be checked. Please try again later.');
        return;
    }
    if ($earned) {
        $client->Message(15, 'The Road to Kunark is recorded as complete. Your access still follows the server release schedule.');
        return;
    }
    if ($client->IsTaskActive(9840)) {
        $client->Message(15, 'Open your Quest window for The Road to Kunark. Once the four objectives are complete, hail me to record your journey. If recording fails, keep the quest and hail me again.');
        return;
    }
    $client->AssignTask(9840, $npc->GetID(), 1);
    if ($client->IsTaskActive(9840)) {
        $client->Message(15, 'The Road to Kunark is in your Quest window. Defeat Nagafen, Vox, Master Yael, and either Innoruuk or Cazic-Thule after accepting this quest, then hail me. Eligible public encounters and personal Raid objectives count; Yael is public-only.');
    } else {
        $client->Message(13, 'The quest could not be added. Check your available Quest slots and try again.');
    }
}

1;
