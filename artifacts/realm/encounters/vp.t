
use Test::More;
our ($client,$entity_list,$doorid,%up,@opened);
$client=bless {}, "Client"; $entity_list=bless {}, "EntityList";
sub EntityList::IsMobSpawnedByNpcTypeID { return $up{$_[1]} }
sub Client::Message {}
sub quest::forcedooropen {push @opened, $_[0]}
sub EVENT_CLICKDOOR {
  my $dragonsup = 0;
  if ($entity_list->IsMobSpawnedByNpcTypeID(108053)) { #Xygoz
    $dragonsup++;
  }
  if ($entity_list->IsMobSpawnedByNpcTypeID(108040)) { #Druushk
    $dragonsup++;
  }
  if ($entity_list->IsMobSpawnedByNpcTypeID(108047)) { #Nexona
    $dragonsup++;
  }
  if ($entity_list->IsMobSpawnedByNpcTypeID(108043)) { #Hoshkar
    $dragonsup++;
  }
  if ($entity_list->IsMobSpawnedByNpcTypeID(108050)) { #Silverwing
    $dragonsup++;
  }
  if ($doorid == 56 || $doorid == 57) {
    if ($dragonsup == 0) {
      $client->Message(0,"You got the door open.");
      quest::forcedooropen(56);
      quest::forcedooropen(57);
    }
    else {
      $client->Message(0,"A seal has been placed on this door by Phara Dar. Perhaps there is a way to remove it.");
    }
  }
}
for $doorid (56,57) {
 for my $case ([[],[56,57]],[[108509,108511,108512,108513,108517],[56,57]],[[108053],[]]) {
  %up=map {$_=>1} @{$case->[0]}; @opened=(); EVENT_CLICKDOOR();
  is_deeply(\@opened,$case->[1],"door $doorid with NPCs @{$case->[0]}");
 }
}
done_testing;
