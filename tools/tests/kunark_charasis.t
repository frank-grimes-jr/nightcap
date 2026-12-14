use strict;
use warnings;
use Test::More;
our ($class,$client,$looted_id,%qglobals,$spawns);
sub plugin::check_hasitem { return $_[1] == 62637; }
sub quest::unique_spawn { die unless $_[0] == 105290; ++$spawns; }
do shift @ARGV;
die $@ if $@;
ok(!defined(&EVENT_CLICKDOOR) && !defined(&EVENT_TIMER), "no scripted locks");
$class="Ranger";
EVENT_ENTERZONE();
is($spawns,1,"Mera");
$looted_id=62638;
is(EVENT_LOOT(),1,"quest restriction preserved");
$qglobals{ranger_epic15_pre}=10;
is(EVENT_LOOT(),0,"quest credit preserved");
done_testing;
