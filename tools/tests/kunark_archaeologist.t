use strict;
use warnings;
use DBI;
use JSON::PP;
use Test::More;
use File::Spec;
use Cwd 'abs_path';

my $bundle = abs_path(shift or die "Pass a generated bundle\n");
our ($client, $npc, $zonesn, $instanceid, $text, $platinum, $gold, $silver, $copper,
     $item1_inst, $item2_inst, $item3_inst, $item4_inst);
my ($era, $earned, $reject, $fail_title, $bad_db) = (1, 1, 0, 0, 0);
my (@news, %names, %titles, @faction);
my $db = DBI->connect("dbi:SQLite:dbname=:memory:", "", "", {RaiseError => 1, PrintError => 0});
$db->do("CREATE TABLE nightcap_archaeology(character_id INT,quest_id INT,reward_id INT,granted_at TEXT,PRIMARY KEY(character_id,quest_id))");
$db->do("CREATE TABLE nightcap_archaeology_firsts(quest_id INT PRIMARY KEY,character_id INT)");

sub Database::new { bless {}, 'Database' }
sub Database::prepare {
    my ($self, $sql) = @_;
    die "simulated prepare failure" if $bad_db;
    $sql =~ s/INSERT IGNORE/INSERT OR IGNORE/;
    return bless {s => $db->prepare($sql)}, 'Statement';
}
sub Statement::execute { my $self=shift; $self->{s}->execute(@_); return }
sub Statement::fetch_hashref { $_[0]{s}->fetchrow_hashref() }
sub Statement::rows_affected { $_[0]{s}->rows() }
my ($lore_off, $xp) = (1,0);
sub quest::get_rule { $_[0] eq "Items:DisableLore" ? $lore_off : $era }
sub quest::exp { $xp += $_[0] }
sub quest::getitemname { $names{$_[0]} // 'unknown' }
sub quest::checktitle { $titles{$client->{id}}{$_[0]} }
sub quest::enabletitle { $titles{$client->{id}}{$_[0]}++ unless $fail_title }
sub quest::we { push @news, $_[1] }
sub quest::faction { push @faction, [@_] }
sub plugin::personal_era_completed { $earned }
sub Player::CharacterID { $_[0]{id} }
sub Player::GetCleanName { 'Explorer'.$_[0]{id} }
sub Player::GetInventory { $_[0] }
sub Player::HasItem { $_[0]{pack}{$_[1]} ? 23 : -1 }
sub Player::Message { push @{$_[0]{messages}}, $_[2] }
sub Player::GetItemIDAt { die "wrong cursor" unless $_[1]==33; $_[0]{cursor} // -1 }
sub Player::SummonItem {
    my ($self,$id,$charges)=@_;
    die "charges" unless $charges == -1;
    die "cursor full" if $self->{cursor};
    $self->{cursor} = $id;
    $self->{pack}{$id}++;
}
sub Item::GetID { $_[0]{id} }
sub Item::IsAugmented { $_[0]{aug} }
sub Actor::GetNPCTypeID { $_[0]{id} }
sub Actor::ReturnHandinItems { $_[0]{returns}++ }
sub Actor::CheckHandin {
    my ($self,$player,$have,$need,@slots) = @_;
    die "no slots" unless @slots == 4;
    my %count;
    $count{$_->{id}}++ for grep {$_} @slots;
    die "wrong hand-in" unless encode(\%count) eq encode($have);
    return 0 if $reject;
    my %normalized;
    for my $id (keys %$have) {
        my $base = $id > 200000 && $id < 800000 ? $id % 200000 : $id;
        $normalized{$base} += $have->{$id};
    }
    die "wrong requirement" unless encode(\%normalized) eq encode($need);
    $self->{accepted}++;
    return 1;
}
sub encode { JSON::PP->new->canonical->encode($_[0]) }
sub read_json {
    open my $fh, '<', "config/kunark-archaeologist/$_[0].json" or die $!;
    local $/; return decode_json(<$fh>);
}
my $items = read_json('items');
my $quests = read_json('quests')->{quests};
my %places;
for my $n (@{read_json('world')->{npcs}}) {
    next unless $n->{role} eq 'quest';
    my ($key) = split /_/, $n->{name};
    $places{$key eq 'Auralines' ? 'Auraline' : $key} = $n;
}
for my $key (keys %$items) {
    $names{$items->{$key}{id}} = $key;
}
{
    package plugin;
    for my $f (qw(kunark_archaeologist.pl kunark_archaeologist_data.pl)) {
        do "$bundle/plugins/$f" or die "$f $@ $!";
    }
}
my %handlers;
for my $site (values %places) {
    no warnings 'redefine';
    my $path = "$bundle/quests/$site->{zone}/$site->{id}.pl";
    do $path or die "$path $@ $!";
    $handlers{$site->{id}} = [\&EVENT_ITEM, \&EVENT_SAY];
}
sub visit {
    my ($key) = @_;
    $npc = bless {id => $places{$key}{id},returns => 0,accepted => 0}, 'Actor';
    $zonesn = $places{$key}{zone};
    $instanceid = $platinum = $gold = $silver = $copper = 0;
}
sub say_to {
    $text = shift;
    $handlers{$npc->{id}}[1]->();
}
sub trade {
    my ($list, $expected, $aug) = @_;
    my $before = $npc->{accepted};
    my $returns = $npc->{returns};
    ($item1_inst, $item2_inst, $item3_inst, $item4_inst) =
        map { bless {id=>$_,aug=>$aug}, 'Item' } @$list;
    my $cursor = $client->{cursor};
    $handlers{$npc->{id}}[0]->();
    is($npc->{returns}, $returns+1, 'return bucket once');
    is($npc->{accepted}, $before+($expected?1:0), "native acceptance for @$list");
    is($client->{cursor}, $expected || $cursor, 'cursor output');
    delete $client->{cursor};
}
sub id { $items->{$_[0]}{id} }
$client = bless {id=>3},'Player';
visit('Kuughrak');
say_to('Hail');
ok(!$client->{cursor}, 'hail is free of item grants');
say_to('assistance');
is(delete $client->{cursor},id('Note to Dajrool'),'request note');
say_to('assistance');
ok(!$client->{cursor},'no extra note while held');

my $last = $quests->[0]{steps}[-1];
my @final = map { id($_) } @{$last->{take}};
visit('Taluran');
$era=0; trade(\@final); $era=1;
$earned=0; trade(\@final); $earned=1;
$instanceid=1; trade(\@final); $instanceid=0;
$zonesn='ecommons'; trade(\@final);
visit('Taluran');
$client->{cursor}=999; trade(\@final);
$gold=1; trade(\@final); $gold=0;
$reject=1; trade(\@final); $reject=0;
$bad_db=1;
{ local $SIG{__WARN__}=sub {}; trade(\@final) }
$bad_db=0;
my $reward=id($last->{give});
my $saved=delete $names{$reward}; trade(\@final); $names{$reward}=$saved;
is($db->selectrow_array("SELECT COUNT(*) FROM nightcap_archaeology"),0,'failed trades leave no claims');
$lore_off=0;
$client->{pack}{$reward}=1;
trade(\@final);
$lore_off=1;
is(scalar @news,0,'no false firsts');
ok(!quest::checktitle(112),'no early title');

for my $char (1,2) {
    $client = bless {id=>$char},'Player';
    $fail_title = $char == 1;
    for my $q (@$quests) {
        my $messages = scalar @{$client->{messages} // []};
        visit($q->{start});
        say_to('Hail');
        ok(@{$client->{messages}} > $messages, "guidance for $q->{name}");
        for my $step (@{$q->{steps}}) {
            visit($step->{npc});
            my @input = reverse map {id($_)} @{$step->{take}};
            trade([@input[1..$#input]]);
            trade(\@input,undef,1);
            trade([@input,42]) if @input < 4;
            trade(\@input, id($step->{give}));
        }
        my @tail = map {id($_)} @{$q->{steps}[-1]{take}};
        trade(\@tail);
        if ($fail_title) {
            ok(!quest::checktitle(112), 'failed title is deferred');
            $fail_title=0;
            say_to('Hail');
        }
        is($titles{$char}{112},1,'title once, recovers on hail');
    }
    is(scalar @news,10,'only one announcement per quest across characters');
}
is($xp,200000,"no duplicate or intermediary XP");
visit('Kuughrak');
say_to('assistance');
ok(!$client->{cursor}, 'no note after completion');
is($db->selectrow_array("SELECT COUNT(*) FROM nightcap_archaeology WHERE granted_at IS NOT NULL"),20,'all receipts');
is($db->selectrow_array("SELECT COUNT(*) FROM nightcap_archaeology_firsts WHERE character_id=1"),10,'all firsts');
visit('Dithgar');
my $shield = id('Tainted Shield of Blessed Faith');
$names{$shield+200000}='Wrong name';
trade([$shield+200000,id('Heartstone')]);
$names{$shield+200000}=$names{$shield}.' (Polished)';
trade([$shield+200000,id('Heartstone')],id('Vows of Undying Devotion'));
done_testing();
