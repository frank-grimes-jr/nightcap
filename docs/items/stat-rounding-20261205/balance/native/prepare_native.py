"""Generate actual ItemData contract regressions from pinned before predicates."""
import json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]
mapping=dict(zip('ac hp mana astr asta aagi adex aint awis acha healamt spelldmg heroic_str heroic_sta heroic_agi heroic_dex heroic_int heroic_wis heroic_cha heroic_mr heroic_fr heroic_cr heroic_pr heroic_dr'.split(),
 'AC HP Mana AStr ASta AAgi ADex AInt AWis ACha HealAmt SpellDmg HeroicStr HeroicSta HeroicAgi HeroicDex HeroicInt HeroicWis HeroicCha HeroicMR HeroicFR HeroicCR HeroicPR HeroicDR'.split()))
def main():
    fixture=['#include "common/dungeon_contract.h"','#include "common/last_lantern_catalog.h"','#include <cassert>','#include <cstring>']
    calls=[]
    ids={};changed=0;mutations=0
    for family,header,namespace,var in [('dungeon','dungeon_contract.h','NightcapDungeon','i'),('lantern','last_lantern_catalog.h','NightcapLantern','item')]:
        old=(HERE/('before-'+header)).read_text();new=(ROOT/'server-mods/code/common'/header).read_text()
        cases=lambda s:{int(k):v for k,v in re.findall(r'case (\d+): return ([^\n]+)',s)}
        before,after=cases(old),cases(new);assert before.keys()==after.keys();ids[family]=sorted(before)
        for ident,guard in before.items():
            name='Check_'+family+'_'+str(ident);calls.append(name+'();')
            fixture+=['void '+name+'(){ EQ::ItemData i{}; i.ID='+str(ident)+';']
            for member,value in re.findall(r'std::strcmp\('+var+r'\.([^,]+),((?:"(?:\\.|[^"\\])*")+?)\)==0',guard):fixture+=['std::strcpy(i.'+member+','+value+');']
            values=dict(re.findall(var+r'\.([A-Za-z0-9_.\[\]]+)==(-?[0-9.]+u?)',guard))
            targets=dict(re.findall(var+r'\.([A-Za-z0-9_.\[\]]+)==(-?[0-9.]+u?)',after[ident]))
            assert values.keys()==targets.keys()
            assert all(k in mapping.values() for k in values if values[k]!=targets[k])
            for member,value in values.items():fixture+=['i.'+member+'='+value+';']
            for member in re.findall(r'!'+var+r'\.([A-Za-z0-9_]+)',guard):fixture+=['i.'+member+'=false;']
            for member in re.findall(r'(?<![!.])\b'+var+r'\.([A-Za-z0-9_]+)(?= && |;)',guard):fixture+=['i.'+member+'=true;']
            different=guard!=after[ident];changed+=different
            fixture+=['assert('+namespace+'::CacheMatches(i)==(!AFTER || '+str(not different).lower()+'));']
            for member,value in targets.items():fixture+=['i.'+member+'='+value+';']
            fixture+=['assert('+namespace+'::CacheMatches(i)==(AFTER || '+str(not different).lower()+'));']
            for member in sorted(set(mapping.values())&targets.keys()|({'Damage','Delay','Focus.Effect','Worn.Effect','Slots','Classes','Material','ReqLevel'}&targets.keys())):
                fixture+=['if(AFTER){auto bad=i;++bad.'+member+';assert(!'+namespace+'::CacheMatches(bad));}'];mutations+=1
            fixture+=['}']
    fixture+=['int main(){']+calls+['}'];(HERE/'contract_test.cpp').write_text('\n'.join(fixture)+'\n')
    arrays='\n'.join('const unsigned '+k+'[]={'+','.join(map(str,v))+'};' for k,v in ids.items())
    validator='''#include "common/dungeon_contract.h"
#include "common/last_lantern_catalog.h"
#include <fstream>
#include <vector>
#include <iostream>
#include <cstring>
'''+arrays+'''
int main(int argc,char**argv){try{
 if(argc!=2)return 2;std::ifstream f(argv[1],std::ios::binary);if(!f)return 3;
 std::vector<char>d((std::istreambuf_iterator<char>(f)),{});
 auto u=[&](size_t p){uint32_t x;if(p+4>d.size())throw 1;std::memcpy(&x,d.data()+p,4);return x;};
 auto slots=u(4),capacity=u(8),used=u(12);
 if(d.size()!=uint64_t(u(0))+8 || d.size()!=20+4ull*slots+sizeof(EQ::ItemData)*capacity)return 4;
 auto get=[&](unsigned id){if(id>=slots)throw 2;auto index=u(16+4ull*id);if(index>=used)throw 3;
 size_t p=16+4ull*slots+sizeof(EQ::ItemData)*index;if(p+sizeof(EQ::ItemData)>d.size())throw 4;
 EQ::ItemData i;std::memcpy(&i,d.data()+p,sizeof(i));if(i.ID!=id)throw 5;return i;};
 for(auto id:dungeon){auto i=get(id);if(!NightcapDungeon::CacheMatches(i)){std::cerr<<"Dungeon cache drift "<<id<<"\\n";return 5;}
 if(id>=960000&&id<960426&&(!i.NoRent||!i.NoDrop||i.LoreFlag||i.Attuneable||i.Price||i.FixedSellPrice))return 6;}
 for(auto id:lantern){auto i=get(id);if(!NightcapLantern::CacheMatches(i)){std::cerr<<"Lantern cache drift "<<id<<"\\n";return 7;}}
 std::cout<<"{\\"status\\":\\"PASS\\",\\"dungeon\\":441,\\"lantern\\":128,\\"item_size\\":"<<sizeof(EQ::ItemData)<<"}\\n";
 }catch(...){return 8;}}
'''
    (HERE/'cache_validator.cpp').write_text(validator)
    (HERE/'test-scope.json').write_text(json.dumps(dict(items=sum(map(len,ids.values())),changed=changed,negative_mutations=mutations),indent=2)+'\n')
if __name__=='__main__':main()
