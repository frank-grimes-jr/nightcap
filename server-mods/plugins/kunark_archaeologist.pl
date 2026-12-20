# One exact native hand-in per exchange. The staged catalogue is generated from
# config/kunark-archaeologist by tools/kunark_archaeologist.py.
use strict;
use warnings;

sub archaeologist_statement {
    my ($sql, @args) = @_;
    my $db = Database->new();
    my $s = $db->prepare($sql) or die "archaeology prepare failed\n";
    $s->execute(@args); # Native execute has no return value.
    if ($sql =~ /^SELECT/) {
        my $row = $s->fetch_hashref() or die "archaeology read failed\n";
        return {%$row};
    }
    my $rows = $s->rows_affected();
    die "archaeology write failed\n" unless defined($rows) && $rows =~ /^[01]$/;
    return $rows;
}

sub archaeologist_access {
    my ($client, $npc, $zone, $instance) = @_;
    my $site = archaeologist_catalog()->{$npc->GetNPCTypeID()};
    return unless $site && $site->{zone} eq $zone && !$instance;
    return unless quest::get_rule("Expansion:CurrentExpansion") >= 1;
    return unless plugin::personal_era_completed($client->CharacterID());
    return $site;
}

sub archaeologist_title {
    my ($client) = @_;
    return if quest::checktitle(112);
    quest::enabletitle(112);
    if (quest::checktitle(112)) {
        $client->Message(15, 'You have earned the Kunark Archaeologist suffix. Open the title window to wear it.');
    } else {
        $client->Message(13, 'Your discovery is recorded. Hail a researcher again to recover your title.');
    }
}

