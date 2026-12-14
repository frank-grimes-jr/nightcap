use strict;
use warnings;
use Test::More;
our ($doorid,$status,$client,$era,$held,$moves,$denied);
$client = bless {}, "Client";
sub Client::KeyRingCheck { return $_[0]->{$_[1]} || 0; }
sub Client::KeyRingAdd { $_[0]->{$_[1]}=1; }
sub Client::Message { ++$denied; }
sub plugin::check_hasitem { return $held == $_[1]; }
sub quest::movepc { die "bad destination" unless $_[0] == 108; ++$moves; }
sub quest::get_rule { die "bad rule" unless $_[0] eq 'Expansion:CurrentExpansion'; return "$era"; }
my $file = shift @ARGV;
do $file;
die $@ if $@;
die 'missing player event' unless defined &EVENT_CLICKDOOR;
for my $case ([0,20884,0,0],[0,69311,0,0],[1,0,0,1],[1,20884,0,1],[2,20884,0,1],[1,69311,0,1],[2,69312,0,1],[1,0,100,1]) {
    my $want;
    ($era,$held,$status,$want) = @$case;
    $client = bless {}, "Client";
    $doorid=135;
    $moves=$denied=0;
    EVENT_CLICKDOOR();
    is($moves, $want, "door 135 era $era item $held status $status");
    is($denied, 1-$want, 'feedback');
    $held=0;
    EVENT_CLICKDOOR();
    is($moves,2*$want,'second click');
    is_deeply({%$client},{},'no key grants');
}
done_testing;
