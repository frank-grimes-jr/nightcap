"""Copy quality, cross-tier progress, and saved cursor custody."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import test_free_trade as native
import test_item_xp_aa_database as database_fixture


class ConsumeItemPolicy(unittest.TestCase):
    def test_copy_budget_and_partial_progress(self):
        native.FreeTradeTests.compile_run(self, r'''
#include "common/consume_item.h"
#include <cassert>
int main() {
 using namespace NightcapItemXP;
 for(uint8_t t=0;t<4;++t) {
  assert(FeedFamily(1001+200000*t,t)==1001);
  assert(FeedFamily(940024+t,t)==940024);
 }
 const int equivalents[]={1,3,12,48};
 for(uint8_t t=0;t<3;++t) {
  for(uint8_t donor=0;donor<=t;++donor) {
   Progress current{true,t,0};
   const auto count=(equivalents[t+1]-equivalents[t])/equivalents[donor];
   for(int n=1;n<=count;++n) {
    current=FeedProgress(current.tier,current.progress,donor);
    assert(current.valid && current.tier==(n==count?t+1:t));
   }
   assert(current.progress==0);
  }
 }
 assert(FeedProgress(0,Cost(0)/2,0).tier==1);
 assert(FeedProgress(0,Cost(0)/2,0).progress==0);
 assert(FeedProgress(0,0,3).tier==3);
 assert(FeedProgress(1,0,3).progress==0);
 assert(FeedProgress(0,0,2).tier==2);
 assert(FeedProgress(1,Cost(1)-1,1).progress>0);
 assert(!FeedProgress(3,0,0).valid);
 assert(!FeedProgress(0,Cost(0),0).valid);
 assert(!FeedProgress(0,0,4).valid);
}
''')


@unittest.skipUnless(os.environ.get('NIGHTCAP_ITEM_XP_AA_DB_TEST') == '1', 'disposable MariaDB opt-in')
class ConsumeItemDatabase(unittest.TestCase):
    setUpClass = classmethod(database_fixture.PaidSQLDatabase.setUpClass.__func__)
    cleanup_container = classmethod(database_fixture.PaidSQLDatabase.cleanup_container.__func__)

    def test_committed_inventory_queue_and_rolled_back_failures(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'feed.sql'
            native.FreeTradeTests.compile_run(self, r'''
#include "common/consume_item.h"
#include <fstream>
int main(){
 NightcapBazaar::Row item={"7","21","1001","32767","0","9","0","0","0","0","0","0","","0","0","0","5"};
 auto donor=item;donor[1]="33";donor[5]="0";donor[11]="1";
 auto next=donor;next[1]="401";next[2]="222";next[12]="c3a9";
 auto last=next;last[1]="402";last[2]="333";last[12]="";
 auto after=item;after[2]="201001";after[11]="1";
 std::ofstream out(R"PATH(''' + path.as_posix() + r''')PATH");
 out<<NightcapItemXP::FeedSQL(item,after,{donor,next,last},{33,400,409});
}
''')
            feed = path.read_text()
        schema = '''CREATE TEMPORARY TABLE inventory (
 character_id INT UNSIGNED,slot_id INT UNSIGNED,item_id INT UNSIGNED,charges INT UNSIGNED,
 color INT UNSIGNED,augment_one INT UNSIGNED,augment_two INT UNSIGNED,augment_three INT UNSIGNED,
 augment_four INT UNSIGNED,augment_five INT UNSIGNED,augment_six INT UNSIGNED,instnodrop INT UNSIGNED,
 custom_data VARBINARY(500),ornament_icon INT UNSIGNED,ornament_idfile INT UNSIGNED,ornament_hero_model INT,
 guid BIGINT UNSIGNED,PRIMARY KEY(character_id,slot_id){constraint}) ENGINE=InnoDB;
 INSERT INTO inventory VALUES
 (7,21,1001,32767,0,9,0,0,0,0,0,0,NULL,0,0,0,500),
 (7,33,1001,32767,0,0,0,0,0,0,0,1,'',0,0,0,501),
 (7,401,222,32767,0,0,0,0,0,0,0,1,X'C3A9',0,0,0,502),
 (7,402,333,32767,0,0,0,0,0,0,0,1,'',0,0,0,503),
 (8,33,111,1,0,0,0,0,0,0,0,0,'',0,0,0,504);
'''
        execute = 'delimiter $$\n' + feed + '$$\ndelimiter ;\n'
        select = """SELECT GROUP_CONCAT(CONCAT(slot_id,'/',item_id,'/',guid,'/',instnodrop)
 ORDER BY slot_id SEPARATOR ' ') FROM inventory WHERE character_id=7;
 SELECT COUNT(*) FROM inventory WHERE character_id=8;"""
        original = '21/1001/500/0 33/1001/501/1 401/222/502/1 402/333/503/1'
        delivered = '21/201001/500/1 33/222/502/1 401/333/503/1'
        for label, constraint, drift, attempts, expected, errors in [
            ('commit then replay', '', '', 2, delivered, 1),
            ('target drift', '', 'UPDATE inventory SET color=123 WHERE slot_id=21;', 1, original, 1),
            ('donor drift', '', 'UPDATE inventory SET augment_three=44 WHERE slot_id=33;', 1, original, 1),
            ('queue drift', '', "UPDATE inventory SET custom_data='foreign' WHERE slot_id=401;", 1, original, 1),
            ('late cursor shift failure', ',CHECK(slot_id<>33 OR item_id<>222)', '', 1, original, 1),
        ]:
            with self.subTest(label=label):
                script = schema.format(constraint=constraint) + drift + '\n' + execute * attempts + select
                result = subprocess.run(['docker','exec','-i',self.container,'mariadb','-uroot','--batch',
                    '--skip-column-names','--force','item_xp_test'],input=script,text=True,capture_output=True,timeout=30)
                self.assertEqual(result.stdout.splitlines(), [expected,'1'], result.stderr)
                self.assertEqual(result.stderr.count('ERROR '), errors, result.stderr)
