from pathlib import Path
p=Path('tools/tests/test_paladin_progression.py')
s=p.read_text()
a=s.index("        fixture=fixture.replace('Reply reply;'")
b=s.index(' for(bool one',a)
s=s[:a]+"""        fixture=fixture.replace('Reply reply;', 'ItemData target{810099}; bool missing=false; const ItemData *GetItem(unsigned id){assert(id==target.ID);return missing?nullptr:&target;} Reply reply;')
        fixture='#include "common/kunark_epics.h"\\nusing uint32=uint32_t;\\n'+fixture.replace('Yellow, Green','Yellow, Green, Red')
        fixture=fixture.replace('bool TogglePaladinWeaponGrip(int32 slot_id);','''
 bool AscendPaladinEpic(); bool AscendLegacyEpic(uint32);
 bool CanEarnEpic(int); bool CanReceiveEpic(uint32); void RecordEpic(uint32); bool GrantEpic(uint32);
 int held=3,era=0,task=0,activity=-1;unsigned given=0;bool conflict=false,deliver=true;
 bool IsMulticlassMember(int c){return held==c;}
 bool CheckLoreConflict(const ItemData*){return conflict;}
 bool IsTaskActivityActive(int,int){return true;}
 void UpdateTaskActivity(int t,int a,int count){assert(count==1);task=t;activity=a;}
 bool SummonItem(unsigned id){given=id;return deliver;}
 ''')
        source=(native.CODE/'zone/inventory.cpp').read_text()
        method='namespace NightcapProgression { int EffectiveEra(Client *c){return c->era;} }\\n'
        method+=source[source.index('bool Client::CanEarnEpic('):source.index('bool Client::TogglePaladinWeaponGrip(')]
        self.compile_run(fixture+method+r'''
int main(){
 for(const auto &r : KunarkEpics::Rewards){
  Item original;original.data.ID=r.original;
  Client c;c.m_inv.slots[23]=&original;database={};database.observed=&original;
  database.target.ID=r.ascended;
  c.held=0;assert(!c.CanReceiveEpic(r.original) && !c.AscendLegacyEpic(r.original));
  c.held=r.profession;assert(c.CanEarnEpic(c.held)==(c.held==3));
  c.era=1;c.conflict=true;assert(!c.GrantEpic(r.original) && !c.AscendLegacyEpic(r.original));
  c.conflict=false;c.deliver=false;assert(!c.GrantEpic(r.original) && !c.task);
  c.deliver=true;assert(c.GrantEpic(r.original) && c.given==r.ascended);
  assert(c.task==9850+c.held && c.activity==int(r.original==8496 || r.original==20488));
  c.task=0;c.m_inv.slots[24]=&original;
  assert(!c.AscendLegacyEpic(r.original) && !database.queries);
  c.m_inv.slots.erase(24);
  assert(c.AscendLegacyEpic(r.original)==(r.profession!=13));
  assert(!c.task && database.queries==(r.profession==13?0:1));
  if(r.profession!=13)assert(c.m_inv.GetItem(23)->GetID()==r.ascended);
 }
 for(auto &r:KunarkEpics::Trials){
  auto drop=[&](int era,int instance,int version,unsigned spawn,unsigned npc,unsigned table,int roll){
   return KunarkEpics::TrialItem(era,r.zone,instance,version,spawn,npc,table,[=]{return roll;});};
  assert(drop(1,0,0,r.spawn,r.npc,r.table,r.chance)==r.item);
  assert(!drop(0,0,0,r.spawn,r.npc,r.table,1));
  assert(!drop(r.last+1,0,0,r.spawn,r.npc,r.table,1));
  assert(!drop(1,1,0,r.spawn,r.npc,r.table,1));
  assert(!drop(1,0,1,r.spawn,r.npc,r.table,1));
  assert(!drop(1,0,0,0,r.npc,r.table,1));
  assert(!drop(1,0,0,r.spawn,0,r.table,1));
  assert(!drop(1,0,0,r.spawn,r.npc,0,1));
  assert(!drop(1,0,0,r.spawn,r.npc,r.table,r.chance+1));
 }
"""+s[b:]
a=s.index('            baseline=capture')
b=s.index("            self.assertIn('$npc",a)
s=s[:a]+"""            self.assertNotIn('RemoveItem',source)
            self.assertNotIn('quest::summonitem',source)
            self.assertIn('CanEarnEpic',source)
            self.assertIn('AscendLegacyEpic',source)
"""+s[b:]
p.write_text(s)
p=Path('tools/tests/paladin_epic_quests.t')
s=p.read_text().replace(' sub CountItem', ''' sub CanEarnEpic {my ($c,$id)=@_;return grep {$_==$id} ($c->{class},@{$c->{extra}||[]})}
 sub AscendLegacyEpic {push @main::rewards,$_[1]}
 sub IsTaskActive {0}
 sub IsTaskCompleted {0}
 sub AssignTask {$_[0]->{assigned}=$_[1]}
 sub CountItem''').replace(' package MockNPC;', ' package MockNPC; sub GetNPCTypeID {999226}')
s=s[:s.index(' EVENT_ITEM();is_deeply')]+""" EVENT_ITEM();is_deeply(\\@removed,[],'paid trade never removes inventory');
 is($returns,2,'Warrior payment returned');is_deeply(\\@rewards,[],'no paid grant');
 $client->{extra}=[4,7];
 for my $pair (['swiftwind',20487],['earthcaller',20488],['celestial fists',10652]){
  $text='ascend '.$pair->[0];EVENT_SAY();is(pop(@rewards),$pair->[1],'one selected held-class original');
 }
 $text='track celestial fists';EVENT_SAY();is($client->{assigned},9857,'class-specific journal');
 $client->{extra}=[13];
 for $text ('ascend earthcaller','ascend orb of mastery','ascend fire staff','ascend jagged blade extra'){
  EVENT_SAY();is(scalar @rewards,0,'unheld, summoned or malformed request rejected');
 }
}
done_testing();
"""
p.write_text(s)
