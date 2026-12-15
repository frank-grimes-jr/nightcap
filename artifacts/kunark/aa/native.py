from audit import *
sys.path.insert(0,'tools/tests')
from test_aa_availability import execute,INCLUDES,STUBS,function
zone=Path('server-mods/code/zone')
aa=(zone/'aa.cpp').read_text(encoding='utf8')
methods='\n'.join(function(aa,s) for s in ['bool Mob::CanUseAlternateAdvancementRank(', 'bool Mob::CanPurchaseAlternateAdvancementRank(', 'bool Client::HasAlreadyPurchasedRank('])
methods+=function((zone/'client.cpp').read_text(),'uint32 Client::GetEarnedAACount(')
methods+=r"""
AA::Rank* AA::Ability::GetRankByPointsSpent(int n){
 for(auto* r=first;r;r=r->next)if(r->current_value==n)return r;return nullptr;}
"""
with (out/'native-input.txt').open('w') as f:
 for x in rows:
  a=A.get(x['family'],dict(first_rank_id=49998,category=1,charges=0,grant_only=0))
  print(x['id'],x['family'],x['ordinal'],x['mask'],x['expansion'],x['cost'],a['first_rank_id'],a['category'],a['charges'],a['grant_only'],len(x['deps']),*(str(g)+' '+str(n) for g,n in x['deps'].items()),file=f)
body=r"""
#include <fstream>
#include "common/personal_era_policy.h"
int main(){
 client_expansion_settings=false;
 std::ifstream data("INPUT");
 std::map<int,AA::Rank> ranks;std::map<int,AA::Rank*> last;
 int i,f,o,m,e,c,first,cat,charges,grant,n;
 while(data>>i>>f>>o>>m>>e>>c>>first>>cat>>charges>>grant>>n){
  auto &a=zone->abilities[f];a.id=f;a.classes=m<<1;a.first_rank_id=first;a.category=cat;a.charges=charges;a.grant_only=grant;
  auto &r=ranks[i];r.id=i;r.base_ability=&a;r.cost=c;r.current_value=o;r.expansion=e;
  if(o==1)a.first=&r;else{r.prev=last[f];r.prev->next=&r;}last[f]=&r;
  for(int j=0;j<n;j++){int g,p;data>>g>>p;r.prereqs[g]=p;}
 }
 assert(ranks.size()==2112);
 unsigned checks=0,bought=0;
 for(int cl=1;cl<=16;cl++){
  Client p;p.class_id=cl;p.mask=1<<cl;p.m_pp.aapoints=100000;
  int expected=0,actual=0;
  for(auto &entry:ranks){
   auto &r=entry.second;
   bool ok=(r.base_ability->classes & p.mask)!=0;
   if(ok&&!r.base_ability->grant_only)expected++;
   for(int l=50;l<=60;l++){
    p.level=l;NightcapProgression::test_allows_aa=NightcapPersonalEra::RequiredAAEra(r.id)==0;
    if(p.CanUseAlternateAdvancementRank(&r)!=ok){std::cerr<<cl<<" bad rank "<<r.id<<std::endl;return 1;}
    ++checks;
   }
  }
  bool progress=true;
  while(progress){
   progress=false;
   for(auto &entry:zone->abilities){
    auto &a=entry.second;if(!(a.classes&p.mask))continue;
    auto &owned=p.aa_ranks;
    int prev=owned.count(a.id)?owned.at(a.id).first:0;
    auto *r=a.GetRankByPointsSpent(prev+1);if(!r)continue;
    if(!p.CanPurchaseAlternateAdvancementRank(r,true,true))continue;
    assert(!a.grant_only);
    p.m_pp.aapoints-=r->cost;
    owned[a.id]={r->current_value,a.charges};p.m_earned_aa_ranks[a.first_rank_id]={r->current_value,a.charges};
    progress=true;actual++;bought++;
   }
  }
  if(actual!=expected){std::cerr<<cl<<" purchased "<<actual<<" expected "<<expected<<std::endl;return 2;}
 }
 std::cout<<checks<<" eligibility checks and "<<bought<<" purchase predicates passed";
}
"""
execute(STUBS+INCLUDES+methods+body.replace('INPUT',(out/'native-input.txt').resolve().as_posix()))
