# ==============================================================================
# plugin::multiclass — core of the Nightcap multiclass system (ADR 0003)
#
# NPC scripts (The Ancient Chronicler) call these dialogue-facing operations.
# Release persistence belongs to the native atomic ReleaseMulticlassSlot method.
#
# State: character_multiclass (class2, class3) — the ONLY authority. The zone
# binary's LoadMulticlassMask() reads it on zone-in for AA access. qglobals are
# not used anywhere in this system anymore.
#
# DB API (this build): Database->new(), prepare/execute/fetch_hashref.
# Method names must match perl_*.cpp bindings (CharacterID, not GetCharacterID).
# ==============================================================================

my %MC_CLASS_NAMES = (
    1  => 'Warrior',   2  => 'Cleric',    3  => 'Paladin',      4  => 'Ranger',
    5  => 'Shadow Knight', 6 => 'Druid',  7  => 'Monk',         8  => 'Bard',
    9  => 'Rogue',     10 => 'Shaman',    11 => 'Necromancer',  12 => 'Wizard',
    13 => 'Magician',  14 => 'Enchanter', 15 => 'Beastlord',    16 => 'Berserker',
    17 => 'Cairnwright',
);

my %MC_FLAVOR = (
    1  => 'the unbreakable wall of steel',
    2  => 'the light that mends and smites',
    3  => 'the oath sworn in radiance',
    4  => 'the arrow loosed from shadowed woods',
    5  => 'the blade that drinks fear',
    6  => 'the wrath and mercy of the wild',
    7  => 'the fist that needs no weapon',
    8  => 'the song that bends the world',
    9  => 'the knife you never saw',
    10 => 'the spirits\' bargain made flesh',
    11 => 'the whisper beyond the grave',
    12 => 'the raw fire of pure intellect',
    13 => 'the maker of servants from nothing',
    14 => 'the mind that unmakes yours',
    15 => 'the beast and its master, one will',
    16 => 'the fury that cannot be caged',
    17 => 'the hammer that sounds the hidden seam',
);

