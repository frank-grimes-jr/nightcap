"""Paid glyphs through native purchase, interruption, delivery, restore and repurchase."""
import os
import re
import subprocess
import unittest

from test_aa_availability import SOURCE, execute, function
from verify_aa_tbs_native import STUBS
import test_item_xp_aa_database as database_fixture
import thj_aa_completion_pool as pool


def glyphs():
    _, _, catalog, _ = pool.build()
    ranks = {r['id']: r for r in catalog['aa_ranks']}
    rows = []
    for ability in catalog['aa_ability']:
        if ability['id'] in pool.GLYPHS:
            r = ranks[ability['first_rank_id']]
            assert ability['charges'] == 1 and r['cost'] > 0
            rows.append((ability['id'], r['id'], r['cost'], r['spell'], r['expansion'], ability['classes']))
    assert len(rows) == 13
    return rows


class GlyphLifecycle(unittest.TestCase):
    def test_all_charged_families_and_transaction_failures(self):
        aa = (SOURCE / 'zone/aa.cpp').read_text(encoding='utf8')
        client = (SOURCE / 'zone/client.cpp').read_text(encoding='utf8')
        spells = (SOURCE / 'zone/spells.cpp').read_text(encoding='utf8')
        stub = STUBS.replace('int id=0, current_value=0, expansion=0, level_req=1;',
                             'int spell=0,id=0,current_value=0,expansion=0,level_req=1;')
        stub = stub.replace('struct Zone {', '''struct Zone {
 AA::Rank* GetAlternateAdvancementRank(int id) {auto* a=GetAlternateAdvancementAbilityByRank(id);return a?a->first:nullptr;}''')
        stub = stub.replace('bool ReprojectEarnedAAs();', r'''
 using Earned=decltype(m_earned_aa_ranks);
 Earned disk; UsableAAState projected;
 uint32 saved_wallet=1000, saved_expended=0; int fail=0, published=0, resets=0;
 void reload(){valid=true;m_earned_aa_ranks=disk;aa_ranks=projected;m_pp.aapoints=saved_wallet;m_epp.expended_aa=saved_expended;}
 bool PersistEarnedAAState(Earned e,UsableAAState u,uint32 wallet,uint32 spent,void* =nullptr,int=-1,int64_t reserved_wallet=-1){
  int failure=fail;fail=0;
  auto failed=[&](){valid=false;return false;};
  if(reserved_wallet>=0){ /* NATIVE_WALLET_GUARD */ }
  if(failure!=1){disk=e;projected=u;saved_wallet=wallet;saved_expended=spent;}
  if(failure){valid=false;return false;}reload();return true;
 }
 void Message(int,const char*){} void MessageString(int,int){}
 void ResetAlternateAdvancementTimer(int){++resets;}
 void SendAlternateAdvancementTimer(int,int,int){++published;}
 void ExpendAlternateAdvancementCharge(int){assert(false && "duplicate charge at generic completion");}
 bool FinishAlternateAdvancementPurchase(AA::Rank*,bool,bool,int16=-1);
 void PurchaseAlternateAdvancementRank(int);
 bool ExpendEarnedAACharge(uint32);
 bool PersistEarnedAARemoval(uint32,bool);
 bool DeliverSingleChargeAA(AA::Rank*,const std::function<bool()>&);
 bool Finish(int,int,bool,bool,const std::function<bool()>&);
 void Interrupt(int);
 bool ReprojectEarnedAAs();''')
        stub = stub.replace('/* NATIVE_WALLET_GUARD */', function(
            client, 'if (saved_wallet != static_cast<uint32>(reserved_wallet)'))
        methods = '\n'.join(function(aa, s) for s in [
            'bool Mob::CanUseAlternateAdvancementRank(', 'bool Mob::CanPurchaseAlternateAdvancementRank(',
            'bool Client::HasAlreadyPurchasedRank(', 'void Client::PurchaseAlternateAdvancementRank('])
        methods += '\n' + function(client, 'uint32 Client::GetEarnedAACount(')
        methods += '\n' + function(aa, 'bool Client::FinishAlternateAdvancementPurchase(').split(
            'if (send_message)')[0] + 'return true;\n}\n'
        methods += '\n'.join(function(client, s) for s in [
            'bool Client::ExpendEarnedAACharge(', 'bool Client::PersistEarnedAARemoval(',
            'bool Client::DeliverSingleChargeAA('])
        methods += '\nvoid Client::Interrupt(int casting_spell_aa_id){' + function(
            spells, 'if(casting_spell_aa_id && IsClient())') + '}\n'
        begin = spells.index('AA::Rank *single_charge = nullptr;')
        route = spells[begin:spells.index('switch(CastAction)', begin)]
        end = function(spells[spells.index('Set Recast Timer on spells.'):], 'if (slot == CastingSlot::AltAbility)')
        methods += '''
bool Client::Finish(int aa_id,int spell_id,bool isproc,bool child,const std::function<bool()>& apply){
 int casting_spell_aa_id=aa_id,CastAction=SingleTarget,inventory_slot=0;
 const auto slot=child?CastingSlot::Item:CastingSlot::AltAbility;
''' + route + '''
 if(!deliver_single(apply))return false;
 if(!isproc&&!IsFromTriggeredSpell(slot,inventory_slot)){
''' + end + '''}
 return true;
}
'''
        pre = r'''
#include <functional>
#include <cassert>
#include <cstdint>
#include "common/aa_availability.h"
using int32=int32_t;using int16=int16_t;
namespace Chat {enum{Red,SpellFailure};} enum{INVALID_INDEX=-1,ABILITY_FAILED,SingleTarget,ST_Self=6,ST_Pet=14};
enum class CastingSlot {Item,AltAbility};
bool IsFromTriggeredSpell(CastingSlot s,int){return s==CastingSlot::Item;}
struct {int target_type=ST_Self;} spells[65536];
'''
        fixtures = r'''
int AA::Ability::GetMaxLevel(Mob* who){return first && who->CanUseAlternateAdvancementRank(first);}
AA::Rank* AA::Ability::GetRankByPointsSpent(int points){return points==1?first:nullptr;}
int main(){
 for(auto row:std::vector<std::array<int,6>>{ROWS}){
  AA::Rank rank;auto& a=zone->abilities[row[0]];
  a.id=row[0];a.first_rank_id=row[1];a.charges=1;a.classes=row[5]<<1;a.first=&rank;
  rank.id=row[1];rank.cost=rank.total_cost=row[2];rank.spell=row[3];rank.expansion=row[4];
  rank.current_value=1;rank.base_ability=&a;
  spells[rank.spell].target_type=a.id==5003?ST_Pet:ST_Self;
  Client c;c.reload();c.level=50;c.mask=a.classes & -a.classes;
  auto owned=[&](){return c.GetEarnedAACount(rank.id);};
  auto buy=[&](){c.PurchaseAlternateAdvancementRank(rank.id);};
  auto use=[&](const std::function<bool()>& f){return c.Finish(rank.id,rank.spell,false,false,f);};
  c.fail=1;buy();assert(!c.valid && c.disk.empty());c.reload();
  buy();assert(owned()==1 && c.saved_wallet==1000u-rank.cost && !c.saved_expended);
  buy();c.reload();assert(owned()==1 && c.saved_wallet==1000u-rank.cost);
  c.Interrupt(rank.id);assert(c.resets==1 && owned()==1 && !c.published);
  // A triggered child or proc can apply its own effect, without charging its parent.
  assert(c.Finish(rank.id,rank.spell,true,false,[]{return true;}));
  assert(c.Finish(rank.id,rank.spell,false,true,[]{return true;}));
  assert(c.Finish(rank.id,rank.spell+1,false,false,[]{return true;}));
  assert(owned()==1 && !c.published);
  int applied=0;auto deliver=[&](){++applied;return true;};
  c.fail=1;assert(!use(deliver) && !applied && !c.valid);c.reload();assert(owned()==1);
  assert(!use([](){return false;}));c.reload();assert(owned()==1 && !c.saved_expended && !c.published);
  // An unrelated wallet change within the spell event survives compensation.
  assert(!use([&](){c.saved_wallet+=7;c.m_pp.aapoints+=7;return false;}));c.reload();
  assert(c.saved_wallet==1007u-rank.cost && owned()==1);
  assert(use(deliver) && applied==1 && c.published==1);c.reload();
  assert(!owned() && c.saved_expended==(uint32)rank.cost);
  assert(!use(deliver) && applied==1);buy();c.reload();
  assert(owned()==1 && c.saved_wallet==1007u-2*rank.cost);
  // Lost acknowledgement of a committed debit never delivers or replays the effect.
  c.fail=2;assert(!use(deliver) && applied==1 && !c.valid);c.reload();
  assert(!owned() && c.saved_expended==2u*rank.cost);
  buy();assert(!use([&](){c.fail=1;return false;}) && !c.valid);c.reload();
  assert(!owned() && c.saved_expended==3u*rank.cost);
  buy();assert(!use([&](){c.fail=2;return false;}) && !c.valid);c.reload();
  assert(owned()==1 && c.saved_expended==3u*rank.cost);
  // A wallet-only DB edit after the debit cannot be overwritten by the refund.
  const auto original_wallet=c.saved_wallet;
  assert(!use([&](){c.saved_wallet+=17;return false;}) && !c.valid);c.reload();
  assert(!owned() && c.saved_wallet==original_wallet+17);
  // An unrelated ownership change made by a spell event survives restoration.
  buy();assert(!use([&](){c.m_earned_aa_ranks[99999]={1,0};c.aa_ranks[99999]={1,0};return false;}));
  c.reload();assert(owned()==1 && c.disk.count(99999));
  // If the same family was repurchased in the callback it has a separate charge.
  assert(!use([&](){buy();return false;}) && !c.valid);c.reload();
  assert(owned()==1 && c.disk.count(99999));
  zone->abilities.clear();
 }
}
'''
        rows = ','.join('{' + ','.join(map(str, r)) + '}' for r in glyphs())
        execute('#include <array>\n' + pre + stub + methods + fixtures.replace('ROWS', rows))


