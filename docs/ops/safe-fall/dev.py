"""Read-only LocalDev rows and current source methods, isolated Linux client double."""
from pathlib import Path
import subprocess as sp,sys,json,hashlib
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'tools/tests'))
from test_multiclass_skill_progression import FIXTURE, function
def q(sql):
    out=sp.check_output(['docker','compose','exec','-T','mariadb','mariadb','--defaults-extra-file=/run/local-secrets/client.cnf','-BN','peq','-e','START TRANSACTION READ ONLY; '+sql+'; ROLLBACK;'],text=True)
    return [row.split('\t') for row in out.splitlines()]
rows=q('select class_id,level,cap from skill_caps where skill_id=39 and level between 1 and 60 and cap>0 order by class_id,level')
rules={k:int(v) for k,v in q("select substring_index(rule_name,':',-1),rule_value from rule_values where ruleset_id=1 and rule_name in ('Character:MaxLevel','Character:SkillUpMaximumChancePercentage','Character:SkillUpMinimumChancePercentage','Character:SkillUpModifier')")}
assert rules==dict(MaxLevel=50,SkillUpMaximumChancePercentage=25,SkillUpMinimumChancePercentage=2,SkillUpModifier=100)
table=[[0]*61 for _ in range(17)]
for c,l,v in rows: table[int(c)][int(l)]=int(v)
assert table[7][51]==260 and table[7][50]==255 and table[9][9]==table[8][19]==0
s=FIXTURE[:FIXTURE.index("int rule(")]+'int rule(Rule r){'+''.join(f'if(r=={k})return {v};' for k,v in rules.items())+'throw 1;}\n'+FIXTURE[FIXTURE.index('#define RuleI'):]
s=s[:s.index('  // LocalDev Monk')]+'static const uint16 caps[17][61]='+json.dumps(table).replace('[','{').replace(']','}')+';\nreturn {caps[cls][level]};\n'+s[s.index(' }\n};\nnamespace PlayerEvent'):]
zone=root/'server-mods/code/zone'
client=(zone/'client.cpp').read_text(encoding='utf8')
for sig in ('uint16 Client::MaxSkill(EQ::skills::SkillType skill_id) const','uint16 Client::MaxSkill(EQ::skills::SkillType skill_id,','uint16 Client::GetSkill(','bool Client::CanHaveSkill(','bool Client::HasSkill(','bool Client::CheckIncreaseSkill('):
    s+=function(client,sig)
s+=function((zone/'client_packet.cpp').read_text(encoding='utf8'),'void Client::Handle_OP_SafeFallSuccess(')
s+='''
int main(){
 using namespace EQ::skills;
 EQApplicationPacket packet;
 int cases=0;
 for(int level=1;level<=50;level++)for(int cls=1;cls<=16;cls++)for(int slot:{2,3}){
  Client p;p.held={3,1,1};p.held[slot-1]=cls;p.level=level;
  bool eligible=cls==7 || (cls==9 && level>=10) || (cls==8 && level>=20);
  p.m_pp.skills[SkillSafeFall]=5;
  int start=zone->random.attempts;
  zone->random.roll=98;
  p.Handle_OP_SafeFallSuccess(&packet);
  check(!p.saves,"failed roll granted skill");
  zone->random.roll=0;
  p.Handle_OP_SafeFallSuccess(&packet);
  check(p.GetRawSkill(SkillSafeFall)==5+eligible,"skill-up mismatch");
  p.m_pp.skills[SkillSafeFall]=p.MaxSkill(SkillSafeFall);
  p.Handle_OP_SafeFallSuccess(&packet);
  check(zone->random.attempts==start+2*eligible && p.saves==eligible,"practice count/cap");
  cases++;
 }
 std::cout<<"PASS "<<cases<<" DEV level, held class and slot combinations"<<std::endl;
}
'''
result=sp.run(['docker','exec','-i','nightcap-qa-build-20261127','python3','-B','-c',"""import sys,subprocess,tempfile
with tempfile.TemporaryDirectory(prefix='safe-fall-') as temp:
 subprocess.run(['g++','-std=c++20','-x','c++','-','-o','dev'],cwd=temp,stdin=sys.stdin,check=True)
 subprocess.run(['./dev'],cwd=temp,check=True)"""],input=s,text=True,capture_output=True)
print(result.stdout,result.stderr[-660:])
result.check_returncode()
print(json.dumps(dict(cap_rows=len(rows),rules=rules,native_fixture_sha256=hashlib.sha256(s.encode()).hexdigest(),result=result.stdout.strip()),indent=2))
