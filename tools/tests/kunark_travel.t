# Exercise the live plugin entry points and SQL against an in-memory catalog.
use strict;
use warnings;
use Test::More;
use DBI;
use FindBin;
use JSON::PP;

our $root = "$FindBin::Bin/../..";
our $db = DBI->connect('dbi:SQLite:dbname=:memory:', '', '',
    {RaiseError=>1, PrintError=>0, sqlite_see_if_its_a_number=>1});
{
    package Database;
    sub new { bless {}, shift }
    sub prepare { bless {sth=>$main::db->prepare($_[1])}, 'Statement' }
    package Statement;
    sub execute { my $self=shift; $self->{sth}->execute(@_) }
    sub fetch_hashref { $_[0]->{sth}->fetchrow_hashref }

    package quest;
    our $era=1;
    our (@links,@lines);
    sub get_rule { $era }
    sub get_data { 1 }
    sub say { push @lines,$_[0] }
    sub saylink { push @links,$_[0]; return '['.($_[2] // $_[0]).']' }

    package Player;
    sub CharacterID { $_[0]->{id} }
    sub GetLevel { $_[0]->{level} }
    sub GetZoneID {22} sub GetInstanceID {0}
    sub GetX {0} sub GetY {0} sub GetZ {0}
    sub GetHP {100} sub GetAggroCount {0} sub IsCasting {0}
    sub IsStunned {0} sub IsMezzed {0} sub IsFeared {0}
    sub GetEntityVariable {0} sub SetEntityVariable {}
    sub MovePC { push @{$_[0]->{moves}},[@_[1..5]] }
    package NPC;
    sub GetNPCTypeID { $_[0]->{id} }
    sub GetX {0} sub GetY {0} sub GetZ {0}

    package plugin;
    for my $file (qw(personal_era tunnel_travel_data tunnel_travel tunnel_resident_data
                     tunnel_residents tunnel_spire_data tunnel_spires)) {
        do "$main::root/server-mods/plugins/$file.pl" or die $@||$!;
    }
    package Master;
    our ($client,$name,$text);
    do "$main::root/server-mods/quests/ecommons/Waypoint_Master.pl" or die $@||$!;
}
$db->do('CREATE TABLE completed_tasks (charid,taskid,activityid)');
$db->do('INSERT INTO completed_tasks VALUES (42,9840,-1),(43,9840,0),(43,9841,-1)');
my $player=bless {id=>42,level=>55,moves=>[]},'Player';
my @services=(
    [999525, \&plugin::tunnel_resident_hail, 'ring', [
        ['dreadlands',86,7717,2484,1051,0], ['skyfire',91,2732,-3186,-167,0],
        ['emeraldjungle',94,3500,-3100,-340,0]]],
    [999527, \&plugin::tunnel_spire_hail, 'spire', [
        ['dreadlands',86,9658,3047,1052,249], ['skyfire',91,787,-3097,-158,372],
        ['emeraldjungle',94,3504,-1259,-341,431]]],
    [999810, \&plugin::tunnel_travel_hail, 'travel', [['fieldofbone',78,1845,-2980,11,259]]],
);
for my $service (@services) {
    my ($id,$say,$verb,$routes)=@$service;
    my $npc=bless {id=>$id},'NPC';
    for my $case ([1,42,1],[1,43,0],[0,42,0],["1\n",42,0]) {
        my ($era,$who,$allowed)=@$case;
        local $quest::era=$era;
        $player->{id}=$who;
        @quest::links=();
        $say->($player,$npc,'Hail');
        my @menu=@quest::links;
        for my $route (@$routes) {
            my ($zone,@arrival)=@$route;
            my $cmd="$verb $zone";
            is(scalar(grep { $_ eq $cmd } @menu),$allowed,"$cmd menu for $who, era $era");
            $player->{moves}=[];
            $say->($player,$npc,$cmd);
            is_deeply($player->{moves},$allowed ? [\@arrival] : [],"$cmd dispatch for $who, era $era");
        }
        unlike(join(' ',@menu),qr/iceclad|nexus|qrg/,'no later ports');
    }
}

$db->do('CREATE TABLE zone (zoneidnumber,short_name,long_name,expansion,version)');
$db->do('CREATE TABLE nightcap_waypoints (zone_id,zone,x,y,z,heading)');
$db->do('CREATE TABLE nightcap_character_waypoints (character_id,zone)');
my @classic=(
    [22,'ecommons','East Commonlands'],[113,'kael','Kael Drakkel',2],
    [760,'chapterhouse','Chapterhouse of the Fallen',19],[39,'hole','The Hole'],
    [98,'erudsxing',"Erud's Crossing"],[54,'gfaydark','Greater Faydark'],
    [69,'oot','Ocean of Tears'],[72,'fearplane','Plane of Fear'],[71,'airplane','Plane of Sky'],
    [76,'hateplane','Plane of Hate'],[75,'paineel','Paineel'],
);
open my $fh,'<',"$root/config/kunark-waypoints.json" or die $!;
my $kunark=decode_json(do { local $/; <$fh> });
for my $row (@classic, map { [$_->{id},$_->{zone},$_->{zone},1] } @$kunark) {
    my ($id,$zone,$label,$era)=@$row;
    $db->do('INSERT INTO zone VALUES (?,?,?,?,0)',undef,$id,$zone,$label,$era // 0);
    $db->do('INSERT INTO nightcap_waypoints VALUES (?,?,1,2,3,4)',undef,$id,$zone);
    $db->do('INSERT INTO nightcap_character_waypoints VALUES (?,?)',undef,$zone eq 'paineel'?43:42,$zone);
}
$Master::client=$player;
$Master::name='Traveler';
sub browse {
    $Master::text=shift;
    @quest::lines=(); @quest::links=();
    Master::EVENT_SAY();
    return join("\n",@quest::lines);
}
$player->{id}=42;
my $hail=browse('Hail, Waypoint Master');
like($hail,qr/36 of 37 waypoints/,'only this player counts');
like($hail,qr/Kunark Pathfinder progress: 26 of 26/,'separate title progress');
is_deeply(\@quest::links,[map { "waypoints $_" } qw(Antonica Kunark Odus Faydwer Planes)],'ordered continent menu');
for my $group (
    ['Antonica','Chapterhouse of the Fallen','East Commonlands','Kael Drakkel'],
    ['Kunark',sort map {$_->{zone}} @$kunark],
    ['Odus',"Erud's Crossing",'The Hole'], ['Faydwer','Greater Faydark','Ocean of Tears'],
    ['Planes','Plane of Fear','Plane of Hate','Plane of Sky']
) {
    my ($region,@expected)=@$group;
    browse("waypoints $region");
    is_deeply(\@quest::links,['Hail',@expected],"$region sorted discovered links and back");
    ok(!(grep { tr/[/[/ > 5 } @quest::lines),'bounded chat lines');
}
$player->{moves}=[];
browse('Paineel');
browse('waypoints invalid');
$player->{level}=54;
unlike(browse('waypoints kunark'),qr/veeshan/,'VP absent below 55');
browse('veeshan');
is_deeply($player->{moves},[],'no undiscovered or underlevel travel');
browse('THE HOLE');
is_deeply($player->{moves},[[39,1,2,3,4]],'typed public recall still works');
$player->{level}=55;
browse('veeshan');
is_deeply($player->{moves}[-1],[108,1,2,3,4],'VP at 55');
$db->do('DELETE FROM completed_tasks WHERE charid=42');
unlike(browse('Hail'),qr/Kunark/,'lost access hides continent and progress');
unlike(browse('waypoints Kunark'),qr/fieldofbone/,'stale continent link denied');
browse('fieldofbone');
is(scalar @{$player->{moves}},2,'stale direct recall denied');
$player->{id}=44;
like(browse('Hail'),qr/no attunements/,'empty discovery guidance');
is_deeply(\@quest::links,[],'no unearned links');
done_testing();
