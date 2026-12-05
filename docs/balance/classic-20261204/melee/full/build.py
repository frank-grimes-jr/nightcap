"""Full native encounter adapter against exact current shipping inputs."""
import importlib.util
import argparse
import json
from pathlib import Path
import subprocess
from adapter import patched_main,patched_client

ROOT=Path('/tmp/nightcap-balance-classic-20261204/melee-full')
RUNTIME=ROOT.parent
SHIPPING=Path('/tmp/item-attunement-after-ac-20261203-production/candidate')
EXPECTED='cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c'

def once(source,old,new):
    assert source.count(old)==1,'Anchor drift '+old[:100]
    return source.replace(old,new)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--reuse-unchanged',action='store_true');args=parser.parse_args()
    assert Path(__file__).resolve().parent==ROOT
    spec=importlib.util.spec_from_file_location('shipping','/work/build.py')
    b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    b.stage=Path('/tmp/bag-sort-native-20261130/stage')
    manifest=json.loads((ROOT/'shipping-build.json').read_bytes())
    assert manifest['zone']==EXPECTED and b.pin(SHIPPING/'zone')==EXPECTED
    for path,digest in manifest['link_inputs'].items():assert b.pin(path)==digest,path
    extra={Path(path).name.removesuffix('.cpp.o').removesuffix('.o'):path for path in manifest['link_inputs'] if path.endswith('.o')}
    layer=json.loads((SHIPPING/'vfs.json').read_bytes());roots={r['name']:r for r in layer['roots']}
    def current(relative):
        p=str(b.source/relative);return Path(roots.get(p,{}).get('external-contents',p)).read_text()
    for name,fn in [('main',patched_main),('client',patched_client)]:
        dest=ROOT/(name+'.cpp');dest.write_text(fn(current('zone/'+name+'.cpp')))
        key=str(b.source/'zone'/(name+'.cpp'));roots[key]={'type':'file','name':key,'external-contents':str(dest)}
    harness=(ROOT/'harness.in.cpp').read_text()
    start=harness.index('if ((db.at("db")');end=harness.index('|| server.contains("content_database")',start)
    harness=harness[:start]+'if (db.at("db") != "nightcap_classic_balance_20261204" || db.at("username") != "classic_balance_261204" || db.at("host") != "nightcap-classic-balance-db-20261204" '+harness[end:]
    harness=once(harness,'if (root.parent_path() != "/tmp" || root.filename().string().rfind("nightcap-balance-", 0) != 0)',
                 'if (root != "/tmp/nightcap-balance-classic-20261204")')
    harness=once(harness,'class BalanceClient : public Client {\npublic:',
                 'class BalanceClient : public Client {\nstd::vector<std::unique_ptr<EQ::ItemData>> fixture_items;\npublic:')
    harness=once(harness,'race = base_race = 1;\n\t\tdeity = 396;',
                 'race = base_race = build.value("race",1);\n\t\tdeity = build.value("deity",396);')
    hook='''
            if (item && build.contains("item_policy") && build["item_policy"].contains(std::to_string(id))) {
                auto copy=std::make_unique<EQ::ItemData>(*item->GetItem());
                const auto &changes=build["item_policy"][std::to_string(id)]["stats"];
                for(auto v=changes.begin();v!=changes.end();++v) {
                    const int amount=v.value();if(amount<0)throw std::runtime_error("Negative candidate stat");
                    if(v.key()=="hp")copy->HP=amount;
                    else if(v.key()=="mana")copy->Mana=amount;
                    else if(v.key()=="healamt")copy->HealAmt=amount;
                    else if(v.key()=="spelldmg")copy->SpellDmg=amount;
                    else if(v.key()=="heroic_str")copy->HeroicStr=amount;
                    else throw std::runtime_error("Unknown candidate item field");
                }
                item=std::make_unique<EQ::ItemInstance>(copy.get(),1);fixture_items.push_back(std::move(copy));
            }
'''
    harness=once(harness,'std::unique_ptr<EQ::ItemInstance> item(database.CreateItem(id));',
                 'std::unique_ptr<EQ::ItemInstance> item(database.CreateItem(id));'+hook)
    harness=once(harness,'if (input.contains("heroic_scaling_control")) {',
                 'json effective_rules=json::array(); for(const auto &rule:input.value("rules",json::array())) { std::string actual; const std::string name=rule[0],wanted=rule[1]; if(!RuleManager::Instance()->GetRule(name,actual) || (!wanted.empty() && actual!=wanted && !RuleManager::Instance()->SetRule(name,wanted))) throw std::runtime_error("Invalid fixture rule "+name); RuleManager::Instance()->GetRule(name,actual); effective_rules.push_back({{"name",name},{"persisted",wanted},{"effective",actual},{"empty_persisted_ignored_by_native_SetRule",wanted.empty()}}); }\n\t\tif (input.contains("heroic_scaling_control")) {')
    harness=once(harness,'std::ofstream output_file(argv[3]);','output["effective_rules"]=effective_rules;\n\t\tstd::ofstream output_file(argv[3]);')
    harness=once(harness,'if (build.contains("aa_stage")) { output["builds"].back()["aa_stage"] = build["aa_stage"]; }',
                 'for(int spell:{9,15,17,732}) if(c->GetSpellMinLevel(spell)<=c->GetLevel()) output["builds"].back()["cast_samples"].push_back({{"spell",spell},{"base_cast_ms",spells[spell].cast_time},{"effective_cast_ms",c->GetActSpellCasttime(spell,spells[spell].cast_time)}});\n\t\t\tif (build.contains("aa_stage")) { output["builds"].back()["aa_stage"] = build["aa_stage"]; }')
    # Explicit Palwar controller uses the same direct heal/stun policy as WPM,
    # with Monk buttons/Mend naturally absent from its native trained skills.
    harness=once(harness,'|| (policy == "wpm" && c->IsMulticlassMember(1) && c->IsMulticlassMember(3) && c->IsMulticlassMember(7));',
                 '|| ((policy == "wpm" || policy == "palwar") && c->IsMulticlassMember(1) && c->IsMulticlassMember(3) && (policy == "palwar" || c->IsMulticlassMember(7)));')
    (ROOT/'native_harness.cpp').write_text(harness)
    runtime=(ROOT/'runtime.in.cpp').read_text()
    old='(npc_id != 32040 && npc_id != 73057)'
    assert runtime.count(old)==2
    runtime=runtime.replace(old,'(npc_id != 32040 && npc_id != 73057 && npc_id != 72003 && npc_id != 76007 && npc_id != 71065)')
    runtime=once(runtime,'const bool wpm = combat_policy == "wpm";',
                 'const bool wpm = combat_policy == "wpm" || combat_policy == "palwar";')
    runtime=once(runtime,'const uint16 heal = c->GetSpellMinLevel(9) <= c->GetLevel() ? 9 : 15;',
                 'const uint16 heal = input.value("heal_spell", c->GetSpellMinLevel(9) <= c->GetLevel() ? 9 : 15);')
    runtime=once(runtime,'const uint16 spell = c->GetHPRatio() < 55 ? heal : nuke;',
                 'uint16 spell = c->GetHPRatio() < 55 ? heal : nuke;\n\t\t\t\tif(wpm && spell==nuke && (npc->GetSpecialAbility(SpecialAbility::StunImmunity) || npc->GetLevel()>55)) spell=0; // pure Stun216 is ineffective; do not waste casts')
    runtime=runtime.replace('"Autoattack and all six native Monk attack buttons; each button requested at most every250ms with its native timer ready; level-eligible healing below55% HP"',
                            '"Native class-appropriate attack buttons; frontal solo positioning; skip pure Stun216 on stun-immune or above-level55 targets; level-eligible healing below55% HP"')
    runtime=once(runtime,'if (c->GetSpellMinLevel(heal) > c->GetLevel()) { throw std::runtime_error("Encounter heal is not level eligible"); }',
                 'if (c->GetSpellMinLevel(heal) > c->GetLevel() || (nuke && c->GetSpellMinLevel(nuke)>c->GetLevel())) { throw std::runtime_error("Encounter heal/nuke is not level eligible"); }')
    start=runtime.index('\t\tbool eligible = false;',runtime.index('static json PrepareEncounter'))
    end=runtime.index('\n\t\tif (!eligible ||',start)
    runtime=runtime[:start]+'\t\tbool eligible = id>0 && id<65535 && IsValidSpell(id) && c->GetSpellMinLevel(id)<=c->GetLevel();'+runtime[end:]
    runtime=once(runtime,'for (auto skill : {EQ::skills::SkillFlyingKick,EQ::skills::SkillTigerClaw,EQ::skills::SkillRoundKick,\n\t\t\tEQ::skills::SkillEagleStrike,EQ::skills::SkillDragonPunch,EQ::skills::SkillKick}) {',
        '''std::vector<EQ::skills::SkillType> requested;
        if(c->IsMulticlassMember(Class::Monk)) requested={EQ::skills::SkillFlyingKick,EQ::skills::SkillTigerClaw,EQ::skills::SkillRoundKick,EQ::skills::SkillEagleStrike,EQ::skills::SkillDragonPunch,EQ::skills::SkillKick};
        else if(c->IsMulticlassMember(Class::Rogue)) requested={EQ::skills::SkillBackstab};
        else {auto *off=c->GetInv().GetItem(EQ::invslot::slotSecondary);requested={off&&off->GetItem()->ItemType==EQ::item::ItemTypeShield?EQ::skills::SkillBash:EQ::skills::SkillKick};}
        for (auto skill : requested) {''')
    runtime=once(runtime,'const uint32 combat_start = Timer::GetCurrentTime();',
                 '// Match deployed Cazic_Thule.lua EVENT_SPAWN, no other NPC tuning.\n\tif(npc_id==72003) npc->RemoveSpellFromNPCList(808);\n\tconst uint32 combat_start = Timer::GetCurrentTime();')
    runtime=once(runtime,'{"spell",spell},{"requested",damage},{"hp_before",before},{"hp_after",GetHP()},{"depth",depth}',
                 '{"spell",spell},{"skill",skill},{"tick",tick},{"requested",damage},{"hp_before",before},{"hp_after",GetHP()},{"depth",depth}')
    (ROOT/'native_runtime.cpp').write_text(runtime)
    layer['roots']=list(roots.values());vfs=ROOT/'vfs.json';vfs.write_text(json.dumps(layer))
    prior=json.loads((ROOT/'build-results.json').read_bytes()) if args.reuse_unchanged else {}
    if prior:assert prior['shipping_zone']==EXPECTED and prior['sources']['native_runtime.h']==b.pin(ROOT/'native_runtime.h')
    compiled={};reused=[]
    for name in ('main','client','native_harness','native_runtime'):
        flags=b.flags(b.obj_path/('client.cpp.o' if name=='client' else 'main.cpp.o'))
        flags=flags[:flags.index('-MD')];index=flags.index('-include-pch');del flags[index-1:index+3]
        src=b.source/'zone'/(name+'.cpp') if name in ('main','client') else ROOT/(name+'.cpp')
        output=ROOT/(name+'.o')
        if (prior and output.exists() and prior['sources'][name+'.cpp']==b.pin(ROOT/(name+'.cpp'))
                and prior['extra_objects'][name]==b.pin(output)):
            reused.append(name)
        else:b.command([*flags,'-ivfsoverlay',str(vfs),'-I'+str(b.source/'zone'),'-I'+str(ROOT),'-o',str(output),'-c',str(src)],ROOT/(name+'.log'))
        compiled[name]=str(output);print('Compiled '+name,flush=True)
    old_flags=b.flags
    def flags(target):
        result=old_flags(target)
        if target=='bin/zone':result[3:3]=[compiled['native_harness'],compiled['native_runtime'],
            '-Wl,--wrap=_ZNSt13random_device9_M_getvalEv,--wrap=gettimeofday,--wrap=time,--wrap=_ZN11WorldServer10SendPacketEP12ServerPacket']
        return result
    b.flags=flags;out=ROOT/'diagnostic';out.mkdir(exist_ok=True)
    linked=b.link(extra|{k:compiled[k] for k in ('main','client')},out)
    refusal=subprocess.run([str(out/'zone')],cwd='/tmp',capture_output=True)
    assert refusal.returncode==2
    report=dict(shipping_zone=EXPECTED,diagnostic_zone=b.pin(out/'zone'),link_inputs=linked,
                extra_objects={k:b.pin(v) for k,v in compiled.items()},
                sources={p.name:b.pin(p) for p in ROOT.iterdir() if p.suffix in ('.cpp','.h','.py')},
                scope='Current-source native encounter diagnostic; never deploy this executable',wrong_directory_refused=True,reused_unchanged=reused)
    (ROOT/'build-results.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS full native diagnostic',flush=True)

if __name__=='__main__':main()
