use Test::More;
use FindBin;
our ($client,$npc,$zonesn,$instanceid,$text,$name,$level,$era,$earned,$found,$total,$moves,$writes,$title,$sql);
{
    package Player;
    sub CharacterID {42}
    sub GetLevel {$main::level}
    sub Message {}
    sub MovePC {$main::moves++}
    package Database;
    sub new {bless {},shift}
    sub prepare {bless {q=>$_[1]},'Stmt'}
    package Stmt;
    sub execute {
        my ($self,@v)=@_;
        $self->{v}=\@v;
        $main::writes++ if $self->{q}=~/INSERT IGNORE/;
        die "bind count" unless scalar(@v)==($self->{q}=~tr/?/?/);
    }
    sub rows_affected {1}
    sub fetch_hashref {
        my $s=shift;
        return {earned=>$main::earned} if $s->{q}=~/COUNT.*completed_tasks/;
        return $main::earned ? {ok=>1} : undef if $s->{q}=~/completed_tasks/;
        if ($s->{q}=~/LOWER/) {
            $main::sql=$s->{q};
            return undef if !$s->{v}->[2] || ($main::zonesn eq 'veeshan' && $s->{v}->[3]<55);
            return {zone_id=>102,x=>373,y=>-74,z=>2.5,heading=>0};
        }
        return {found=>$main::found,total=>$main::total};
    }
    package plugin;
    do "$FindBin::Bin/../../server-mods/plugins/personal_era.pl" or die $@||$!;
    do "$FindBin::Bin/../../server-mods/plugins/tunnel_travel.pl" or die $@||$!;
    package quest;
    sub get_rule {$main::era}
    sub enabletitle {$main::title=$_[0]}
    sub say {}
}
$client=bless {},'Player';
do "$FindBin::Bin/../../server-mods/quests/global/999240.pl" or die $@||$!;
do "$FindBin::Bin/../../server-mods/quests/ecommons/Waypoint_Master.pl" or die $@||$!;
($instanceid,$writes,$moves,$title,$level,$era,$earned,$found,$total)=(0,0,0,0,50,1,0,26,26);
$zonesn='karnor';$text="Karnor's Castle";
EVENT_ENTER(); EVENT_SAY();
is($writes+$moves,0,'locked character cannot discover or recall');
$earned=1;$era=0;EVENT_ENTER();EVENT_SAY();
is($writes+$moves,0,'server ceiling enforced');
$era=1;$instanceid=42;EVENT_ENTER();is($writes,0,'discovery requires public terrain');
$instanceid=0;EVENT_ENTER(); EVENT_SAY();
is($writes,1,'earned discovery');is($moves,1,'earned recall');is($title,101,'separate Pathfinder title');
like($sql,qr/z\.expansion<>1.*zoneidnumber<>108.*55/,'typed recall checks VP');
$zonesn='veeshan';$text="Veeshan's Peak";$level=54;
EVENT_ENTER();EVENT_SAY();is($writes+$moves,2,'VP still locked at 54');
$level=55;EVENT_ENTER();EVENT_SAY();is($writes+$moves,4,'VP at 55');
$zonesn='befallen';$earned=0;$found=$total=74;EVENT_ENTER();is($title,100,'old Explorer preserved');
done_testing();
