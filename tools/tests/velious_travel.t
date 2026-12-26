use strict;
use warnings;
use Test::More;
use DBI;
use FindBin;

# Use the real credential queries, all four travel services and both numeric
# translocator adapters. Never insert anything in the game database.
our $root = "$FindBin::Bin/../../server-mods";
our $db = DBI->connect('dbi:SQLite:dbname=:memory:', '', '',
    {RaiseError=>1, PrintError=>0, sqlite_see_if_its_a_number=>1});
our (@links, @moves, @speech, @returns, $exp, $ding);
{
    package Database;
    sub new { bless {}, shift }
    sub prepare { bless {sth=>$main::db->prepare($_[1])}, 'Statement' }
    package Statement;
    sub execute { my $self=shift; $self->{sth}->execute(@_) }
    sub fetch_hashref { $_[0]->{sth}->fetchrow_hashref }

    package quest;
    our $era = 2;
    sub get_rule { die unless $_[0] eq 'Expansion:CurrentExpansion'; $era }
    sub get_data { 1 }
    sub say { push @main::speech, $_[0] }
    sub saylink { push @main::links, $_[0]; return $_[2] // $_[0] }
    sub exp { $main::exp += $_[0] }
    sub ding { ++$main::ding }

    package Actor;
    sub CharacterID { $_[0]->{id} }
    sub GetNPCTypeID { $_[0]->{npc} }
    sub GetZoneID { $_[0]->{zone} }
    sub GetInstanceID { $_[0]->{private} // 0 }
    sub GetLevel { 60 }
    sub GetX { $_[0]->{x} // 0 } sub GetY { 0 } sub GetZ { 0 }
    sub GetHP { 100 } sub GetAggroCount { $_[0]->{aggro} // 0 }
    sub IsCasting { 0 } sub IsStunned { 0 } sub IsMezzed { 0 } sub IsFeared { 0 }
    sub GetEntityVariable { $_[0]->{$_[1]} }
    sub SetEntityVariable { $_[0]->{$_[1]} = $_[2] }
    sub MovePC { push @main::moves, [@_[1..$#_]] }

    package plugin;
    for my $file (qw(personal_era tunnel_travel_data tunnel_travel tunnel_resident_data
                     tunnel_residents tunnel_spire_data tunnel_spires dock_translocators)) {
        do "$main::root/plugins/$file.pl" or die $@ || $!;
    }
    sub check_handin {
        my ($items,$item,$count) = @_;
        return 0 unless $item == 60333 && $count == 1 && $items->{$item};
        delete $items->{$item};
        return 1;
    }
    sub return_items { push @main::returns, {%{$_[0]}} }

    package Ionie;
    our ($client,$npc,$text);
    do "$main::root/quests/nro/34066.pl" or die $@ || $!;
    package Kurione;
    our ($client,$npc,$text,%itemcount);
    do "$main::root/quests/iceclad/110073.pl" or die $@ || $!;
}

$db->do('CREATE TABLE completed_tasks (charid,taskid,activityid)');
$db->do('INSERT INTO completed_tasks VALUES (1,9840,-1),(1,9841,4),(2,9840,-1),(2,9841,-1),(3,9841,-1)');
my %routes = (
    999525 => [22, \&plugin::tunnel_resident_hail, {
        'ring iceclad'    => [110,4925,-630,113,0],
        'ring greatdivide'=> [118,3651,-3766,-237,0],
        'ring wakening'   => [119,-3032,-3040,28,0],
        'ring cobaltscar' => [117,-1634,-1065,299,0],
        'ring stonebrunt' => [100,673,-4531,-10,0],
        'ring qrg'        => [3,-391,-209,5,0],
    }],
    999527 => [22, \&plugin::tunnel_spire_hail, {
        'spire iceclad'    => [110,4925,-630,113,425],
        'spire greatdivide'=> [118,3651,-3766,-237,255],
        'spire wakening'   => [119,-3032,-3040,28,85],
        'spire cobaltscar' => [117,-1634,-1065,299,116],
        'spire stonebrunt' => [100,673,-4531,-10,47],
    }],
    999810 => [22, \&plugin::tunnel_travel_hail, {
        'travel greatdivide' => [118,-1813.22,0,393.44,0],
    }],
    34066 => [34, sub {
        local ($Ionie::client,$Ionie::npc,$Ionie::text) = @_;
        Ionie::EVENT_SAY();
    }, {'travel to Iceclad Ocean' => [110,385,5321,-17,90]}],
    110073 => [110, sub {
        local ($Kurione::client,$Kurione::npc,$Kurione::text) = @_;
        Kurione::EVENT_SAY();
    }, {'travel to North Ro' => [34,-844,787,1,384],
        'teleport you near there' => [110,-20266.8,3985.5,0,0]}],
);

for my $id (sort keys %routes) {
    my ($zone,$say,$destinations) = @{$routes{$id}};
    my $npc = bless {npc=>$id},'Actor';
    for my $case ([2,1,0],[2,2,1],[2,3,0],[2,4,0],[1,2,0],[0,2,0],[3,2,1],["2\n",2,0]) {
        my ($era,$who,$allowed) = @$case;
        local $quest::era = $era;
        my $client = bless {zone=>$zone,id=>$who},'Actor';
        @links=(); @moves=();
        $say->($client,$npc,'Hail');
        is(scalar @moves,0,"$id hail never moves the player");
        ok(!(grep { /nexus|twilight|dawnshroud|grimling/ } @links),'no later expansion ports');
        for my $cmd (sort keys %$destinations) {
            my $ok = $cmd eq 'travel to North Ro' || $allowed;
            is(scalar(grep { $_ eq $cmd } @links),$ok?1:0,"$cmd shown for character $who, release $era");
            @moves=();
            my $actor = bless {zone=>$zone,id=>$who},'Actor';
            $say->($actor,$npc,$cmd);
            $say->($actor,$npc,$cmd);
            is_deeply(\@moves,$ok?[$destinations->{$cmd}]:[],"$cmd rechecked, limited to one move");
        }
    }
    for my $state ({private=>1},{aggro=>1},{x=>101},{zone=>202}) {
        my $actor = bless {zone=>$zone,id=>2,%$state},'Actor';
        @moves=();
        $say->($actor,$npc,$_) for keys %$destinations;
        is(scalar @moves,0,"$id blocks private, combat, distant or wrong-zone requests");
    }
}
@moves=();
for my $cmd ('travel to Iceclad','travel to Iceclad now','travel to North Ro','teleport you near there') {
    $routes{34066}[1]->(bless({zone=>34,id=>2},'Actor'),bless({npc=>34066},'Actor'),$cmd);
}
is_deeply(\@moves,[[110,385,5321,-17,90]],'original Iceclad phrase works and forged requests fail');
%Kurione::itemcount = (60333=>1, 1234=>1);
Kurione::EVENT_ITEM();
%Kurione::itemcount = (1234=>1);
Kurione::EVENT_ITEM();
is_deeply([$exp,$ding,@returns],[1,1,{1234=>1},{1234=>1}],'Kurione keeps Joshel hand-in and returns unrelated items');
done_testing();