sub archaeologist_ready {
    my ($client, $item) = @_;
    my $cursor = $client->GetItemIDAt(33); # RoF2 slotCursor
    if ($cursor > 0 && $cursor != 4294967295) {
        $client->Message(13, 'Clear your cursor first.');
        return 0;
    }
    if (quest::get_rule("Items:DisableLore") !~ /^(?:true|1)$/i
        && $client->GetInventory()->HasItem($item->{id}) != -1) {
        $client->Message(13, 'You already carry this item. Keep your materials.');
        return 0;
    }
    if ((quest::getitemname($item->{id}) // '') ne $item->{name}) {
        $client->Message(13, 'My supplies have not arrived. Please contact a GM.');
        return 0;
    }
    return 1;
}

sub archaeologist_say {
    my ($client, $npc, $zone, $instance, $text) = @_;
    return unless $text =~ /^(?:hail\b|journal\b|assistan(?:ce|t)\b|progress\b)/i;
    my $site = archaeologist_access($client, $npc, $zone, $instance);
    unless ($site) {
        $client->Message(15, 'Complete The Road to Kunark and meet me in the open world.');
        return;
    }
    my $cid = $client->CharacterID();
    my $record = archaeologist_statement(
        'SELECT COUNT(*) AS total FROM nightcap_archaeology WHERE character_id=? AND granted_at IS NOT NULL', $cid);
    archaeologist_title($client) if $record->{total};
    $client->Message(15, "Kunark Archaeologist progress - $record->{total}/10. Finish any one quest to earn the suffix.");
    if ($site->{offer} && $text =~ /^assistan/i) {
        my $own = archaeologist_statement(
            'SELECT COUNT(*) AS claimed FROM nightcap_archaeology WHERE character_id=? AND quest_id=?',
            $cid, $site->{offer}{quest_id});
        if ($own->{claimed}) {
            $client->Message(15, 'Kuughrak has already recorded your work.');
            return;
        }
        my $item = $site->{offer};
        return unless archaeologist_ready($client, $item);
        if ($client->GetInventory()->HasItem($item->{id}) != -1) {
            $client->Message(15, 'You already have my note. Take it to Dajrool in Firiona Vie.');
            return;
        }
        $client->SummonItem($item->{id}, -1);
    }
    for my $route (@{$site->{routes}}) {
        my $row = archaeologist_statement(
            'SELECT COUNT(*) AS reserved, COUNT(granted_at) AS done FROM nightcap_archaeology WHERE character_id=? AND quest_id=?',
            $cid, $route->{id});
        if ($row->{reserved}) {
            $client->Message(15, $route->{name}.($row->{done} ? ' is complete.' : ' is awaiting review. Contact a GM.'));
            next;
        }
        $client->Message(15, "$route->{name} - $route->{intro}");
        $client->Message(15, $_) for @{$route->{directions}};
    }
}

sub archaeologist_matches {
    my ($step, $items) = @_;
    return 0 unless @$items == @{$step->{take}};
    my %need;
    $need{$_}++ for @{$step->{take}};
    for my $inst (@$items) {
        return 0 if $inst->IsAugmented();
        my $id = $inst->GetID();
        # The three quality offsets require an exact name as in NightcapQuestItems::Matches.
        unless ($need{$id}) {
            my $base = $id % 200000;
            my $tier = int($id / 200000);
            return 0 unless $tier >= 1 && $tier <= 3 && $need{$base};
            my $quality = (qw(Normal Polished Exalted Ascended))[$tier];
            return 0 unless quest::getitemname($id) eq quest::getitemname($base)." ($quality)";
            $id = $base;
        }
        $need{$id}--;
    }
    return 1;
}

sub archaeologist_exchange {
    my ($client, $npc, $zone, $instance, $coin, $slots) = @_;
    my $site = archaeologist_access($client, $npc, $zone, $instance);
    my @items = grep { defined($_) && $_ } @$slots;
    my ($step) = $site && !$coin ? grep { archaeologist_matches($_, \@items) } @{$site->{steps}} : ();
    unless ($step) {
        $client->Message(13, 'Hail me for the exact items. Remove augments and offer no coin.');
        return;
    }
    my ($give, $qid, $cid) = ($step->{give}, $step->{final}, $client->CharacterID());
    return unless archaeologist_ready($client, $give);
    my %have;
    my %need;
    $have{$_->GetID()}++ for @items;
    $need{$_}++ for @{$step->{take}};
    # Reserve before consuming anything. An uncertain commit must never cause
    # another item grant. Only a confirmed, rejected trade cancels a reservation.
    if ($qid && !archaeologist_statement(
        'INSERT IGNORE INTO nightcap_archaeology (character_id,quest_id,reward_id) VALUES (?,?,?)',
        $cid, $qid, $give->{id})) {
        $client->Message(13, 'This reward has already been claimed or is awaiting review. Hail me to check.');
        return;
    }
    unless ($npc->CheckHandin($client, \%have, \%need, @$slots)) {
        archaeologist_statement(
            'DELETE FROM nightcap_archaeology WHERE character_id=? AND quest_id=? AND granted_at IS NULL',
            $cid, $qid) if $qid;
        return;
    }
    $client->SummonItem($give->{id}, -1);
    die "reward missing from cursor\n" unless $client->GetItemIDAt(33) == $give->{id};
    if ($qid) {
        die "reward receipt pending\n" unless archaeologist_statement(
            'UPDATE nightcap_archaeology SET granted_at=CURRENT_TIMESTAMP WHERE character_id=? AND quest_id=? AND granted_at IS NULL',
            $cid, $qid);
        my $first = archaeologist_statement(
            'INSERT IGNORE INTO nightcap_archaeology_firsts (quest_id,character_id) VALUES (?,?)', $qid, $cid);
        if ($first) {
            quest::we(15, $client->GetCleanName()." is the first to finish $step->{name} and uncover its lost history in Kunark!");
        }
        archaeologist_title($client);
        quest::exp(10000); # Once per route. No XP on repeatable intermediary steps.
    }
    for my $f (@{$step->{faction}}) {
        quest::faction(@$f);
    }
    $client->Message(15, $_) for @{$step->{next}};
}

sub archaeologist_handin {
    my ($client, $npc) = @_;
    my $ok = eval { archaeologist_exchange(@_); 1 };
    my $error = $@;
    # Native bucket contains only unconsumed instances, including returned coin.
    $npc->ReturnHandinItems($client);
    unless ($ok) {
        warn "[Archaeology] ".$client->CharacterID()." at ".$npc->GetNPCTypeID().": $error";
        $client->Message(13, 'Your exchange needs review. Please contact a GM before trying again.');
    }
}
1;
