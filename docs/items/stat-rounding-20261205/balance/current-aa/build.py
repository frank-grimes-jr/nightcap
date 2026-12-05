"""Current-AA diagnostic only: never install this executable in a game tree."""
import argparse,hashlib,json,shlex,subprocess
from pathlib import Path
from adapter import patched_main,patched_client

ROOT=Path('/tmp/nightcap-balance-current-aa-rounding-20261205')
AA=Path('/tmp/thj-aa-completion-20261205')
SOURCE=AA/'source';BUILD=AA/'build'
PROOF=Path('/tmp/nightcap-stat-rounding-aa-20261205/baseline-inputs.json')
ZONE='1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef'

def sha(p):
    with Path(p).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def once(s,old,new):
    assert s.count(old)==1,old[:120]
    return s.replace(old,new)
def prepare():
    assert Path(__file__).resolve().parent==ROOT
    proof=json.loads(PROOF.read_bytes())
    assert sha(BUILD/'bin/zone')==ZONE
    for path,pin in proof['inputs'].items():assert sha(path)==pin,path
    for name,patch in [('main',patched_main),('client',patched_client)]:
        (ROOT/(name+'.cpp')).write_text(patch((SOURCE/'zone'/(name+'.cpp')).read_text()))
    h=(ROOT/'harness.in.cpp').read_text()
    start=h.index('if ((db.at("db")');end=h.index('|| server.contains("content_database")',start)
    h=h[:start]+'if (db.at("db") != "peq" || db.at("username") != "balance_rounding" || db.at("host") != "nightcap-current-aa-db-20261205" '+h[end:]
    h=once(h,'if (root.parent_path() != "/tmp" || root.filename().string().rfind("nightcap-balance-", 0) != 0)',
        'if (root != "/tmp/nightcap-balance-current-aa-rounding-20261205")')
    h=once(h,'profile_save_fixture = fixture.value("profile_save_fixture", false);',
        'profile_save_fixture = fixture.value("profile_save_fixture", false); if(profile_save_fixture) throw std::runtime_error("No profile-saving tests in rounding fixture");')
    h=once(h,'race = base_race = 1;\n\t\tdeity = 396;',
        'race = base_race = build.value("race",1);\n\t\tdeity = build.value("deity",396);')
    h=once(h,'if (input.contains("heroic_scaling_control")) {',
        'for(const auto &rule:input.value("rules",json::array())) { std::string actual; const std::string name=rule[0],wanted=rule[1]; if(!RuleManager::Instance()->GetRule(name,actual) || (!wanted.empty() && actual!=wanted && !RuleManager::Instance()->SetRule(name,wanted))) throw std::runtime_error("Invalid fixture rule "+name); }\n\t\tif (input.contains("heroic_scaling_control")) {')
    h=once(h,'(policy == "caster_heal" && build.at("profile") == "war-clr-wiz")',
        '(policy == "caster_heal" && ((build.at("profile") == "war-clr-wiz" && build.at("classes") == json::array({1,2,12})) || (build.at("profile") == "aug-palwarwiz" && build.at("classes") == json::array({3,1,12}))))\n\t\t\t\t\t|| (policy == "melee_heal" && build.at("profile") == "aug-palwar" && build.at("classes") == json::array({3,1}))')
    if (ROOT/'controlled.in.cpp').exists():
        h=once(h,'output["aa_probe"] = NightcapBalanceAAProbe(c,input.at("aa_probe"));',
            'output["aa_probe"] = input.at("aa_probe").value("offensive_probe",false) ? NightcapBalanceBlazeProbe(c,input.at("aa_probe")) : NightcapBalanceAAProbe(c,input.at("aa_probe"));')
        h=once(h,'using json = nlohmann::json;','using json = nlohmann::json;\njson NightcapBalanceBlazeProbe(Client*,const json&);')
    (ROOT/'native_harness.cpp').write_text(h)
    # Existing controller supports burst, regeneration, and Tenacity through
    # actual ActivateAlternateAdvancement; no spell/combat formula is patched.
    runtime=(ROOT/'runtime.in.cpp').read_text()
    runtime=once(runtime,'const std::set<int> supported = {300,308,38,169,515,131};','const std::set<int> supported = {300,308,38,169,515,131,625};')
    runtime=once(runtime,'c->ActivateAlternateAdvancementAbility(r->id,c->GetID());','c->ActivateAlternateAdvancementAbility(r->id,r->base_ability->id == 625 && c->GetTarget() ? c->GetTarget()->GetID() : c->GetID());')
    runtime=once(runtime,'policy != "wpm") {','policy != "wpm" && policy != "rounding_blaze" && policy != "rounding_tenacity") {')
    runtime=once(runtime,'std::vector<int> abilities = {515,308};','std::vector<int> abilities = {515,308};\n\t\tif(policy == "rounding_blaze") abilities = {625};\n\t\tif(policy == "rounding_tenacity") abilities = {300};')
    runtime=once(runtime,'const uint16 heal = c->GetSpellMinLevel(9) <= c->GetLevel() ? 9 : 15;',
        'const uint16 heal = input.value("heal_spell",c->GetSpellMinLevel(9) <= c->GetLevel() ? 9 : 15); if((heal!=9 && heal!=15 && heal!=17) || c->GetSpellMinLevel(heal)>c->GetLevel()) throw std::runtime_error("Ineligible diagnostic heal");')
    if (ROOT/'controlled.in.cpp').exists():runtime=once(runtime,'class BalanceAAActions {',(ROOT/'controlled.in.cpp').read_text()+'\nclass BalanceAAActions {')
    (ROOT/'native_runtime.cpp').write_text(runtime)
    return proof
