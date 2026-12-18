# Matron Restora. Keep the Commonlands and legacy PoK scripts identical.
# As at the Waypoint Master, only a saved final completion counts.
sub restora_kunark_access {
	my $era = quest::get_rule("Expansion:CurrentExpansion");
	return 0 unless defined $era && $era =~ /^\d+$/ && $era >= 1;

	my $id = $client->CharacterID();
	return 0 unless $id;
	my $db = Database->new();
	my $access = $db->prepare("SELECT 1 FROM completed_tasks WHERE charid=? AND taskid=9840 AND activityid=-1 LIMIT 1");
	return 0 unless $access;
	$access->execute($id);
	return $access->fetch_hashref() ? 1 : 0;
}

sub bracket_buffs {
	my ($level, $kunark) = @_;
	# One combined HP/AC line. Only the separate slot-four armor stacks.
	# Leave Regrowth, Clarity II and stronger armor to prepared characters.
	return (278,  202,     144, 697) if $level < 10;  # Courage also heals on landing
	return (278,  263,     144, 697) if $level < 20;  # Skin like Rock
	return (278,   89,     144, 174) if $level < 30;  # Daring
	return (278,  422,     144, 174) if $level < 40;  # Skin like Diamond
	return (278,  423,     145, 174) if $level < 50;  # Skin like Nature
	return (278,  423, 18, 145, 174) if $level < 60 || !$kunark;  # Guard
	return (278, 1559, 19, 145, 174);  # Natureskin and Armor of Faith
}

sub EVENT_SAY {
	return unless $text =~ /^hail\b/i;

	my $level = $client->GetLevel();
	# No lookup below 60. A failed lookup still permits the Classic blessings.
	my $kunark = $level >= 60 && eval { restora_kunark_access() };
	foreach my $spell (bracket_buffs($level, $kunark)) {
		# Equal regen can overwrite a higher rank (Clarity II at 52-53).
		next if ($spell == 174 || $spell == 697) && $client->FindBuff(1693);
		next if $spell == 697 && $client->FindBuff(174);
		$client->ApplySpellBuff($spell);
	}

	my $message = "Swift feet and a stout heart, $name.";
	if ($level < 50) {
		my $next = 10 * (1 + int($level / 10));
		$message .= " Return at level $next for stronger blessings.";
	} elsif (!$kunark) {
		$message .= " My final blessings require level 60 and completion of The Road to Kunark.";
	}
	quest::say($message);
}
