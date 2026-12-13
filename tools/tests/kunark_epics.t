use warnings;
use Test::More;
our ($client,$npc,$entity_list,$ulevel,$name,$charid,%qglobals,%itemcount,@earned,@issued,$allowed,$returned);
sub plugin::check_handin {
    my ($have,%need)=@_;
    for(keys %need){return 0 if ($have->{$_}||0)<$need{$_}}
    for(keys %need){delete $have->{$_}}
    return 1;
}
sub plugin::return_items { $returned++ }
sub quest::summonitem {push @issued,$_[0]}
sub quest::AUTOLOAD {}
sub quest::unique_spawn {1}
{
 package Player;
 sub CanEarnEpic {$main::allowed}
 sub CanReceiveEpic {$main::allowed}
 sub GrantEpic {push @main::earned,$_[1]}
 sub ReturnHandinItems {$main::returned++}
 sub GetNPCByNPCTypeID {0}
 sub GetGlobal {0}
}
$client=$npc=$entity_list=bless {},'Player';$name='Tester';$charid=1;
my @cases=(
 ['timorous/Avatar_of_Water',[5532],28023],
 ['dreadlands/Baldric_Slezaf',[20542],20376,20383,20377,20538],
 ['lakerathe/Kazen_Fecae',[20544],20652],
 ['soltemple/Solomen',[14341],14340],
 ['trakanon/Kaiaren',[10652],1688,1689],
 ['trakanon/#Kaiaren',[10652],1688,1689],
 ['lakeofillomen/Keras_McArik',[68299],60210,60211],
 ['sharvahl/Elder_Animist_Dumul',[8495,8496],9060],
 ['emeraldjungle/Elder_Animist_Dumul',[8495,8496],9060]
);
for (@cases) {
 my ($file,$ids,@items)=@$_;
 no warnings 'redefine';
 my $path="./server-mods/quests/$file.pl";
 my $ok=do $path; die "$file $@ $!" if $@ || !defined(&EVENT_ITEM);
 for my $mode ('eligible','locked','partial',($file=~/Kaiaren/?'underlevel':())) {
    @earned=();@issued=();$allowed=$mode ne 'locked';$ulevel=$mode eq 'underlevel'?45:50;
    $returned=0;%itemcount=map {$_=>1} @items;
    delete $itemcount{$items[-1]} if $mode eq 'partial';
    my %before=%itemcount;
    EVENT_ITEM();
    is_deeply(\@earned,$mode eq 'eligible'?$ids:[],"$file $mode awards");
    is_deeply(\%itemcount,$mode eq 'eligible'?{}:\%before,"$file $mode inputs");
    is($returned,1,"$file $mode returns");
 }
}


# Follow the six-scout, glass, forge, and hunt exchanges with the actual camp script.
$allowed=1;$ulevel=50;
for my $step (
 [[4393],[17361,9031]], [[9031],[]], [[9040],[9031,9041]],
 [[9044],[9045]], [[9048],[9049]], [[9049],[9050]], [[9050],[17363]],
 [[9051],[9055,9056]], [[9055,9056],[9055,9056,9057,17362]], [[9057],[9062]]
) {
 @issued=();%itemcount=map {$_=>1} @{$step->[0]};EVENT_ITEM();
 is_deeply(\@issued,$step->[1],"camp exchange @{$step->[0]}");
 is_deeply(\%itemcount,{},'expected input consumed');
}

our ($text,$platinum,$gold,$silver,$copper,$item1,$item2,$item3,$item4,$spawned,$spawn_result);
my %vars;
sub Player::GetEntityVariable {$vars{$_[1]}}
sub Player::SetEntityVariable {$vars{$_[1]}=$_[2]}
sub plugin::check_hasitem {1}
sub quest::spawn2 {$spawned++;return $spawn_result}
sub quest::setglobal {$qglobals{$_[0]}=$_[1]}
do './server-mods/quests/warslikswood/Lurking_Hopeful.pl';
die $@ if $@;
%itemcount=(60210=>1);$returned=$spawned=0;$charid=100;
EVENT_ITEM();is($returned,1,'returns original medal');
%itemcount=();$platinum=1000;$charid=101;
EVENT_ITEM();is($returned,2,'another character cannot use the first medal');
$charid=100;$platinum=1001;EVENT_ITEM();is($returned,3,'overpayment returned');
$platinum=1000;$item1=55;EVENT_ITEM();is($returned,4,'unexpected item returned');
$item1=0;is($spawned,0,'no spawn before exact trade');
$spawn_result=0;EVENT_ITEM();is($returned,5,'failed spawn refunds payment');
%itemcount=(60210=>1);EVENT_ITEM();%itemcount=();$spawn_result=1;EVENT_ITEM();
is($spawned,2,'valid retry after failure');is($returned,6,'one accepted payment');
EVENT_ITEM();is($spawned,2,'replay blocked');is($returned,7,'repeated payment returned');
done_testing();