def flags(name):
    entries=json.loads((BUILD/'compile_commands.json').read_bytes())
    basis='client' if name=='client' else 'main'
    row=next(x for x in entries if x['file']==str(SOURCE/'zone'/(basis+'.cpp')))
    args=shlex.split(row['command'])
    for marker in ('-include-pch','-include'):
        while marker in args:
            i=args.index(marker);assert args[i-1]=='-Xclang' and args[i+1]=='-Xclang'
            del args[i-1:i+3]
    for marker in ('-o','-c'):
        i=args.index(marker);del args[i:i+2]
    args=[x for x in args if x!='-Winvalid-pch']
    args=['-g0' if x=='-g' else x for x in args]
    return args+['-I'+str(SOURCE/'zone'),'-I'+str(ROOT),'-o',str(ROOT/(name+'.o')),'-c',str(ROOT/(name+'.cpp'))]
def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('prepare','light','heavy','harness','runtime','link'));a=p.parse_args()
    proof=prepare()
    if a.phase=='prepare':print('Prepared exact-AA diagnostic inputs',flush=True);return
    for name in (('main',) if a.phase=='light' else ('client','native_harness','native_runtime') if a.phase=='heavy' else ('native_runtime',) if a.phase=='runtime' else ('native_harness',) if a.phase=='harness' else ()):
        command=flags(name)
        with (ROOT/(name+'.log')).open('wb') as log:
            subprocess.run(command,cwd=BUILD,stdout=log,stderr=subprocess.STDOUT,check=True)
        (ROOT/(name+'-compile.json')).write_text(json.dumps(dict(command=command,source=sha(ROOT/(name+'.cpp')),object=sha(ROOT/(name+'.o'))),indent=2))
        print('Compiled '+name,flush=True)
    if a.phase!='link':return
    command=list(proof['commands']['link'])
    for name in ('main','client'):
        old='zone/CMakeFiles/zone.dir/'+name+'.cpp.o';assert command.count(old)==1
        command[command.index(old)]=str(ROOT/(name+'.o'))
    i=command.index('-o');command[i+1]=str(ROOT/'zone')
    command[1:1]=[str(ROOT/'native_harness.o'),str(ROOT/'native_runtime.o'),
        '-Wl,--wrap=_ZNSt13random_device9_M_getvalEv,--wrap=gettimeofday,--wrap=time,--wrap=_ZN11WorldServer10SendPacketEP12ServerPacket']
    with (ROOT/'link.log').open('wb') as log:subprocess.run(command,cwd=BUILD,stdout=log,stderr=subprocess.STDOUT,check=True)
    wrong=subprocess.run([str(ROOT/'zone'),'tests:balance','/tmp/in.json','/tmp/out.json'],cwd='/tmp',capture_output=True)
    assert wrong.returncode==2
    for path,pin in proof['inputs'].items():assert sha(path)==pin,path
    result=dict(status='PASS',baseline_zone=ZONE,diagnostic_zone=sha(ROOT/'zone'),baseline_inputs_sha256=sha(PROOF),
        preserved_link_inputs=proof['inputs'],commands=command,objects={n:sha(ROOT/(n+'.o')) for n in ('main','client','native_harness','native_runtime')},
        sources={p.name:sha(p) for p in ROOT.iterdir() if p.suffix in ('.cpp','.h','.py')},wrong_directory_refused=True,
        scope='Actual AA engine objects; diagnostic main/mock transport and harness only. Same optimization; debug info omitted for four diagnostic TUs; retained PCH removed. Never deploy.')
    (ROOT/'build-result.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS current-AA diagnostic linked',flush=True)
if __name__=='__main__':main()
