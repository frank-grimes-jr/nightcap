use strict;
use warnings;
use Test::More;
our ($client,$entity_list,$doorid,%up,@opened,$era,$messages);
$client=bless {}, "Client";
$entity_list=bless {}, "EntityList";
sub EntityList::IsMobSpawnedByNpcTypeID { return $up{$_[1]} }
sub Client::Message { ++$messages }
sub quest::forcedooropen { push @opened, $_[0] }
sub quest::get_rule { die unless $_[0] eq 'Expansion:CurrentExpansion'; return $era }
do shift @ARGV;
die $@ if $@;
for $doorid (56,57) {
    for $era (1,2,3) {
        my @active = $era<=2 ? (108509,108511,108512,108513,108517) : (108050,108053,108040,108047,108043);
        for my $set ([@active], (map { [$_] } @active), [], [108510,108048], [$era<=2 ? 108053 : 108511], [$active[0]]) {
            %up=map {$_=>1} @$set;
            @opened=();
            $messages=0;
            my $blocked=grep {$up{$_}} @active;
            is(EVENT_CLICKDOOR(),1,"handled door $doorid era $era @$set");
            is_deeply(\@opened,$blocked ? [] : [56,57],"seal");
            is($messages,$blocked ? 1 : 0,"blocked feedback");
        }
    }
}
$doorid=55;
is(EVENT_CLICKDOOR(),0,"other doors pass through");
done_testing;
