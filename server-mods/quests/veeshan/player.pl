# Only the inner seal requires a clear. Skyfire entry remains keyless.
sub EVENT_CLICKDOOR {
  return 0 unless $doorid == 56 || $doorid == 57;

  # A respawn reseals the hall. Check the live roster on every click.
  my @guardians = quest::get_rule("Expansion:CurrentExpansion") =~ /\A[12]\z/
    ? (108509, 108511, 108512, 108513, 108517)
    : (108050, 108053, 108040, 108047, 108043);
  for my $guardian (@guardians) {
    if ($entity_list->IsMobSpawnedByNpcTypeID($guardian)) {
      $client->Message(0, "Phara Dar's seal holds. Defeat the five guardian dragons to open the hall.");
      return 1;
    }
  }

  quest::forcedooropen(56);
  quest::forcedooropen(57);
  return 1; # Do not toggle either door again in native click handling.
}
