use Test::More;
my $root = shift;
our (@awards, %standing);
sub quest::summonitem { push @awards, $_[0] }
sub quest::faction { $standing{$_[0]} += $_[1] }
sub quest::say {} sub quest::emote {} sub quest::exp {} sub quest::ding {}
sub quest::delglobal {} sub quest::depop_withtimer {} sub plugin::return_items {}
sub plugin::check_handin {
    my ($items, %needs) = @_;
    for (keys %needs) { return 0 if ($items->{$_} || 0) < $needs{$_} }
    for (keys %needs) { $items->{$_} -= $needs{$_} }
    return 1;
}
my %loaded;
sub test_trade {
    my ($script,$inputs,$wanted,$rank,$speech,$level) = @_;
    my $pkg = $script;
    $pkg =~ s/\W/_/g;
    unless ($loaded{$pkg}) {
        open(my $fh, '<', "$root/$script.pl") or die $!;
        local $/;
        my $src = <$fh>;
        eval "package T$pkg;\n$src";
        die $@ if $@;
        $loaded{$pkg}=1;
    }
    $pkg = "T$pkg";
    @awards=(); %standing=();
    ${"${pkg}::faction"}=$rank || 1;
    ${"${pkg}::ulevel"}=$level || 50;
    ${"${pkg}::text"}=$speech || '';
    %{"${pkg}::itemcount"}=();
    ${"${pkg}::itemcount"}{$_}++ for @$inputs;
    my $fn = $pkg . ($speech ? '::EVENT_SAY' : '::EVENT_ITEM');
    &$fn();
    is_deeply(\@awards,$wanted,"$script @$inputs");
}
my @tests = (
 ['cabeast/Sirtha_Scarscale',4968,14822,14826,3053,10035],
 ['cabeast/Sarth_Scarscale',4969,12982,14821,3056,10035],
 ['cabeast/Sirtha_Scarscale',4970,14830,3060,10034,10034],
 ['cabeast/Sarth_Scarscale',4971,14824,3061,10034],
 ['cabeast/Sirtha_Scarscale',4972,14825,3062,10032,10032],
 ['cabeast/Sarth_Scarscale',4973,14829,14820,3063,10032],
 ['cabeast/Sirtha_Scarscale',4974,14828,14823,3064,10033],
 ['cabeast/Sarth_Scarscale',4975,14827,3054,10033],
 ['overthere/Xlixinar_Arcut',4976,14783,3053],
 ['overthere/Xlixinar_Arcut',4977,14783,3056],
 ['overthere/Xlixinar_Arcut',4978,14787,3057],
 ['overthere/Xlixinar_Arcut',4979,14786,3060],
 ['overthere/Drixiv_Arcut',4980,14808,3061],
 ['overthere/Drixiv_Arcut',4981,14809,3062],
 ['overthere/Drixiv_Arcut',4982,14831,3063],
 ['overthere/Drixiv_Arcut',4983,14813,3064],
 ['cabeast/Zazlan_Furscale',4984,3064,10033,14767,14768],
 ['cabeast/Shezlie_Furscale',4985,3062,10035,14773,14774],
 ['cabeast/Zazlan_Furscale',4986,3060,10034,14763,14764],
 ['cabeast/Shezlie_Furscale',4987,3063,10033,14775,14776],
 ['cabeast/Zazlan_Furscale',4988,3061,10035,14769,14770],
 ['cabeast/Shezlie_Furscale',4989,3056,10032,14777,14778],
 ['cabeast/Shezlie_Furscale',4990,3053,10034,14771,14772],
 ['cabeast/Zazlan_Furscale',4991,3058,10032,14765,14766]
);
for (@tests) {
    my ($script,$id,@inputs)=@$_;
    test_trade($script,\@inputs,[600000+$id]);
    pop @inputs;
    test_trade($script,\@inputs,[]);
}
test_trade('lakeofillomen/Klok_Foob',[12451,12451],[12448]);
test_trade('lakeofillomen/Klok_Foob',[12451],[]);
test_trade('overthere/Xlixinar_Arcut',[],[14795],1,'pauldrons');
test_trade('cabeast/Prime_Hierophant_Vek',[14795],[]);
test_trade('cabeast/Prime_Hierophant_Vek',[14795,14785,10034,10030],[14787]);
test_trade('cabeast/Prime_Hierophant_Vek',[14784,14785,10034,10030],[14786]);
test_trade('dreadlands/Veltar',[7879,7880,7881],[604199]);
my $h='chardok/Herald_Telcha';
my $q='chardok/Queen_Velazul_Di-zok';
test_trade($h,[],[5728],2,'serve the sarnak');
test_trade($h,[],[],3,'serve the sarnak');
test_trade($h,[],[],2,'serve the sarnak',49);
for ([16972,16972],[22135]) {
    test_trade($h,$_,[]);
    is_deeply(\%standing,{451=>15,307=>15,259=>-1},'standing');
}
test_trade($h,[16972],[]);
is_deeply(\%standing,{},'no partial credit');
test_trade($h,[6476,5728],[605727]);
is($standing{451},500,'completion bonus');
for my $delta (0,200000,400000,600000) {
    my $band=5727+$delta;
    test_trade($h,[$band],[$band]);
    test_trade($q,[6477,6478,$band],[$band,605723]);
    test_trade($q,[6477,6478,$band],[],2);
    test_trade($q,[6477,$band],[]);
    test_trade('charasis/Gandan_Tailfist',[4199+$delta],[4199+$delta,17364]);
    test_trade('cabwest/Marthor',[4199+$delta],[4199+$delta]);
}
done_testing;
