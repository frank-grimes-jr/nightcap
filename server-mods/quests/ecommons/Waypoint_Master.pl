# Public recall requires a discovery. Check access on hail, browsing and travel.
sub waypoint_continent {
	my ($zone, $expansion) = @_;
	return 'Kunark' if $expansion == 1;
	return 'Velious' if $expansion == 2 && $zone ne 'kael';
	return 'Odus' if $zone =~ /\A(?:erudnint|erudnext|erudsxing|kerraridge|paineel|tox|hole)\z/;
	return 'Faydwer' if $zone =~ /\A(?:gfaydark|lfaydark|akanon|steamfont|crushbone|mistmoore|kaladima|kaladimb|felwithea|felwitheb|unrest|kedge|butcher|cauldron|oot)\z/;
	return 'Planes' if $zone =~ /\A(?:airplane|fearplane|hateplane)\z/;
	# Include Kael and Chapterhouse with their Everfrost and West Commonlands entrances.
	return 'Antonica';
}

sub EVENT_SAY {
	my $char_id = $client->CharacterID();
	my $db = Database->new();
	my $era = plugin::tunnel_travel_era($client) // 0;
	# Kael and Chapterhouse already belong to the original exploration set.
	my $eligible = " AND (z.expansion<>1 OR (?>=1 AND (z.zoneidnumber<>108 OR ?>=55)))
		AND (z.expansion IN (0,1) OR z.zoneidnumber IN (113,760)
			OR (z.expansion=2 AND ?>=2 AND z.zoneidnumber<>128 AND (z.zoneidnumber NOT IN (124,126,127) OR ?>=46)))";
	my @continents = qw(Antonica Kunark Velious Odus Faydwer Planes);
	my ($selected) = grep { lc($text) eq lc("waypoints $_") } @continents;
	if ($text =~ /^hail/i || $selected) {
		my $sth = $db->prepare(
			"SELECT z.short_name, z.long_name, z.expansion, c.character_id
			 FROM nightcap_waypoints w
			 JOIN zone z ON z.zoneidnumber = w.zone_id AND z.version = 0
			 LEFT JOIN nightcap_character_waypoints c ON c.zone = w.zone AND c.character_id = ?
			 WHERE 1 $eligible ORDER BY z.long_name");
		return unless $sth;
		$sth->execute($char_id, $era, $client->GetLevel(), $era, $client->GetLevel());

		my %destinations;
		my ($found, $total) = (0, 0);
		while (my $row = $sth->fetch_hashref()) {
			++$total;
			next unless $row->{character_id};
			++$found;
			my $continent = waypoint_continent($row->{short_name}, $row->{expansion});
			push @{$destinations{$continent}}, $row->{long_name};
		}

		if ($selected) {
			my @zones = @{$destinations{$selected} || []};
			my $back = quest::saylink('Hail', 1, 'All continents');
			quest::say(@zones ? "$selected - $back" : "No attuned destinations here. $back");
			# Keep RoF2 chat lines short and preserve the original destination saylinks.
			while (@zones) {
				quest::say(join(", ", map { quest::saylink($_, 1) } splice(@zones, 0, 5)));
			}
			return;
		}

		for my $region (qw(Kunark Velious)) {
			my $expansion = $region eq 'Kunark' ? 1 : 2;
			next if $era < $expansion;
			my $progress = $db->prepare("SELECT COUNT(c.character_id) AS found,COUNT(*) AS total FROM nightcap_waypoints w JOIN zone z ON z.zoneidnumber=w.zone_id AND z.version=0 LEFT JOIN nightcap_character_waypoints c ON c.zone=w.zone AND c.character_id=? WHERE z.expansion=? AND z.zoneidnumber<>113");
			if ($progress) {
				$progress->execute($char_id, $expansion);
				my $row=$progress->fetch_hashref();
				quest::say("$region Pathfinder progress: $row->{found} of $row->{total} crystals.") if $row && $row->{total};
			}
		}
		if (!$found) {
			quest::say("Hail, $name. I sense no attunements upon you. Stand upon a waypoint to learn the way back. The original waypoints earn the Explorer title. Each expansion has its own Pathfinder title.");
			return;
		}

		quest::say("Welcome back, $name. You have attuned $found of $total waypoints. Choose a continent or speak the name of your destination.");
		my @links;
		for my $continent (@continents) {
			next unless $destinations{$continent};
			my $count = scalar @{$destinations{$continent}};
			push @links, quest::saylink("waypoints $continent", 1, "$continent ($count)");
		}
		quest::say(join(" - ", @links));
	}
	else {
		my $sth = $db->prepare(
			"SELECT w.zone_id, w.x, w.y, w.z, w.heading FROM nightcap_character_waypoints c
			 JOIN nightcap_waypoints w ON w.zone = c.zone
			 JOIN zone z ON z.zoneidnumber = w.zone_id AND z.version = 0
			 WHERE c.character_id = ? AND LOWER(z.long_name) = LOWER(?) $eligible");
		return unless $sth;
		$sth->execute($char_id, $text, $era, $client->GetLevel(), $era, $client->GetLevel());
		my $row = $sth->fetch_hashref();
		if ($row) {
			quest::say("Safe travels, $name.");
			$client->MovePC($row->{zone_id}, $row->{x}, $row->{y}, $row->{z}, $row->{heading});
		}
	}
}

1;