@unittest.skipUnless(os.environ.get('NIGHTCAP_ITEM_XP_AA_DB_TEST') == '1', 'disposable MariaDB opt-in')
class GlyphMySQL(unittest.TestCase):
    setUpClass = classmethod(database_fixture.PaidSQLDatabase.setUpClass.__func__)
    cleanup_container = classmethod(database_fixture.PaidSQLDatabase.cleanup_container.__func__)

    def test_charge_rows_and_point_counters_commit_together(self):
        src = (SOURCE/'zone/client.cpp').read_text(encoding='utf8')
        # Use the native canonical transaction's mutation statements verbatim.
        def sql(prefix):
            return re.search('"' + prefix + '[^"]+', src).group()[1:]
        insert = sql('REPLACE INTO character_alternate_abilities')
        remove = sql(r'DELETE FROM character_alternate_abilities WHERE id=\{\} AND aa_id')
        update = sql('UPDATE character_data SET aa_points=')
        statements = [
            'CREATE TEMPORARY TABLE character_data(id INT PRIMARY KEY,aa_points INT,aa_points_spent INT,e_expended_aa_spent INT, CHECK(aa_points>=0)) ENGINE=InnoDB',
            'CREATE TEMPORARY TABLE character_alternate_abilities(id INT,aa_id INT,aa_value INT,charges INT,PRIMARY KEY(id,aa_id)) ENGINE=InnoDB']
        expected = []
        for family, rank, cost, *_ in glyphs():
            statements.append(f'INSERT INTO character_data VALUES({family},100,0,0)')
            wallet, consumed = 100, 0
            def state(owned):
                statements.append(f'SELECT aa_points,aa_points_spent,e_expended_aa_spent,IFNULL(SUM(charges),0) FROM character_data LEFT JOIN character_alternate_abilities USING(id) WHERE id={family} GROUP BY id')
                expected.append(f'{wallet}\t{consumed + owned*cost}\t{consumed}\t{owned}')
            for op in ('buy','latefailure','debit','restore','debit','buy'):
                statements.append('START TRANSACTION')
                if op in ('buy','restore'):
                    statements.append(insert.format(family,rank,1,1))
                    if op=='buy': wallet-=cost
                    else: consumed-=cost
                    owned=1
                else:
                    statements.append(remove.format(family,rank))
                    owned=0
                    if op=='latefailure':
                        statements.extend([update.format(-1,cost,cost,family), 'ROLLBACK'])
                        state(1)
                        continue
                    consumed+=cost
                statements.extend([update.format(wallet,consumed+owned*cost,consumed,family), 'COMMIT'])
                state(owned)
        run = subprocess.run(['docker','exec','-i',self.container,'mariadb','-uroot','--force','-BN','item_xp_test'],
                             text=True,input=';\n'.join(statements)+';\n',capture_output=True)
        self.assertEqual(run.stdout.splitlines(), expected,run.stderr)
        self.assertEqual(len(re.findall('ERROR 4025',run.stderr)),13,run.stderr)
