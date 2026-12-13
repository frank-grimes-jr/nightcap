# First Zerker. Event
# Lake of Ill Omen
#
# 9/13/07
# Written: Wizardanim
# items: 60189, 60191

my %trial;

sub EVENT_ITEM {
  if ($ulevel >= 46 && $client->CanEarnEpic(16) && plugin::check_handin(\%itemcount, 60189 => 1)) { #axe of the spirit
    $trial{$charid} = 1;
    quest::say("Ah, yes. The signature axe of my good friend, McArik. Here to test your control, hm? I hope you have better luck than I did. As you can see, I didn't fare so well against the enemy I was sent to [defeat]. Here, take these. I fashioned them for you from McArik's throwing axe. You will need them.");
    quest::summonitem(60191); # Item: Bore Axes of the Spirit
    quest::summonitem(60191); # Item: Bore Axes of the Spirit
    quest::summonitem(60191); # Item: Bore Axes of the Spirit
  }
  plugin::return_items(\%itemcount);
}

sub EVENT_SAY {
  return unless $ulevel >= 46 && $client->CanEarnEpic(16) && $trial{$charid};
  if ($text=~/defeat/i && $trial{$charid} == 1 && !$entity_list->GetNPCByNPCTypeID(85225)) {
    quest::say("Argh, it has sensed my presence. It is near! You must protect me and save me from this beast. If you do, you will pass this test. You must yourself take a tooth from its mouth as evidence to show to McArik that you've passed this trial. Tell me if you [need more axes].");
    quest::spawn2(85225,0,0,2158,70,102,120); #An_Impervious_Bloodbeast
    $trial{$charid} = 2;
  }
  if ($text=~/need more axes/i) {
    quest::say("More Axes?");
    quest::summonitem(60191); # Item: Bore Axes of the Spirit
    quest::summonitem(60191); # Item: Bore Axes of the Spirit
    quest::summonitem(60191); # Item: Bore Axes of the Spirit
  }
}

sub EVENT_SIGNAL {
  delete $trial{$_} for grep { $trial{$_} == 2 } keys %trial;
}
#EndFile lakeofillomen\Lingering_Axefall.pl ()
