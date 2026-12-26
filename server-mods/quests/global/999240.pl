# =============================================================================
# Nightcap waypoint marker — NPC 999240 'a waypoint' (#32)
#
# Discovery lives HERE, on the marker NPC, not in global_player.pl. The server
# loads global_player.LUA (Lua is first in _load_precedence, main.cpp), so the
# Perl global_player.pl — where waypoint discovery used to live — never loads and
# never ran. This "global by NPC ID" script (quests/global/999240.pl) loads for
# the marker in every catalog zone regardless of the global_player language.
#
# On spawn the NPC arms a proximity box around itself; when a client enters it,
# we record discovery for the current zone. The Waypoint Master in East Commonlands reads
# nightcap_character_waypoints to offer recall; each era has its own exploration title.
# =============================================================================

sub EVENT_SPAWN {
    waypoint_visual();
    my $x = $npc->GetX();
    my $y = $npc->GetY();
    my $z = $npc->GetZ();
    # 25u horizontal, 30u vertical — matches the old global_player proximity check.
    quest::set_proximity($x - 25, $x + 25, $y - 25, $y + 25, $z - 30, $z + 30);
}

sub waypoint_visual {
    # Requires the paired client: the complete import lists load crs.eqg in both
    # model modes. The mesh is intended to remain recognizable with particles off;
    # verify the native material, scale and nameplate in the release QA matrix.
    # Keep the nameplate and discovery on this same entity, at its existing pose.
    if ($npc->GetRace() != 425 || $npc->GetGender() != 2) {
        $npc->SendIllusionPacket({ race => 425, gender => 2, texture => 0,
            helmtexture => 0, size => 6 });
    }
    # RoF2 spellsnew.eff 178 = WizardPortal. Nimbus state is sent to late joiners
    # by EntityList::SendNimbusEffects; avoid stacking it on live refreshes.
    unless (grep { $_ == 178 } ($npc->GetNimbusEffect1(),
            $npc->GetNimbusEffect2(), $npc->GetNimbusEffect3())) {
        $npc->AddNimbusEffect(178);
    }
}

sub EVENT_SIGNAL {
    return unless $signal == 20261011 || $signal == 20261022;
    waypoint_visual();
}

sub EVENT_ENTER {
    my $char_id = $client->CharacterID();
    my $db = Database->new();
    my $kunark = grep { $_ eq $zonesn } qw(fieldofbone warslikswood droga cabwest swampofnohope firiona lakeofillomen dreadlands burningwood kaesora sebilis citymist skyfire frontiermtns overthere emeraldjungle trakanon timorous kurn karnor chardok dalnir charasis cabeast nurga veeshan);
    # Kael is already an original waypoint. Never add a recall past the Sleeper's Key.
    return if $zonesn eq 'sleeper';
    my $velious = grep { $_ eq $zonesn } qw(stonebrunt warrens iceclad frozenshadow velketor skyshrine thurgadina eastwastes cobaltscar greatdivide wakening westwastes crystal necropolis templeveeshan sirens mischiefplane growthplane thurgadinb);
    my $set = $velious ? 2 : $kunark ? 1 : 0;
    if ($set) {
        return if $instanceid || (plugin::tunnel_travel_era($client) // 0) < $set;
        return if $zonesn eq "veeshan" && $client->GetLevel() < 55;
        return if $zonesn =~ /\A(?:templeveeshan|growthplane|mischiefplane)\z/ && $client->GetLevel() < 46;
    }
    my $ins = $db->prepare(
        "INSERT IGNORE INTO nightcap_character_waypoints (character_id, zone) VALUES (?, ?)"
    );
    return unless $ins;
    $ins->execute($char_id, $zonesn);
    return unless $ins->rows_affected();

    $client->Message(15, "Waypoint attuned. Visit the Waypoint Master in the East Commonlands tunnel to return to this zone.");
    my $cnt = $db->prepare(
        "SELECT COUNT(c.character_id) AS found, COUNT(*) AS total
         FROM nightcap_waypoints w JOIN zone z ON z.zoneidnumber=w.zone_id AND z.version=0
         LEFT JOIN nightcap_character_waypoints c ON c.zone=w.zone AND c.character_id=?
         WHERE CASE WHEN z.zoneidnumber IN (113,760) THEN 0 ELSE z.expansion END=?
         AND z.zoneidnumber<>128"
    );
    return unless $cnt;
    $cnt->execute($char_id, $set);
    my $row = $cnt->fetch_hashref();
    return unless $row && $row->{total};
    my $label = (qw(Original Kunark Velious))[$set];
    $client->Message(15, "$label waypoints discovered: $row->{found} of $row->{total}.");
    if ($row->{found} == $row->{total}) {
        # Sets 102 through 109 already belong to the Reliquary.
        my @title_sets = (100, 101, 113);
        quest::enabletitle($title_sets[$set]);
        my $title = $set ? "the $label Pathfinder" : "the Explorer";
        $client->Message(15, "You have earned the title '$title'.");
    }
}

1;
