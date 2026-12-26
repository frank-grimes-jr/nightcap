use strict;
use warnings;
use Test::More;

our ($earned, $fail, @parameters, $query, $era, $velious);
{ package quest;
  sub get_rule { die 'unexpected rule' unless $_[0] eq 'Expansion:CurrentExpansion'; return $main::era; }
}
{ package Database;
  sub new { bless {}, shift }
  sub prepare { $main::query=$_[1]; die 'offline' if $main::fail; bless {}, 'Statement' }
}
{ package Statement;
  sub execute { shift; @main::parameters=@_; return; }
  sub fetch_hashref { return {earned=>($main::query =~ /taskid=9841 AND activityid=-1/ ? $main::velious : $main::earned)}; }
}
{ package FakeClient;
  sub new { bless {level=>50,id=>42,active=>0,assigned=>0,messages=>[]},shift }
  sub GetLevel { $_[0]->{level} }
  sub CharacterID { $_[0]->{id} }
  sub IsTaskActive { $_[0]->{active} == $_[1] }
  sub Message { push @{$_[0]->{messages}},$_[2] }
  sub AssignTask { my ($s,@args)=@_;$s->{arguments}=\@args;$s->{assigned}++;$s->{active}=$args[0] unless $s->{reject};return; }
}
{ package FakeNPC;
  sub new { bless {},shift }
  sub GetNPCTypeID { 999220 }
  sub GetID { 123 }
}
{ package plugin;
  require './server-mods/plugins/personal_era.pl';
}

my $npc=FakeNPC->new();
$earned=0;
my $c=FakeClient->new();
plugin::personal_era_dialogue($c,$npc);
is($c->{assigned},1,'eligible character offered native quest');
is_deeply($c->{arguments},[9840,123,1],'native entity ID and level-enforcement binding');
is_deeply(\@parameters,[42],'character ID bound as parameter');
like($query,qr/taskid=9840 AND activityid=-1/,'only persisted full-completion credential queried');
plugin::personal_era_dialogue($c,$npc);
is($c->{assigned},1,'active task retained; no duplicate assignment');
like($c->{messages}[-1],qr/hail me again/,'active checkpoint offers native retry guidance');
$c=FakeClient->new();$earned=1;
plugin::personal_era_dialogue($c,$npc);
is($c->{assigned},0,'persisted completion does not reassign');
like($c->{messages}[-1],qr/server release schedule/,'personal completion does not promise global release');
$c=FakeClient->new();$earned=0;$c->{level}=49;
plugin::personal_era_dialogue($c,$npc);
is($c->{assigned},0,'below level50 refused');
$c=FakeClient->new();$fail=1;
{ local $SIG{__WARN__}=sub{};plugin::personal_era_dialogue($c,$npc); }
is($c->{assigned},0,'database failure refuses offer');
like($c->{messages}[-1],qr/could not be checked/,'failure is visible without claiming earned');
$fail=0;$c=FakeClient->new();$c->{reject}=1;
plugin::personal_era_dialogue($c,$npc);
like($c->{messages}[-1],qr/could not be added/,'void AssignTask verified through active-task state');
$c=FakeClient->new();$c->{id}='42 OR 1';
plugin::personal_era_dialogue($c,$npc);
is($c->{assigned},0,'malformed identity fails closed');
{
    ($era,$velious)=(1,0);
    $earned=0;$c=FakeClient->new();$c->{level}=60;
    plugin::personal_era_dialogue($c,$npc);
    is($c->{active},9840,'level 60 alone does not bypass Kunark');
    $earned=1;$c=FakeClient->new();$c->{level}=59;
    plugin::personal_era_dialogue($c,$npc);
    is($c->{assigned},0,'earned Kunark waits until 60');
    $c->{level}=60;$era=0;
    plugin::personal_era_dialogue($c,$npc);
    is($c->{assigned},0,'Classic does not offer Velious');
    $era=undef;
    plugin::personal_era_dialogue($c,$npc);
    is($c->{assigned},0,'failed era lookup refuses assignment');
    $era=1;$velious=undef;
    { local $SIG{__WARN__}=sub{};plugin::personal_era_dialogue($c,$npc); }
    is($c->{assigned},0,'failed second credential lookup refuses assignment');
    $velious=0;
    plugin::personal_era_dialogue($c,$npc);
    like($query,qr/taskid=9841 AND activityid=-1/,'checks the exact persisted Velious credential');
    is_deeply($c->{arguments},[9841,123,1],'eligible character gets native level-enforced Velious quest');
    like($c->{messages}[-2],qr/Venril Sathir, Trakanon, Drusella Sathir, and either Gorenaire or Talendor in any order/,'lists the opening objectives');
    like($c->{messages}[-1],qr/all four.*Phara Dar in public Veeshan's Peak.*then hail me/,'public finale follows all four');
    like($c->{messages}[-1],qr/all five guardians.*No Raid is required.*Grind kills do not count/,'explains the seal and public route');
    plugin::personal_era_dialogue($c,$npc);
    is($c->{assigned},1,'retains active Velious journal');
    like($c->{messages}[-1],qr/The Road to Velious.*first four.*Phara Dar.*then hail me.*hail me again/,'Velious finale and retry guidance');
    $c->{active}=0;$velious=1;
    plugin::personal_era_dialogue($c,$npc);
    is($c->{assigned},1,'does not reassign completed Velious on Kunark');
    like($c->{messages}[-1],qr/The Road to Velious is complete.*release schedule/,'does not promise access before release');
    $era=2;
    plugin::personal_era_dialogue($c,$npc);
    is($c->{assigned},1,'keeps completed history after the server opens Velious');
}
done_testing();
