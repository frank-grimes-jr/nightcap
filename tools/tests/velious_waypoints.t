use strict;
use warnings;
use FindBin;
use DBI;
use JSON::PP;
use Test::More;
our $root = "$FindBin::Bin/../..";
our $db = DBI->connect('dbi:SQLite:dbname=:memory:', '', '',
    {RaiseError=>1, PrintError=>0, sqlite_see_if_its_a_number=>1});
{
    package Database;
    sub new { bless {}, shift }
    sub prepare {
        my $sql = $_[1];
        $sql =~ s/INSERT IGNORE/INSERT OR IGNORE/;
        return bless {sth=>$main::db->prepare($sql)}, 'Statement';
    }
    package Statement;
    sub execute { my $self=shift; $self->{sth}->execute(@_) }
    sub fetch_hashref { $_[0]->{sth}->fetchrow_hashref }
    sub rows_affected { $_[0]->{sth}->rows }

    package quest;
    our $era=2;
    our (@lines, @titles);
    sub get_rule { $era }
    sub say { push @lines,$_[0] }
    sub saylink { '['.($_[2] // $_[0]).']' }
    sub enabletitle { push @titles,$_[0] }
    package Player;
    sub CharacterID { 42 }
    sub GetLevel { $_[0]->{level} }
    sub MovePC { push @{$_[0]->{moves}},$_[1] }
    sub Message { }
    package plugin;
    do "$main::root/server-mods/plugins/personal_era.pl" or die $@||$!;
    do "$main::root/server-mods/plugins/tunnel_travel.pl" or die $@||$!;
    package Marker;
    our ($client,$zonesn,$instanceid);
    do "$main::root/server-mods/quests/global/999240.pl" or die $@||$!;
    package Master;
    our ($client,$name,$text);
    do "$main::root/server-mods/quests/ecommons/Waypoint_Master.pl" or die $@||$!;
    package Keeper;
    our ($client,$npc,$text,$popupid);
    do "$main::root/server-mods/quests/global/Instance_Keeper.pl" or die $@||$!;
    package Eye;
    sub GetNPCTypeID { 997960 }
    sub GetID { 30 }
}
$db->do('CREATE TABLE completed_tasks (charid,taskid,activityid)');
$db->do('CREATE TABLE zone (zoneidnumber,short_name,long_name,expansion,version)');
$db->do('CREATE TABLE nightcap_waypoints (zone_id,zone,x,y,z,heading)');
$db->do('CREATE TABLE nightcap_character_waypoints (character_id,zone,UNIQUE(character_id,zone))');
open my $fh,'<',"$root/config/velious-waypoints.json" or die $!;
my $points=decode_json(do { local $/; <$fh> });
for my $point (@$points, {id=>113,zone=>'kael'}, {id=>108,zone=>'veeshan'}, {id=>760,zone=>'chapterhouse'}) {
    my ($id,$zone)=@$point{qw(id zone)};
    $db->do('INSERT INTO zone VALUES (?,?,?,?,0)',undef,$id,$zone,$zone,$id==108?1:$id==760?19:2);
    $db->do('INSERT INTO nightcap_waypoints VALUES (?,?,1,2,3,4)',undef,$id,$zone);
}
my $player = bless {level=>60,moves=>[]}, 'Player';
$Master::client=$Marker::client=$Keeper::client=$player;
$Master::name='Traveler';
$Marker::instanceid=0;
$Keeper::npc=bless {},'Eye';
$Keeper::text='enter';
$Keeper::popupid=501;
Keeper::EVENT_SAY();
Keeper::EVENT_POPUPRESPONSE();
is_deeply(\@quest::lines,['This expedition is unavailable.'],'no legacy allocation or reset if native method is absent');
sub enter { $Marker::zonesn=shift; Marker::EVENT_ENTER() }
sub browse {
    $Master::text=shift;
    @quest::lines=();
    Master::EVENT_SAY();
    return join("\n",@quest::lines);
}
sub count_found { $db->selectrow_array('SELECT COUNT(*) FROM nightcap_character_waypoints') }
$db->do('INSERT INTO completed_tasks VALUES (42,9840,0),(42,9841,-1),(43,9840,-1)');
enter('warrens');
is(count_found(),0,'Velious alone and another player cannot supply Kunark');
$db->do('INSERT INTO completed_tasks VALUES (42,9840,-1)');
{
    local $quest::era=1;
    enter('warrens');
    is(count_found(),0,'server release still required');
}
{
    local $Marker::instanceid=10;
    enter('warrens');
    is(count_found(),0,'private copy cannot award a crystal');
}
$player->{level}=45;
enter($_) for qw(growthplane mischiefplane templeveeshan sleeper);
is(count_found(),0,'level and key zones protected');
$player->{level}=60;
enter('sleeper');
is(count_found(),0,'no Sleeper recall');
enter('kael');
enter('chapterhouse');
enter('veeshan');
is_deeply(\@quest::titles,[100,101],'separate original and Kunark sets');
for my $point (@$points) {
    enter($point->{zone});
    enter($point->{zone});
}
is(count_found(),22,'one character discovery per zone');
is_deeply(\@quest::titles,[100,101,113],'Velious Pathfinder only once after all 19 crystals');
like(browse('Hail'),qr/Velious Pathfinder progress: 19 of 19/,'correct total');
my $links=browse('waypoints Velious');
for my $point (@$points) {
    like($links,qr/\[\Q$point->{zone}\E\]/,"$point->{zone} listed");
    browse($point->{zone});
}
is_deeply($player->{moves},[map {$_->{id}} @$points],'all 19 recalls resolve to public zones');
$player->{moves}=[];
$player->{level}=45;
unlike(browse('waypoints Velious'),qr/templeveeshan|growthplane|mischiefplane/,'low-level destinations hidden');
browse($_) for qw(templeveeshan growthplane mischiefplane);
is_deeply($player->{moves},[],'typed recall also blocked');
$player->{level}=60;
$db->do('DELETE FROM completed_tasks WHERE taskid=9841');
unlike(browse('Hail'),qr/Velious/,'no menu or progress after losing credential');
unlike(browse('waypoints Velious'),qr/warrens/,'stale continent link blocked');
browse('warrens');
is_deeply($player->{moves},[],'stale recall blocked');
browse('veeshan');
browse('kael');
is_deeply($player->{moves},[108,113],'earlier earned links preserved');
done_testing();
