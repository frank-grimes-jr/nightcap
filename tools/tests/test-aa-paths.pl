use strict;
use warnings;
use Test::More;
our ($preview, @messages, $popup, @links, $changes);
{
    package quest;
    sub popup { $main::popup = $_[2]; $main::preview = $_[1] }
    sub saylink { push @main::links, $_[0]; return $_[2] || $_[0] }
    package Client;
    sub GetClass { 1 }
    sub GetLevel { 50 }
    sub IsSingleClassWorld { !$_[0]->{ordinary} }
    sub GetAAPath { $_[0]->{$_[1]} || 0 }
    sub CanStartAAPaths { !$_[0]->{used} }
    sub Message { push @main::messages, $_[2] }
    sub SetEntityVariable { $_[0]->{$_[1]}=$_[2] }
    sub GetEntityVariable { $_[0]->{$_[1]} }
    sub GetAAByAAID { $_[0]->{$_[1]} || 0 }
    sub GrantAlternateAdvancementAbility { $_[0]->{$_[1]}=$_[2] }
    sub ChooseAAPaths {
        my ($c,$a,$b)=@_;
        ++$main::changes;
        return 0 if $c->{reject};
        @$c{2,3,'used'}=($a,$b,1);
        return 1;
    }
    package plugin;
    do './server-mods/plugins/multiclass.pl' or die $@ || $!;
}
my $c=bless {}, 'Client';
sub talk { plugin::mc_path_dialogue($c,shift) }
sub confirm { plugin::mc_path_confirm($c,shift) }
$c->{ordinary}=1;
ok(!talk('hail') && !talk('aa paths') && !@links, 'ordinary world keeps its full menu');
$c->{ordinary}=0;
ok(talk('hail') && @links==15,'single world starts directly on path choices');
ok(confirm(302) && !$changes, 'reject stale full class popup even before enrollment');
@links=();
ok(!talk('walk alone'),'oath remains independent');
talk('aa paths');
is(scalar @links,15,'fifteen other classes');
talk('aa paths 2');
ok(!defined $popup && !$changes,'no partial path saved');
for ('aa paths 1 2','aa paths 2 2','aa paths 2 17','aa paths 12 9x') {
    talk($_); ok(!defined $popup && !$changes,"reject $_");
}
talk('aa paths 2 12');
my $first=$popup;
talk('aa paths 2 13');
confirm($first);
ok(!$changes,'stale popup rejected');
talk('aa paths 2 13');
confirm($popup);
is_deeply([@$c{2,3,16001}],[2,13,undef],'Magician path does not grant Dimensional Armory');
like($preview, qr/Specialization: Cleric.*Exquisite Benediction 8.*Affinity: Magician.*Turn Summoned 8/, 'preview displays both tiers and native maxima');
confirm($popup);
is($changes,1,'duplicate confirmation ignored');
ok(talk('embrace warrior') && confirm(302) && confirm(402),'ordinary menu and stale full-class confirmations blocked');
ok(!(plugin::mc_apply_class($c,5))[0] && !(plugin::mc_revoke_slot($c,2))[0],'direct quest calls blocked');
talk('aa paths replace 3 12');
$c->{reject}=1;
confirm($popup);
is($c->{3},13,'rejected native change preserves selection');
$c->{reject}=0;
talk('aa paths replace 3 12');
confirm($popup);
is_deeply([@$c{2,3}],[2,12],'replace only third');
talk('aa paths replace 2 7');
confirm($popup);
is_deeply([@$c{2,3}],[7,12],'replace only second');
$c=bless {used=>1}, 'Client';
$popup=0;
talk('aa paths 2 12');
is($popup,0,'released ordinary character cannot enroll');
done_testing();
