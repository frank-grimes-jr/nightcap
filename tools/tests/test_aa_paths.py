"""Exercise the actual zone loader, enrollment, swap and refund with small engine doubles."""
from test_gameplay_policies import ROOT, ZONE, function
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

FIXTURE = r'''
#include "aa_paths.h"
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <map>
#include <string>
#include <vector>
using uint8=uint8_t; using uint16=uint16_t; using uint32=uint32_t; using uint64=uint64_t;
namespace Cairnwright { constexpr int ClassId=17; }
namespace Chat { constexpr int Yellow=0; }
namespace Strings { int ToInt(const char* s){return std::stoi(s);} unsigned ToUnsignedInt(const char* s){return std::stoul(s);} }
namespace fmt { template<typename... T> std::string format(std::string s, T...){return s;} }
struct DB {
    unsigned n=0; bool ok=true; int inserts=0;
    const char* row[4]={"0","0","0","0"};
    bool Success(){return ok;} unsigned RowCount(){return n;} unsigned RowsAffected(){return 1;}
    const char** begin(){return row;}
    DB QueryDatabase(std::string sql,bool retry) {
        assert(!retry);
        if(sql.find("INSERT")==0) ++inserts;
        return *this;
    }
} database;
struct Rank { unsigned current_value=1; int total_cost=9; };
struct Ability {
    unsigned first_rank_id, classes; bool grant_only=false; int charges=0; Rank rank;
    unsigned id=first_rank_id;
    Rank* GetRankByPointsSpent(unsigned){return &rank;}
};
struct Zone {
    int id=22;
    int GetZoneID(){return id;} int GetInstanceID(){return 0;}
    std::map<unsigned,Ability> abilities;
    Ability* GetAlternateAdvancementAbilityByRank(unsigned id){return &abilities.at(id);}
} world, *zone=&world;
struct SkillCaps {
    static SkillCaps* Instance(){assert(false);return nullptr;}
    struct Cap {uint16 cap;}; Cap GetSkillCap(int,int,int){return {};}
};
namespace EQ {namespace skills {std::map<int,int> GetSkillTypeMap(){assert(false);return {};}}}
struct SkillUpdate_Struct {int skillId,value;};
struct EQApplicationPacket {SkillUpdate_Struct* pBuffer=nullptr; EQApplicationPacket(int,int){assert(false);}};
enum {OP_SkillUpdate};
#define safe_delete(x) delete x
#define LogInfo(...)
using Ranks=std::map<unsigned,std::pair<unsigned,unsigned>>;
struct Client {
    int primary=1, m_class2=0,m_class3=0; unsigned m_multiclass_mask=0;
    bool m_has_class_record=false,m_multiclass_state_valid=true,client_data_loaded=true;
    bool auto_attack=false, persist=true, space=true;
    NightcapAAPaths::Pair m_aa_paths;
    int GetClass()const{return primary;}
    int CharacterID(){return 10;} int GetLevel(){return 50;}
    bool Connected(){return true;} bool HasValidEarnedAAState(){return true;}
    bool IsZoning(){return false;} bool IsDead(){return false;} bool IsCasting(){return false;}
    bool IsEngaged(){return false;} int GetAggroCount(){return 0;}
    bool HasTwinGripRecoverySpace(){return space;}
    void InvalidateMulticlassState(){m_multiclass_state_valid=false;}
    void Message(int,const char*){} void QueuePacket(void*){} void DeleteEntityVariable(const char*){}
    void ReconcileBerserkerTwinGrip(){} void RefreshClassPets(){}
    bool ReprojectEarnedAAs(){return true;} void CalcBonuses(){}
    int published=0;
    void SendLoadedAlternateAdvancementTable(){++published;} void SendAlternateAdvancementStats(){}
    uint16 GetRawSkill(int){assert(false);return 0;}
    unsigned wallet=4; unsigned GetAAPoints(){return wallet;}
    struct {unsigned expended_aa=0;} m_epp;
    Ranks m_earned_aa_ranks,aa_ranks;
    struct Skill { int skill,before,after; };
    struct MulticlassReleaseState {
        NightcapAAPaths::Pair paths;
        unsigned old_class2,old_class3,class2,class3,mask; std::vector<Skill> skills;
    };
    bool PersistEarnedAAState(Ranks earned,Ranks usable,unsigned w,unsigned,MulticlassReleaseState* change) {
        assert(change->skills.empty() && change->mask==(1u<<primary));
        if(!persist) return false;
        wallet=w; m_earned_aa_ranks=earned; aa_ranks=usable; m_aa_paths=change->paths;
        return true;
    }
    void LoadMulticlassMask();
    bool ChooseAAPaths(int,int);
    bool CommitClassRelease(MulticlassReleaseState&);
    bool single=true; bool IsSingleClassWorld() const {return single;}
    // ACCESSORS
};
'''

