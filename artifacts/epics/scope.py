from pathlib import Path
import re
quests=Path('server-mods/quests')
p=quests/'lakeofillomen/Keras_McArik.pl'
s=p.read_text().replace('  #epic 1.0\n  else {','  #epic 1.0\n  else {\n      return unless $client->CanEarnEpic(16);')
s=s.replace('&& $dragon == undef && $imp == undef','&& !plugin::check_hasitem($client, 60198) && !plugin::check_hasitem($client, 60202)')
s=s.replace('$imp == 1','plugin::check_hasitem($client, 60202)').replace('$hunting == 1 || ','').replace('$mastery == 1 || ','')
s=s.replace('plugin::check_hasitem($client, 68299)','(plugin::check_hasitem($client, 68299) || plugin::check_hasitem($client, 868299))')
s=re.sub(r'(?m)^\s*\$(imp|dragon|hunting|mastery)=(1|undef);\n','\n',s)
s=s.replace('    quest::settimer(1,1000);','')
s=s[:s.index('sub EVENT_TIMER')]+s[s.index('sub Check5GlobalSerk'):]
p.write_text(s)
p=quests/'lakeofillomen/Lingering_Axefall.pl'
s=p.read_text().replace('my $axe = 0;\nmy $beast = 0;','my %trial;')
s=s.replace('  if (plugin::check_handin','  if ($ulevel >= 46 && $client->CanEarnEpic(16) && plugin::check_handin')
s=s.replace('    $axe = 1;\n    $beast = 1;', '    $trial{$charid} = 1;')
s=s.replace('sub EVENT_SAY {','sub EVENT_SAY {\n  return unless $ulevel >= 46 && $client->CanEarnEpic(16) && $trial{$charid};')
s=s.replace('$client->CanEarnEpic(16) && $beast == 1','$trial{$charid} == 1 && !$entity_list->GetNPCByNPCTypeID(85225)').replace('$beast = 0;', '$trial{$charid} = 2;').replace(' && $axe == 1','').replace('  $axe = 0;', '  delete $trial{$_} for grep { $trial{$_} == 2 } keys %trial;')
p.write_text(s)
p=quests/'warslikswood/Lurking_Hopeful.pl'
s=p.read_text()
line=[x for x in s.splitlines() if 'Good timing' in x][0]
p.write_text(r'''# The trial still costs 1000 platinum. Viewing the medal never transfers it.
sub EVENT_SAY {
    return unless $text =~ /hail/i && $ulevel >= 46 && $client->CanEarnEpic(16);
    quest::say("Show me your Medal of Mastery first. Once I return it, keep it in your pack and give me exactly 1000 platinum alone for the trial.");
}

sub EVENT_ITEM {
    my $key = "medal-$charid";
    if ($ulevel < 46 || !$client->CanEarnEpic(16) || $qglobals{raving}
        || $entity_list->GetNPCByNPCTypeID(79127) || $entity_list->GetNPCByNPCTypeID(79126)) {
        $npc->ReturnHandinItems($client);
        return;
    }
    if ($itemcount{60210}) {
        $npc->SetEntityVariable($key, "shown");
        $npc->ReturnHandinItems($client);
        quest::say("Keep the medal. Hand me exactly 1000 platinum alone to begin.");
        return;
    }
    unless (($npc->GetEntityVariable($key) || "") eq "shown" && plugin::check_hasitem($client,60210)
        && !$item1 && !$item2 && !$item3 && !$item4 && $platinum == 1000 && !$gold && !$silver && !$copper) {
        $npc->ReturnHandinItems($client);
        return;
    }
    $npc->SetEntityVariable($key, "");
    my $spawned = quest::spawn2(79127,0,0,395.2,888.8,-212,370);
    unless ($spawned) {
        $npc->ReturnHandinItems($client);
        return;
    }
'''+line+'''
    quest::setglobal("raving",1,0,"M59");
    quest::depop_withtimer();
}
1;
''')
