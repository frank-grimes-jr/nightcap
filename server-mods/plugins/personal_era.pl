# Presentation only. Native task/death checks own progress and persisted credentials.
use strict;
use warnings;

sub personal_era_completed {
    return _personal_credential($_[0], 9840);
}

sub personal_velious_completed {
    return _personal_credential($_[0], 9841);
}

sub personal_era_effective {
    my ($character_id) = @_;
    my $release = quest::get_rule('Expansion:CurrentExpansion');
    return undef unless defined($release) && $release =~ /\A\d+\z/ && $release <= 30;
    return 0 unless $release;
    my $kunark = personal_era_completed($character_id);
    return undef unless defined $kunark;
    return 0 unless $kunark;
    return 1 if $release == 1;
    my $velious = personal_velious_completed($character_id);
    return undef unless defined $velious;
    return $velious ? 2 : 1;
}

sub _personal_credential {
    my ($character_id, $task) = @_;
    return undef unless defined($character_id) && $character_id =~ /\A\d+\z/ && $character_id > 0;
    return undef unless $task == 9840 || $task == 9841;
    my $result;
    my $ok = eval {
        my $db = Database->new();
        my $statement = $db->prepare(
            "SELECT COUNT(*) AS earned FROM completed_tasks WHERE charid=? AND taskid=$task AND activityid=-1"
        ) or die 'prepare failed';
        $statement->execute($character_id); # Native execute returns void.
        my $row = $statement->fetch_hashref() or die 'missing result';
        die 'invalid result' unless defined($row->{earned}) && $row->{earned} =~ /^\d+$/;
        $result = $row->{earned} > 0 ? 1 : 0;
        1;
    };
    if (!$ok) {
        warn '[PersonalEra] Completion lookup failed; offer refused.';
        return undef;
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
    if ($earned && $client->GetLevel() < 60) {
        $client->Message(15, 'The Road to Kunark is complete. Return at level 60 for The Road to Velious. Access follows the server release schedule.');
        return;
    }
    if ($earned) {
        my $era = personal_era_effective($client->CharacterID());
        my $velious = personal_velious_completed($client->CharacterID());
        if (!defined($era) || !defined($velious)) {
            $client->Message(13, 'Your record could not be checked. Please try again later.');
            return;
        }
        if ($velious) {
            $client->Message(15, 'The Road to Velious is complete. Access follows the server release schedule.');
            return;
        }
        if ($era < 1) {
            $client->Message(15, 'The Road to Kunark is complete. Return when the server opens Kunark.');
            return;
        }
    }
    my $task = $earned ? 9841 : 9840;
    my $title = $earned ? 'The Road to Velious' : 'The Road to Kunark';
    if ($client->IsTaskActive($task)) {
        my $finish = $earned
            ? "After the first four objectives, defeat Phara Dar in public Veeshan's Peak, then hail me."
            : 'Once the four objectives are complete, hail me to record your journey.';
        $client->Message(15, "Open your Quest window for $title. $finish If recording fails, keep the quest and hail me again.");
        return;
    }
    $client->AssignTask($task, $npc->GetID(), 1);
    if ($client->IsTaskActive($task)) {
        my $targets = $earned
            ? 'Venril Sathir, Trakanon, Drusella Sathir, and either Gorenaire or Talendor'
            : 'Nagafen, Vox, Master Yael, and either Innoruuk or Cazic-Thule';
        if ($earned) {
            $client->Message(15, "$title is in your Quest window. Defeat $targets in any order. The first three count in public or as personal Raid objectives. The outdoor dragons are public only.");
            $client->Message(15, "Once all four are complete, defeat Phara Dar in public Veeshan's Peak, then hail me. The inner seal opens when all five guardians are down. No Raid is required. Grind kills do not count.");
        } else {
            $client->Message(15, "$title is in your Quest window. Defeat $targets after accepting this quest, then hail me. Eligible public encounters and personal Raid objectives count. Master Yael is public only.");
        }
    } else {
        $client->Message(13, 'The quest could not be added. Check your available Quest slots and try again.');
    }
}

1;
