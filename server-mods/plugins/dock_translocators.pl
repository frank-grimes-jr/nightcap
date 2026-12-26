use strict;
use warnings;

# Each Timorous Deep landing has its own return routes. The northern
# crossing serves the original Oasis, never the revamped South Ro.
my %docks = (
    # NPC    zone, label, world X, Y, Z, heading, destination NPCs
    37066 => [37, 'Oasis of Marr',       -812,   884,    0.25, 384, [96070]],
    93157 => [93, 'The Overthere',       2732,  3437, -158,      0, [96070]],
    96070 => [96, 'Timorous Deep',       3408,  6050,    6.75, 128, [37066, 93157]],
    68134 => [68, 'Butcherblock',        3169,   852,   11.66, 128, [96071]],
    84208 => [84, 'Firiona Vie',         1401, -4395, -103,    384, [96071]],
    96071 => [96, 'Timorous Deep',      -3260, -4545,   19.5,   44, [68134, 84208]],
);

sub dock_translocator {
    my ($client, $npc, $text) = @_;
    return unless $client && $npc && defined $text;
    my $id = $npc->GetNPCTypeID();
    my $dock = $docks{$id} or return;
    return if $client->GetInstanceID() || $client->GetZoneID() != $dock->[0];
    return if ($client->GetX()-$npc->GetX())**2 + ($client->GetY()-$npc->GetY())**2
            + ($client->GetZ()-$npc->GetZ())**2 > 2500;

    my $hail = $text =~ /\Ahail\b/i;
    # Accept the stock links, including "travel to the Timorous Deep".
    my ($choice) = $text =~ /\Atravel to (?:the )?(.+?)\s*\z/i;
    return unless $hail || defined $choice;
    $choice = lc $choice unless $hail;

    # Check again on every click. A trip home to Classic stays available.
    my $kunark = (plugin::tunnel_travel_era($client) // 0) >= 1;
    my @links;
    for my $target (@{$dock->[6]}) {
        my ($zone, $label, @position) = @{$docks{$target}}[0..5];
        next if $zone != 37 && $zone != 68 && !$kunark;
        if ($hail) {
            push @links, quest::saylink("travel to $label", 1, $label);
            next;
        }
        my $full = lc $label;
        $full =~ s/^the //;
        my ($short) = split / /, $full;
        next unless $choice eq $full || $choice eq $short;
        if ($client->GetHP() <= 0 || $client->GetAggroCount() || $client->IsCasting()
            || $client->IsStunned() || $client->IsMezzed() || $client->IsFeared()) {
            quest::say('Finish your fight or spell and recover before we leave.');
            return;
        }
        my $last = $client->GetEntityVariable('nightcap_dock_departure') || 0;
        return if $last && time() - $last < 5;
        $client->SetEntityVariable('nightcap_dock_departure', time());
        $client->MovePC($zone, @position);
        return;
    }
    if (!$kunark && !@links) {
        quest::say('Travel to Kunark requires access through The Road to Kunark.');
    } elsif ($hail) {
        quest::say('Where would you like to go? ' . join(' or ', @links));
    } elsif ($id == 96071 && $choice =~ /\A(?:oasis|overthere)\z/) {
        quest::say('Ask Jorbin on the northern shore near the ogre camp for that crossing.');
    } else {
        quest::say('Hail me to see the crossings available here.');
    }
}

1;
