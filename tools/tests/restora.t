use strict;
use warnings;
use Test::More;
use FindBin;

our ($client, $name, $text, $era, $completed, $fault, @spells, @messages, @queries);

sub quest::say { push @messages, shift }
sub quest::get_rule {
	die "wrong rule" unless $_[0] eq 'Expansion:CurrentExpansion';
	die "no rule" if $fault eq 'rule';
	return $era;
}
sub Player::GetLevel { $_[0]->{level} }
sub Player::CharacterID { $_[0]->{id} }
our %active;
sub Player::FindBuff { $active{$_[1]} }
sub Player::ApplySpellBuff { push @spells, $_[1] }
sub Database::new {
	die "offline" if $fault eq 'connect';
	return bless {}, shift;
}
sub Database::prepare {
	my ($db, $sql) = @_;
	return undef if $fault eq 'prepare';
	like($sql, qr/^SELECT 1 FROM completed_tasks WHERE charid=\? AND taskid=9840 AND activityid=-1 LIMIT 1$/i,
		'persisted character completion only');
	return bless {}, 'Statement';
}
sub Statement::execute {
	my ($s, $id) = @_;
	push @queries, $id;
	die "failed" if $fault eq 'execute';
	$s->{found} = $completed && $id == 23;
	return; # native execute is void
}
sub Statement::fetch_hashref {
	die "failed" if $fault eq 'fetch';
	return $_[0]->{found} ? {1 => 1} : undef;
}

sub hail {
	my ($level, $id, $speech) = @_;
	$client = bless {level => $level, id => $id // 23}, 'Player';
	$name = 'Tester';
	$text = $speech // 'Hail, Matron Restora';
	@spells = @messages = @queries = ();
	EVENT_SAY();
	return join ' ', @spells;
}

my $path = "$FindBin::Bin/../../server-mods/quests";
sub source {
	open my $fh, '<', "$path/$_[0]/Matron_Restora.pl" or die $!;
	local $/;
	return <$fh>;
}
is(source('poknowledge'), source('ecommons'), 'legacy PoK and tunnel use the same policy');
do "$path/ecommons/Matron_Restora.pl";
die $@ if $@;

my @tiers = (
	[1, 9, '278 202 144 697'],
	[10, 19, '278 263 144 697'],
	[20, 29, '278 89 144 174'],
	[30, 39, '278 422 144 174'],
	[40, 49, '278 423 145 174'],
	[50, 59, '278 423 18 145 174'],
	[60, 60, '278 1559 19 145 174'],
);
my $classic = $tiers[5][2];
($era, $completed, $fault) = (1, 1, '');
for my $tier (@tiers) {
	for my $level ($tier->[0] .. $tier->[1]) {
		is(hail($level), $tier->[2], "earned, level $level");
		is_deeply(\@queries, $level < 60 ? [] : [23], 'query only at the unlock');
		is(scalar @messages, 1, 'one answer');
	}
}
unlike($messages[0], qr/return|ten seasons/i, 'no promise of a level 70 tier');
is(hail(60, 24), $classic, 'another character does not inherit credit');
like($messages[0], qr/Road to Kunark/, 'explain the missing credential');
is(hail(60, 0), $classic, 'invalid character');
is_deeply(\@queries, [], 'no lookup without a character');
$completed = 0;
is(hail(60), $classic, 'missing completion');
$completed = 1;
for $era (0, -1, undef, '1oops') {
	is(hail(60), $classic, 'unreleased or invalid expansion');
	is_deeply(\@queries, [], 'no credit query on Classic');
}
$era = 1;
for $fault (qw(rule connect prepare execute fetch)) {
	is(hail(60), $classic, "safe fallback on $fault failure");
}
is(hail(60, 23, 'shail'), '', 'ignore unrelated speech');
is_deeply([@queries, @messages], [], 'no side effects');
is(hail(60, 23, 'HAIL'), $tiers[6][2], 'recovers on next hail');
{
	local %active = (1693 => 1);
	for my $level (19, 50, 51, 52, 53, 54, 60) {
		unlike(hail($level), qr/\b(?:174|697)\b/, "preserve Clarity II at $level");
	}
	is(hail(52), '278 423 18 145', 'other blessings still apply');
}
{
	local %active = (174 => 1);
	is(hail(19), '278 263 144', 'Breeze cannot overwrite Clarity');
}
done_testing();