MAIN = r'''
int main(){
    unsigned valid=0;
    for (int p=1;p<=17;p++) for(int a=-1;a<=18;a++) for(int b=-1;b<=18;b++) {
        Client c; c.primary=p; c.LoadMulticlassMask();
        bool legal=a>0 && b>0 && a<=16 && b<=16 && p!=a && p!=b && a!=b;
        assert(c.ChooseAAPaths(a,b)==legal);
        assert(c.GetClassMask()==(1u<<p) && !c.GetClass2() && !c.GetClass3());
        if(!legal){assert(c.published==0);continue;}
        ++valid;
        assert(c.GetAAClassMask()==(1u<<p));
        assert((c.GetAAClassMask(19,1,33884u)&33884u)==((1u<<p)&33884u));
        assert(c.GetAAClassMask(2220,1,0x1fffe)&0x1fffe);
        assert(!(c.GetAAClassMask(30205,1,1u<<16)&(1u<<16)) || p==16);
        assert(!c.ChooseAAPaths(a,b) && !c.ChooseAAPaths(b,a));
    }
    assert(valid==3600 && database.inserts==3600);
    Client ordinary; ordinary.single=false; ordinary.LoadMulticlassMask();
    assert(!ordinary.CanStartAAPaths() && !ordinary.ChooseAAPaths(2,9));
    database.n=1;
    Client released; released.LoadMulticlassMask(); assert(!released.CanStartAAPaths() && !released.ChooseAAPaths(2,3));
    database.row[0]="2"; database.row[1]="12";
    Client illegal; illegal.LoadMulticlassMask(); assert(!illegal.m_multiclass_state_valid);
    Client normal; normal.single=false; normal.LoadMulticlassMask();
    assert(normal.GetClassMask()==4102 && normal.GetAAClassMask()==4102 && !normal.ChooseAAPaths(2,12));
    database.row[2]="2"; database.row[3]="12";
    Client mixed; mixed.LoadMulticlassMask(); assert(!mixed.m_multiclass_state_valid);
    database.row[0]=database.row[1]="0";
    Client c; c.LoadMulticlassMask();
    assert(c.GetAAClassMask()==2 && c.GetClassMask()==2 && !c.GetClass2() && !c.GetClass3());
    zone->id=1; assert(!c.ChooseAAPaths(2,9)); zone->id=202;
    c.auto_attack=true; assert(!c.ChooseAAPaths(2,9)); c.auto_attack=false;
    c.space=false; assert(!c.ChooseAAPaths(2,9)); c.space=true;
    assert(!c.ChooseAAPaths(4,9));
    assert(c.GetAAClassMask(255,2,4)==6 && c.GetAAClassMask(255,8,4)==6);
    assert(c.GetAAClassMask(512,1,4096)==4098 && c.GetAAClassMask(512,3,4096)==4098);
    assert(c.GetAAClassMask(36,1,4)==2 && c.GetAAClassMask(208,1,4096)==2);
    world.abilities={{1,{1,2}},{2,{2,4}},{3,{3,4096}},{4,{4,4096,true}},{5,{5,4096,false,1}}};
    world.abilities.at(2).id=255;
    world.abilities.at(3).id=512;
    for(unsigned i=1;i<=5;++i)c.aa_ranks[world.abilities.at(i).id]=c.m_earned_aa_ranks[i]={1,0};
    // Fixture includes the full native rank chains in both path slots.
    world.abilities.at(2).rank={8,40};
    world.abilities.at(3).rank={3,18};
    c.aa_ranks[255]=c.m_earned_aa_ranks[2]={8,0};
    c.aa_ranks[512]=c.m_earned_aa_ranks[3]={3,0};
    Client failed=c; failed.persist=false;
    assert(!failed.ChooseAAPaths(2,9) && !failed.m_multiclass_state_valid && !failed.published);
    assert(failed.wallet==4 && failed.aa_ranks.size()==5 && failed.GetAAPath(3)==12);
    assert(c.ChooseAAPaths(2,9) && c.wallet==22 && c.GetAAClassMask(107,1,512)==514 && c.GetClassMask()==2);
    assert(c.aa_ranks.size()==2 && c.aa_ranks.count(1) && c.aa_ranks.at(255).first==8);
    assert(c.ChooseAAPaths(7,9) && c.wallet==62 && c.aa_ranks.size()==1);
    database.ok=false; Client bad; bad.LoadMulticlassMask(); assert(!bad.m_multiclass_state_valid);
}
'''


class AAPaths(unittest.TestCase):
    def test_native(self):
        header = (ZONE/'client.h').read_text(encoding='utf8')
        aa = (ZONE/'aa.cpp').read_text(encoding='utf8')
        accessors = '\n'.join(function(header, sig) for sig in (
            'uint32 GetClassMask()', 'uint32 GetAAClassMask(', 'int GetAAPath(',
            'bool CanStartAAPaths()', 'uint8 GetClass2()', 'uint8 GetClass3()'))
        methods = '\n'.join(function(aa, sig) for sig in (
            'void Client::LoadMulticlassMask()', 'bool Client::ChooseAAPaths(', 'bool Client::CommitClassRelease('))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/'test.cpp').write_text(FIXTURE.replace('// ACCESSORS', accessors) + methods + MAIN, encoding='utf8')
            if os.name == 'nt':
                (path/'build.cmd').write_text('@echo off\ncall "C:/BuildTools/VC/Auxiliary/Build/vcvars64.bat" >nul || exit /b 1\n'
                                              f'cl /nologo /EHsc /std:c++17 /I"{ZONE}" test.cpp /Fe:test.exe\n')
                cmd = ['cmd','/d','/c','build.cmd']
            else:
                cmd = ['g++','-std=c++17','-I',str(ZONE),'test.cpp','-o','test.exe']
            subprocess.run(cmd, cwd=path, check=True)
            subprocess.run([str(path/'test.exe')], cwd=path, check=True)

    def test_no_path_eligibility_in_non_aa_systems(self):
        files = {p.name for p in ZONE.glob('*') if p.suffix in {'.cpp','.h','.inc'}
                 and 'GetAAClassMask(' in p.read_text(encoding='utf8',errors='replace')}
        self.assertEqual(files, {'client.h','aa.cpp','bonuses.cpp','client_pet_armor.cpp'})


if __name__ == '__main__':
    unittest.main()
