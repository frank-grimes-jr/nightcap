use strict;
use warnings;
use FindBin;
use Test::More;

our $root = "$FindBin::Bin/../../server-mods";
our ($earned, $era) = (1, 1);
our (@links, @moves, @lines);
{
    package quest;
    sub get_rule { die unless $_[0] eq 'Expansion:CurrentExpansion'; $main::era }
    sub say { push @main::lines, $_[0] }
    sub saylink { push @main::links, $_[0]; return "[$_[2]]" }

    package plugin;
    sub personal_era_effective {
        die unless $_[0] == 101;
        my $era=quest::get_rule('Expansion:CurrentExpansion');
        return 0 unless defined $era && $era =~ /\A[012]\z/ && $main::earned;
        return $era < $main::earned ? $era : $main::earned;
    }
    for my $file (qw(tunnel_travel dock_translocators)) {
        do "$main::root/plugins/$file.pl" or die $@ || $!;
    }

    package Actor;
    sub GetNPCTypeID { $_[0]->{id} }
    sub GetZoneID { $_[0]->{zone} }
    sub GetInstanceID { $_[0]->{instance} // 0 }
    sub CharacterID { 101 }
    sub GetX { $_[0]->{x} // 0 }
    sub GetY { 0 }
    sub GetZ { 0 }
    sub GetHP { $_[0]->{hp} // 100 }
    sub GetAggroCount { $_[0]->{aggro} // 0 }
    sub IsCasting { $_[0]->{casting} // 0 }
    sub IsStunned { $_[0]->{stunned} // 0 }
    sub IsMezzed { $_[0]->{mezzed} // 0 }
    sub IsFeared { $_[0]->{feared} // 0 }
    sub GetEntityVariable { $_[0]->{$_[1]} }
    sub SetEntityVariable { $_[0]->{$_[1]} = $_[2] }
    sub MovePC { push @main::moves, [@_[1..$#_]] }
}

# ID, quest directory, expected arrival and outgoing neighbors.
my %ports = (
    37066 => ['oasis',     [37,-812,884,0.25,384],      [96070]],
    93157 => ['overthere', [93,2732,3437,-158,0],       [96070]],
    84208 => ['firiona',   [84,1401,-4395,-103,384],    [96071]],
    68134 => ['butcher',   [68,3169,852,11.66,128],     [96071]],
    96070 => ['timorous',  [96,3408,6050,6.75,128],     [37066,93157]],
    96071 => ['timorous',  [96,-3260,-4545,19.5,44],    [68134,84208]],
);
my %say;
for my $id (sort keys %ports) {
    my $file = "$root/quests/$ports{$id}[0]/$id.pl";
    my $pkg = "Dock$id";
    eval "package $pkg; our (\$client, \$npc, \$text); do \$file or die \$\@ || \$!;";
    die $@ if $@;
    $say{$id} = sub {
        my ($request, %changes) = @_;
        @links = (); @moves = (); @lines = ();
        no strict 'refs';
        local ${$pkg.'::text'} = $request;
        local ${$pkg.'::npc'} = bless {id=>$id}, 'Actor';
        local ${$pkg.'::client'} = bless {zone=>$ports{$id}[1][0], %changes}, 'Actor';
        &{"$pkg\::EVENT_SAY"}();
    };
}

for my $id (sort keys %ports) {
    $say{$id}->('Hail, Translocator');
    my @menu = @links;
    my @dest = @{$ports{$id}[2]};
    is(scalar @menu, scalar @dest, "$id offers only its own crossings");
    is(scalar @moves, 0, 'hail never moves a player');
    for my $target (@dest) {
        my $link = shift @menu;
        $say{$id}->($link);
        is_deeply(\@moves, [$ports{$target}[1]], "$id to $target via $link");
        for my $condition (qw(instance aggro casting stunned mezzed feared hp zone x nightcap_dock_departure)) {
            my %values = (hp=>0, zone=>22, x=>51, nightcap_dock_departure=>time());
            $say{$id}->($link, $condition=>($values{$condition} // 1));
            is(scalar @moves, 0, "$id refuses $condition");
        }
        for my $access ([1,0], [0,1], [1,undef], ['invalid',1], ['00',1]) {
            local ($era,$earned) = @$access;
            my $home = $target == 37066 || $target == 68134;
            $say{$id}->('Hail');
            is(scalar(grep { $_ eq $link } @links), $home ? 1 : 0, 'access applies to menu');
            $say{$id}->($link);
            is_deeply(\@moves, $home ? [$ports{$target}[1]] : [], 'saved link rechecks access');
        }
    }
}
for my $case ([37066,'travel to the Timorous Deep',96070], [93157,'travel to Timorous',96070],
              [96071,'travel to Firiona',84208], [96070,'travel to Overthere',93157]) {
    $say{$case->[0]}->($case->[1]);
    is_deeply(\@moves, [$ports{$case->[2]}[1]], 'stock phrase works');
}
for my $bad ('travel to Oasis', 'travel to South Ro', 'travel to Firiona Deep', 'travel to Firiona now') {
    $say{96071}->($bad);
    is_deeply(\@moves, [], "no unintended travel via $bad");
}
done_testing();
