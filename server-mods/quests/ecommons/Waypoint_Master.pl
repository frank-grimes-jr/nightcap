# Public recall requires a discovery. Check access on both hail and travel.
sub EVENT_SAY {
	my $char_id = $client->CharacterID();
	my $db = Database->new();

	my $kunark = 0;
	if (quest::get_rule("Expansion:CurrentExpansion") >= 1) {
		my $access = $db->prepare("SELECT 1 FROM completed_tasks WHERE charid=? AND taskid=9840 AND activityid=-1 LIMIT 1");
		if ($access) {
			$access->execute($char_id);
			$kunark = 1 if $access->fetch_hashref();
		}
	}
	my $eligible = " AND (z.expansion<>1 OR (?=1 AND (z.zoneidnumber<>108 OR ?>=55)))";
	if ($text =~ /^hail/i) {
		my $sth = $db->prepare(
			"SELECT z.long_name FROM nightcap_character_waypoints c
			 JOIN zone z ON z.short_name = c.zone AND z.version = 0
			 WHERE c.character_id = ? $eligible ORDER BY z.long_name");
		return unless $sth;
		$sth->execute($char_id, $kunark, $client->GetLevel());

		my @links;
		while (my $row = $sth->fetch_hashref()) {
			push @links, quest::saylink($row->{long_name}, 1);
		}

		my $tot = $db->prepare("SELECT COUNT(*) AS total FROM nightcap_waypoints w JOIN zone z ON z.zoneidnumber=w.zone_id AND z.version=0 WHERE 1 $eligible");
		my $total = 0;
		if ($tot) {
			$tot->execute($kunark, $client->GetLevel());
			my $t = $tot->fetch_hashref();
			$total = $t->{total} if $t;
		}

		if ($kunark) {
			my $progress = $db->prepare("SELECT COUNT(c.character_id) AS found,COUNT(*) AS total FROM nightcap_waypoints w JOIN zone z ON z.zoneidnumber=w.zone_id AND z.version=0 LEFT JOIN nightcap_character_waypoints c ON c.zone=w.zone AND c.character_id=? WHERE z.expansion=1");
			if ($progress) {
				$progress->execute($char_id);
				my $row=$progress->fetch_hashref();
				quest::say("Kunark Pathfinder progress: $row->{found} of $row->{total} crystals.") if $row;
			}
		}
		if (!@links) {
			quest::say("Hail, $name. I sense no attunements upon you. Stand upon a waypoint in the wilds or the deep places, and I can return you to it. The original waypoints earn the Explorer title. Kunark has its own Pathfinder title.");
			return;
		}

		quest::say("Welcome back, $name. You have attuned " . scalar(@links) . " of $total waypoints. Speak the name of your destination:");
		# RoF2 chokes on very long say lines -- 8 links per line
		while (@links) {
			quest::say(join(", ", splice(@links, 0, 8)));
		}
	}
	else {
		my $sth = $db->prepare(
			"SELECT w.zone_id, w.x, w.y, w.z, w.heading FROM nightcap_character_waypoints c
			 JOIN nightcap_waypoints w ON w.zone = c.zone
			 JOIN zone z ON z.short_name = w.zone AND z.version = 0
			 WHERE c.character_id = ? AND LOWER(z.long_name) = LOWER(?) $eligible");
		return unless $sth;
		$sth->execute($char_id, $text, $kunark, $client->GetLevel());
		my $row = $sth->fetch_hashref();
		if ($row) {
			quest::say("Safe travels, $name.");
			$client->MovePC($row->{zone_id}, $row->{x}, $row->{y}, $row->{z}, $row->{heading});
		}
	}
}

1;
