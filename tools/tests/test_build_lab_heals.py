"""Compare the two Build Lab heals to the native player cast path.

Uses the existing native healing harness and in-memory controls only.
"""
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import test_fast_healing as native

WIKI = Path(__file__).resolve().parents[2] / 'wiki'
MODEL = """
const model=require('./assets/build-lab-model.js');
const spells=require('./build-lab-data.json').spells;
const out=[];
for(const id of ['17','15']){
  const spell=model.fromSpell(spells.find(s=>s.id===id));
  for(const primary of [2,11])for(const hwis of [0,119])for(let ha=0;ha<=750;ha++){
    out.push(model.spellValue(spell,{sd:0,ha,hint:0,hwis},primary));
  }
}
console.log(JSON.stringify(out));
"""
CHECK = r"""
int main(){
  try {
    rules["Spells:NightcapTHJBehaviors"]=1;
    rules["Spells:NightcapHeroicSpellScaling"]=1;
    rules["Spells:IgnoreSpellDmgLvlRestriction"]=1;
    rules["Spells:FlatItemExtraSpellAmt"]=1;
    rules["Spells:ItemExtraSpellAmtCalcAsPercent"]=1;
    rules["Spells:ClericInnateHealFocus"]=5;
    const int expected[]={VALUES};
    size_t pos=0;
    Mob caster,target;
    for(int id:{17,15}){
      spells[id].cast_time=id==17?2000:3000;
      spells[id].good_effect=true;
      for(int cls:{2,11})for(int wis:{0,119})for(int ha=0;ha<=750;++ha){
        caster.ha=ha; caster.hwis=wis; caster.cls=cls;
        auto value=NightcapHeroicCast::Cast::Deliver(true,[&]{
          return caster.GetActSpellHealing(id,id==17?65:350,&target,false);
        });
        expect("Build Lab original direct heal",value,expected[pos++]);
      }
    }
    return 0;
  } catch(const std::exception &e){std::cerr<<e.what();return 1;}
}
"""


class BuildLabHealing(unittest.TestCase):
    def test_browser_predictions_match_extracted_native_methods(self):
        values = json.loads(subprocess.check_output(['node','-e',MODEL], cwd=WIKI))
        self.assertEqual(len(values), 6008)
        self.assertTrue(all(type(value) is int for value in values))
        checks = CHECK.replace('VALUES', ','.join(map(str,values)))
        with patch.object(native, 'CASES', checks):
            native.FastHealing('test_floor_and_preservation').test_floor_and_preservation()


if __name__ == '__main__':
    unittest.main()