sub mc_class_name { my ($id) = @_; return $MC_CLASS_NAMES{$id} // 'Unknown'; }
sub mc_flavor     { my ($id) = @_; return $MC_FLAVOR{$id} // ''; }
sub mc_class_id_by_name {
    my ($name) = @_;
    $name = lc($name // '');
    for my $id (keys %MC_CLASS_NAMES) {
        return $id if lc($MC_CLASS_NAMES{$id}) eq $name;
    }
    return 0;
}

# (class2, class3) for a character — 0 when unset
sub mc_get_classes {
    my ($char_id) = @_;
    my $db  = Database->new();
    my $sth = $db->prepare("SELECT class2, class3 FROM character_multiclass WHERE character_id = ?");
    return (0, 0) unless $sth;
    $sth->execute($char_id);
    my $row = $sth->fetch_hashref();
    return (0, 0) unless $row;
    return ($row->{class2} // 0, $row->{class3} // 0);
}

# What would adopting $class_id grant this character? Live counts for the preview.
# Returns hashref: { spells_total, spells_now, skills_new, aa_lines }
sub mc_preview {
    my ($base_class, $class_id, $level) = @_;
    my $db  = Database->new();
    return unless exists $MC_CLASS_NAMES{$class_id} && exists $MC_CLASS_NAMES{$base_class};
    my $cairn_level = 'CASE WHEN id IN (44381,44382) THEN 1 ELSE 255 END';
    my $col = $class_id == 17 ? $cairn_level : "classes$class_id";
    my $col_base = $base_class == 17 ? $cairn_level : "classes$base_class";
    my %out = (spells_total => 0, spells_now => 0, skills_new => 0, aa_lines => 0);

    my $sth = $db->prepare(
        "SELECT COUNT(*) total, SUM($col <= ?) now
         FROM spells_new WHERE $col > 0 AND $col != 255 AND $col_base = 255"
    );
    if ($sth) {
        $sth->execute($level);
        if (my $r = $sth->fetch_hashref()) {
            $out{spells_total} = $r->{total} // 0;
            $out{spells_now}   = $r->{now}   // 0;
        }
    }

    $sth = $db->prepare(
        "SELECT COUNT(DISTINCT skill_id) c FROM skill_caps
         WHERE class_id = ? AND skill_id NOT IN (SELECT skill_id FROM skill_caps WHERE class_id = ?)"
    );
    if ($sth) {
        $sth->execute($class_id, $base_class);
        if (my $r = $sth->fetch_hashref()) { $out{skills_new} = $r->{c} // 0; }
    }

    my $bit = 1 << ($class_id - 1);
    $sth = $db->prepare(
        "SELECT COUNT(*) c FROM aa_ability WHERE enabled = 1 AND (classes & ?) > 0 AND classes != 65535"
    );
    if ($sth) {
        $sth->execute($bit);
        if (my $r = $sth->fetch_hashref()) { $out{aa_lines} = $r->{c} // 0; }
    }

    return \%out;
}

# BEGIN generated AA Paths previews
my %MC_PATH_PREVIEWS = (
    '1.2' => q{Sturdiness 10, Press the Attack 1, Call of Challenge 1, Warlord's Tenacity 6, Blast of Anger 1, Mark of the Mage Hunter 1, Gut Punch 1, Infused by Rage 1},
    '1.3' => q{Sturdiness 10, Press the Attack 1, Call of Challenge 1, Gut Punch 1},
    '2.2' => q{Turn Undead 6, Celestial Hammer 6, Exquisite Benediction 8, Divine Avatar 6, Divine Retribution 2, Ward of Purity 6, Hastened Celestial Hammer 6, Sanctuary 1},
    '2.3' => q{Turn Undead 6, Celestial Hammer 6, Divine Retribution 2, Hastened Celestial Hammer 6},
    '3.2' => q{Cloak of Light 1, Purification 1, Divine Stun 3, Armor of the Inquisitor 3, Hand of Disruption 1, Holy Steed 1, Valiant Steed 1, Rush to Judgment 3},
    '3.3' => q{Cloak of Light 1, Purification 1, Holy Steed 1, Valiant Steed 1},
    '4.2' => q{Precision of the Pathfinder 9, Coat of Thistles 5, Hunter's Fury 3, Protection of the Spirit Wolf 3, Guardian of the Forest 9, Archery Mastery 3, Trick Shot 7, Flaming Arrows 3},
    '4.3' => q{Precision of the Pathfinder 9, Coat of Thistles 5, Hunter's Fury 3, Archery Mastery 3},
    '5.2' => q{Intense Hatred 5, Unholy Steed 1, Touch of the Cursed 6, Explosion of Spite 1, Vicious Bite of Chaos 1, Leech Touch 1, Consumption of the Soul 8, Abyssal Steed 1},
    '5.3' => q{Intense Hatred 5, Unholy Steed 1, Explosion of Spite 1, Abyssal Steed 1},
    '6.2' => q{Wrath of the Wild 3, Nature's Guardian 6, Spirit of the Wood 9, Nature's Boon 11, Teleport Bind 1, Enhanced Root 1, Viscid Roots 2, Convergence of Spirits 6},
    '6.3' => q{Wrath of the Wild 3, Nature's Guardian 6, Teleport Bind 1, Enhanced Root 1},
    '7.2' => q{Distant Strike 1, Unflinching Resolve 3, Eye Gouge 3, Crippling Strike 3, Purify Body 1, Hastened Purification of the Body 3, Stunning Kick 6, Weightless Steps 3},
    '7.3' => q{Distant Strike 1, Unflinching Resolve 3, Eye Gouge 3, Weightless Steps 3},
    '8.2' => q{Fleet of Foot 2, Song of Stone 3, Cacophony 6, Shield of Notes 6, Bladed Song 2, Selo's Enduring Cadence 3, Hymn of the Last Stand 3, Furious Refrain 3},
    '8.3' => q{Fleet of Foot 2, Song of Stone 3, Selo's Enduring Cadence 3, Furious Refrain 3},
    '9.2' => q{Purge Poison 1, Dirty Fighting 3, Ligament Slice 3, Twisted Shank 1, Appraisal 1, Hastened Purification 3, Tumble 1, Envenomed Blades 1},
    '9.3' => q{Purge Poison 1, Dirty Fighting 3, Appraisal 1, Hastened Purification 3},
    '10.2' => q{Spirit Call 5, Virulent Paralysis 3, Ancestral Aid 6, Ancestral Guard 3, Call of the Ancients 8, Rabid Bear 3, Hastened Rabidity 3, Union of Spirits 3},
    '10.3' => q{Spirit Call 5, Virulent Paralysis 3, Ancestral Guard 3, Rabid Bear 3},
    '11.2' => q{Dead Mesmerization 1, Swarm of Decay 3, Call to Corpse 1, Wake the Dead 3, Pestilent Paralysis 1, Fear Storm 1, Flesh to Bone 1, Graverobbing 3},
    '11.3' => q{Dead Mesmerization 1, Swarm of Decay 3, Call to Corpse 1, Flesh to Bone 1},
    '12.2' => q{Translocational Anchor 3, Mind Crash 3, Call of Xuzl 5, Ward of Destruction 5, Strong Root 1, Hastened Root 6, Hastened Mind Crash 5, Teleport Bind 1},
    '12.3' => q{Translocational Anchor 3, Mind Crash 3, Strong Root 1, Hastened Mind Crash 5},
    '13.2' => q{Turn Summoned 8, Elemental Form: Air 3, Servant of Ro 6, Elemental Form: Earth 3, Elemental Form: Fire 3, Elemental Form: Water 3, Heart of Vapor 1, Heart of Flames 1},
    '13.3' => q{Turn Summoned 8, Elemental Form: Air 3, Elemental Form: Fire 3, Elemental Form: Water 3},
    '14.2' => q{Soothing Words 3, Eldritch Rune 8, Stasis 3, Color Shock 1, Bite of Tashani 1, Nightmare Stasis 3, Permanent Illusion 1, Project Illusion 1},
    '14.3' => q{Soothing Words 3, Eldritch Rune 8, Bite of Tashani 1, Permanent Illusion 1},
    '15.2' => q{Bestial Frenzy 10, Roar of Thunder 6, Bite of the Asp 3, Feral Swipe 2, Chameleon Strike 2, Hastened Thunder 5, Frenzied Swipes 1, Frenzy of Spirit 1},
    '15.3' => q{Bestial Frenzy 10, Roar of Thunder 6, Chameleon Strike 2, Hastened Thunder 5},
    '16.2' => q{Tireless Sprint 3, Distraction Attack 3, Blood Pact 4, Uncanny Resilience 3, Blinding Fury 3, Desperation 1, Throwing Mastery 3, Dead Aim 3},
    '16.3' => q{Tireless Sprint 3, Distraction Attack 3, Throwing Mastery 3, Dead Aim 3},
);
# END generated AA Paths previews

# AA Paths belong to the native class record. Dialogue only stages choices.
# Never write a path to class2/class3 or run regular skill reconciliation.
sub mc_path_dialogue {
    my ($client, $say) = @_;
    return 0 unless $client->IsSingleClassWorld();
    my ($a, $b) = ($client->GetAAPath(2), $client->GetAAPath(3));
    my $base = $client->GetClass();
    my $menu = $say =~ /hail/ || $say eq 'classes' || $say eq 'my classes';
    return 0 if $say eq 'walk alone';
    $client->SetEntityVariable('aa.paths.pending', '');
    if (!$a && !$client->CanStartAAPaths()) {
        $client->Message(13, 'Unable to read your AA paths. Please contact the server owner.');
        return 1;
    }
    if (!$a && $say !~ /^aa paths\b/) {
        $client->Message(15, 'Nightcap - Single Class keeps your starting class. Choose two other classes for AAs only.');
        $say = 'aa paths';
    }
    my ($second, $third) = ($a, $b);
    if ($a) {
        $client->Message(15, "Primary class: $MC_CLASS_NAMES{$base}. Specialization: $MC_CLASS_NAMES{$a}. Affinity: $MC_CLASS_NAMES{$b}.");
        if ($say =~ /^aa paths replace ([23])(?: ([1-9]|1[0-6]))?$/) {
            my ($slot, $id) = ($1, $2 || 0);
            return 1 if $id && ($id == $a || $id == $b);
            if ($slot == 2) { $second = $id; } else { $third = $id; }
        } else {
            $client->Message(15, 'Change one AA path here. Shared AAs stay. You recover eligible points from AAs you lose.');
            for my $slot (2, 3) {
                my $name = $MC_CLASS_NAMES{$client->GetAAPath($slot)};
                $client->Message(335, '[' . quest::saylink("aa paths replace $slot", 0, "Replace $name") . ']');
            }
            return 1;
        }
    } else {
        return 1 unless $say =~ /^aa paths(?: ([1-9]|1[0-6])(?: ([1-9]|1[0-6]))?)?$/;
        ($second, $third) = ($1 || 0, $2 || 0);
    }
    return 1 if $second == $base || $third == $base || ($second && $second == $third);
    if (!$second || !$third) {
        $client->Message(15, "Only $MC_CLASS_NAMES{$base} grants spells, skills, disciplines and equipment access. Specialization offers eight AA lines. Affinity offers four. Train every available rank at normal cost.");
        $client->Message(15, "Specialization: $MC_CLASS_NAMES{$second}.") if !$a && $second;
        $client->Message(15, $a ? 'Choose a replacement.' : $second ? 'Choose your Affinity.' : 'Choose your Specialization.');
        my $prefix = $a ? $say : $second ? "aa paths $second" : 'aa paths';
        my @links;
        for my $id (1..16) {
            next if $id == $base || $id == $a || $id == $b || $id == $second;
            push @links, '[' . quest::saylink("$prefix $id", 0, $MC_CLASS_NAMES{$id}) . ']';
            if (@links == 4) { $client->Message(335, join(' ', @links)); @links = (); }
        }
        $client->Message(335, join(' ', @links)) if @links;
        return 1;
    }
    my $major = $MC_PATH_PREVIEWS{"$second.2"};
    my $minor = $MC_PATH_PREVIEWS{"$third.3"};
    return 1 unless $major && $minor;
    my $popup = 6100 + 17 * $second + $third;
    $client->SetEntityVariable('aa.paths.pending', join(',', $popup, $a, $b));
    quest::popup('AA Paths',
        "Primary: $MC_CLASS_NAMES{$base}. Shared AAs follow your primary. Numbers show the highest available rank. Normal costs and prerequisites apply.<br><br>" .
        "Specialization: $MC_CLASS_NAMES{$second}<br>$major<br><br>Affinity: $MC_CLASS_NAMES{$third}<br>$minor<br><br>" .
        'You can use abilities granted by AAs. You gain no class spells, skills, disciplines or equipment rights.<br><br>' .
        ($a ? 'Lose AAs that no longer qualify and recover eligible points. Shared AAs stay.' :
              'Your starting class is permanent. You can replace one AA path at a time here. You cannot add a full class.'), $popup, 1, 0);
    return 1;
}

sub mc_path_confirm {
    my ($client, $popup) = @_;
    return 0 unless $client->IsSingleClassWorld();
    my ($a, $b) = ($client->GetAAPath(2), $client->GetAAPath(3));
    my $pending = $client->GetEntityVariable('aa.paths.pending');
    $client->SetEntityVariable('aa.paths.pending', '');
    return 1 unless $popup >= 6100 && $popup <= 6388;
    return 1 unless defined $pending && $pending eq join(',', $popup, $a, $b);
    my ($second, $third) = (int(($popup - 6100) / 17), ($popup - 6100) % 17);
    if (!$client->ChooseAAPaths($second, $third)) {
        $client->Message(13, 'Change not confirmed. Check #classes. Finish combat and casting before choosing paths.');
        return 1;
    }
    $client->Message(15, 'AA paths saved. Open Alternate Advancement to review your abilities.');
    plugin::mc_path_dialogue($client, 'classes');
    return 1;
}

# Adopt $class_id into the first free slot. Returns (1, msg) or (0, error).
sub mc_apply_class {
    my ($client, $class_id) = @_;
    return (0, 'This character uses AA Paths.') if $client->can('IsSingleClassWorld') && $client->IsSingleClassWorld();
    my $char_id = $client->CharacterID();
    my $base    = $client->GetClass();
    my ($c2, $c3) = plugin::mc_get_classes($char_id);

    return (0, 'That is already your birth discipline.') if $class_id == $base;
    return (0, 'You already carry two additional disciplines. Release one first.') if $c2 && $c3;
    return (0, 'You already carry that discipline.') if $class_id == $c2 || $class_id == $c3;
    return (0, 'No such discipline exists.') unless $MC_CLASS_NAMES{$class_id};
    if ($class_id == 17) {
        return (0, 'Cairnwright training is unavailable.') unless $client->can('AdoptCairnwright') && $client->AdoptCairnwright();
        return (1, 'You have learned the Cairnwright discipline. Strike Cairn and Sound the Seam each need one free slot in your spellbook.');
    }

    my $db = Database->new();
    if (!$c2) {
        my $sth = $db->prepare(
            "INSERT INTO character_multiclass (character_id, class2) VALUES (?, ?)
             ON DUPLICATE KEY UPDATE class2 = VALUES(class2), applied_at = CURRENT_TIMESTAMP"
        );
        $sth->execute($char_id, $class_id);
    } else {
        my $sth = $db->prepare(
            "UPDATE character_multiclass SET class3 = ?, applied_at = CURRENT_TIMESTAMP WHERE character_id = ?"
        );
        $sth->execute($class_id, $char_id);
    }

    # Spell ownership is per-character in the matching server/client catalog.
    # Never mutate shared spell definitions when one character selects a class.

    # Skills are never written by quest code. The C++ lifecycle reconciler owns
    # value-1 native unlocks after the canonical skill_caps baseline is restored.
    $client->ReconcileMulticlassSkills();
    # Reconciliation reloads the saved class slots and sends the new AA table.
    # Grant the level-50 Magician rank while that class is already active.
    if ($class_id == 13 && $client->GetLevel() >= 50 && !$client->GetAAByAAID(16001)) {
        unless ($client->GrantAlternateAdvancementAbility(16001, 1)) {
            $client->Message(13, 'Your class has been saved. Reconnect to retry the Dimensional Armory grant.');
        }
    }

    return (1, "The $MC_CLASS_NAMES{$class_id} discipline awakens within you - " .
               "$MC_FLAVOR{$class_id}. Visit your class merchant near the PoK arrival point " .
               "for spells, songs, or discipline tomes. Camp " .
               "to the character screen for every change to take hold.");
}

# Native release commits slots, earned AA refunds and skill clamps together.
# Requires the matching server binary; never fall back to a separate SQL write.
sub mc_revoke_slot {
    my ($client, $slot) = @_;
    return (0, 'Replace an AA path instead.') if $client->can('IsSingleClassWorld') && $client->IsSingleClassWorld();
    return (0, 'Choose discipline slot 2 or 3.') unless defined($slot) && $slot =~ /\A[23]\z/;
    return (0, 'Discipline release is unavailable. Please contact the server operator.')
        unless $client->can('ReleaseMulticlassSlot');
    my ($c2, $c3) = plugin::mc_get_classes($client->CharacterID());
    my $revoked = $slot == 2 ? $c2 : $c3;
    return (0, 'That discipline slot is already empty.') unless $revoked;
    my $saved = eval { $client->ReleaseMulticlassSlot($slot) };
    return (0, 'The discipline release could not be confirmed. Please reconnect before trying again.') unless $saved;
    return (1, "Your $MC_CLASS_NAMES{$revoked} discipline has been released. " .
               "Class-only alternate abilities were removed and eligible AA points refunded.");
}

1;
