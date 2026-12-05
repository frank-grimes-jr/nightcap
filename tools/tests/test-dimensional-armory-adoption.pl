use strict;
use warnings;
use Test::More;
use FindBin qw($Bin);
use File::Spec;

our ($second, $third) = (0, 0);
{
    package Database;
    sub new { bless {}, shift }
    sub prepare { bless {sql => $_[1]}, 'Statement' }
    package Statement;
    sub execute {
        my ($self, $arg1, $arg2) = @_;
        if ($self->{sql} =~ /^INSERT INTO character_multiclass/) {
            $main::second = $arg2;
        } elsif ($self->{sql} =~ /^UPDATE character_multiclass SET class3/) {
            $main::third = $arg1;
        } elsif ($self->{sql} !~ /^SELECT class2, class3/) {
            die "unexpected query $self->{sql}";
        }
        return 1;
    }
    sub fetch_hashref { return {class2 => $main::second, class3 => $main::third}; }
    package Client;
    sub new { bless {level => $_[1], owned => 0, calls => 0, refresh => 0, messages => []}, shift }
    sub CharacterID { 101 }
    sub GetClass { 1 }
    sub GetLevel { $_[0]->{level} }
    sub ReconcileMulticlassSkills { $_[0]->{refresh}++; $_[0]->{mage} = $main::second == 13 || $main::third == 13; }
    sub GetAAByAAID { die 'wrong family' unless $_[1] == 16001; $_[0]->{owned} }
    sub GrantAlternateAdvancementAbility {
        my ($self, $family, $ordinal) = @_;
        die 'grant before refresh or wrong rank' unless $self->{mage} && $family == 16001 && $ordinal == 1;
        $self->{calls}++;
        return $self->{owned} = $self->{fail} ? 0 : 1;
    }
    sub Message { push @{$_[0]->{messages}}, $_[2] }
    package plugin;
    my $loaded = do File::Spec->catfile($FindBin::Bin, '..', '..', 'server-mods', 'plugins', 'multiclass.pl');
    die $@ || $! unless $loaded;
}

for my $prior (0, 17) {
    ($second, $third) = ($prior, 0);
    my $client = Client->new(50);
    my ($ok) = plugin::mc_apply_class($client,13);
    ok($ok && $client->{owned} && $client->{calls} == 1, "level-50 Mage receives rank immediately with prior slot $prior");
    my ($duplicate) = plugin::mc_apply_class($client,13);
    ok(!$duplicate && $client->{calls} == 1, 'repeated adoption does not grant again');
}
for my $case ([49,13], [50,14]) {
    ($second, $third) = (0,0);
    my $client = Client->new($case->[0]);
    my ($ok) = plugin::mc_apply_class($client,$case->[1]);
    ok($ok && !$client->{calls}, 'under-level or other class receives no grant');
}
($second, $third) = (0,0);
my $client = Client->new(50); $client->{fail} = 1;
my ($ok) = plugin::mc_apply_class($client,13);
ok($ok && $second == 13 && !$client->{owned} && $client->{messages}[0] =~ /Reconnect/, 'failed grant preserves adopted class and explains retry');
done_testing();
