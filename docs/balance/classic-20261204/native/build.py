"""Build current-source diagnostic in the isolated QA builder, never a game tree.

Copy this directory to /tmp/nightcap-balance-classic-20261204 and run Python there.
No database access, cache generation, or server lifecycle operations occur here.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path('/tmp/nightcap-balance-classic-20261204')
SHIPPING = Path('/tmp/item-attunement-after-ac-20261203-production/candidate')
EXPECTED = 'cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c'


def once(source, old, new):
    assert source.count(old) == 1, 'Diagnostic source anchor changed: ' + old[:100]
    return source.replace(old, new)


def main():
    assert Path(__file__).resolve().parent == ROOT
    spec = importlib.util.spec_from_file_location('shipping_builder', '/work/build.py')
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    manifest = json.loads((ROOT/'shipping-build.json').read_bytes())
    assert manifest['zone'] == EXPECTED and b.pin(SHIPPING/'zone') == EXPECTED
    for path, digest in manifest['link_inputs'].items():
        assert b.pin(path) == digest, 'Retained shipping input drift: ' + path
    b.stage = Path('/tmp/bag-sort-native-20261130/stage')
    inputs = json.loads((b.stage/'effective-inputs.json').read_bytes())
    # Map every zone translation unit to the exact shipping manifest, retaining
    # separately named archives. No latest-worktree overlay is inferred.
    extra = {}
    for path in manifest['link_inputs']:
        if path.endswith('.o'):
            name = Path(path).name.removesuffix('.cpp.o').removesuffix('.o')
            assert name in inputs['units'], name
            extra[name] = path
    baseline = ROOT/'reproduced'
    baseline.mkdir(exist_ok=True)
    reproduced = b.link(extra, baseline)
    assert reproduced == manifest['link_inputs'], 'Full shipping link input mismatch'
    assert b.pin(baseline/'zone') == EXPECTED, 'Shipping reproduction mismatch'
    print('PASS reproduced exact shipping '+EXPECTED, flush=True)

    layer = json.loads((SHIPPING/'vfs.json').read_bytes())
    roots = {r['name']: r for r in layer['roots']}

    def current(relative):
        path = str(b.source/relative)
        return Path(roots.get(path, {}).get('external-contents', path)).read_text()

    original_main = current('zone/main.cpp')
    original_client = current('zone/client.cpp')
    modified_main = original_main
    for old, new in {
        'int main(int argc, char **argv)\n{':
            'bool NightcapBalancePreflight(int, char **);\nint NightcapBalanceMain(int, char **);\n'
            'int main(int argc, char **argv)\n{\n\tif (!NightcapBalancePreflight(argc, argv)) return 2;',
        '\n\tQServ->CheckForConnectState();': '\n\t// Isolated diagnostic: QueryServ connection disabled.',
        '\tworldserver.Connect();': '\t// Isolated diagnostic: world connection disabled.',
        '\tif (!CheckForCompatibleQuestPlugins()) {': '\tif (false && !CheckForCompatibleQuestPlugins()) {',
        '\t\tZoneCLI::CommandHandler(argc, argv);\n\t}\n\n\tTimer InterserverTimer':
            '\t\treturn NightcapBalanceMain(argc, argv);\n\t}\n\n\tTimer InterserverTimer',
    }.items():
        modified_main = once(modified_main, old, new)
    boundary = original_client.index('Client::Client(EQStreamInterface *ieqs)')
    modified_client = once(original_client[:boundary], 'conn_state = NoPacketsReceived;',
                          'conn_state = ClientConnectFinished; // isolated diagnostic login completion') + original_client[boundary:]
    assert modified_client[modified_client.index('Client::Client(EQStreamInterface *ieqs)'):] == original_client[boundary:]
    header = current('zone/client.h')
    for declaration in ('int64 CalcHPRegen(bool bCombat = false);', 'int64 CalcManaRegen(bool bCombat = false);',
                        'void OPCombatAbility(const CombatAbility_Struct *ca_atk);'):
        header = once(header, declaration, 'public: '+declaration+' private:')
    for name, contents in [('main.cpp', modified_main), ('client.cpp', modified_client), ('client.h', header)]:
        path = ROOT/('diagnostic-'+name)
        path.write_text(contents)
        key = str(b.source/'zone'/name)
        roots[key] = {'type':'file', 'name':key, 'external-contents':str(path)}
    layer['roots'] = list(roots.values())
    vfs = ROOT/'diagnostic-vfs.json'
    vfs.write_text(json.dumps(layer))
    compiled = {}
    for name in ('main', 'client', 'probe'):
        if '--probe-only' in sys.argv and name!='probe':
            prior=json.loads((ROOT/'build-results.json').read_bytes())
            assert prior['shipping_zone']==EXPECTED,'Baseline changed: full diagnostic build required'
            for source_name in ('diagnostic-main.cpp','diagnostic-client.cpp','diagnostic-client.h'):
                assert b.pin(ROOT/source_name)==prior['sources'][source_name], 'Adapter source changed: full build required'
            obj=str(ROOT/(name+'.o'))
            assert b.pin(obj)==prior['diagnostic_inputs'][obj], 'Adapter object drift'
            compiled[name]=obj
            continue
        flags = b.flags(b.obj_path/('main.cpp.o' if name == 'probe' else name+'.cpp.o'))
        flags = flags[:flags.index('-MD')]
        index = flags.index('-include-pch')
        assert flags[index-1] == '-Xclang' and flags[index+1] == '-Xclang'
        del flags[index-1:index+3]
        output = ROOT/(name+'.o')
        source = ROOT/'probe.cpp' if name == 'probe' else b.source/'zone'/(name+'.cpp')
        b.command([*flags, '-ivfsoverlay', str(vfs), '-I'+str(b.source/'zone'),
                   '-o',str(output),'-c',str(source)], ROOT/(name+'.log'))
        compiled[name] = str(output)
        print('Compiled current-source diagnostic '+name, flush=True)
    original_flags = b.flags
    def diagnostic_flags(target):
        flags = original_flags(target)
        if target == 'bin/zone':
            flags[3:3] = [compiled['probe'], '-Wl,--wrap=_ZNSt13random_device9_M_getvalEv',
                          '-Wl,--wrap=gettimeofday', '-Wl,--wrap=time']
        return flags
    b.flags = diagnostic_flags
    variant = '--variant-melee' in sys.argv
    diagnostic = ROOT/('diagnostic-melee' if variant else 'diagnostic')
    diagnostic.mkdir(exist_ok=True)
    linked = b.link(extra | {k:v for k,v in compiled.items() if k != 'probe'}, diagnostic)
    # Wrong cwd/arguments must reject before native config/database startup.
    refusal = subprocess.run([str(diagnostic/'zone')], cwd='/tmp', capture_output=True)
    assert refusal.returncode == 2
    result = {'shipping_zone':EXPECTED,'reproduced_zone':b.pin(baseline/'zone'),
              'diagnostic_zone':b.pin(diagnostic/'zone'),'shipping_inputs':manifest['link_inputs'],
              'diagnostic_inputs':linked,'probe_object':b.pin(ROOT/'probe.o'),
              'sources':{name:b.pin(ROOT/name) for name in ('probe.cpp','build.py','diagnostic-main.cpp','diagnostic-client.cpp','diagnostic-client.h')},
              'wrong_directory_and_args_refused':True,'measurements':'pending fresh isolated content fixture',
              'scope':'Current main/client adapters only; no gameplay formula changes. Diagnostic binary must never be deployed.'}
    for name in ('melee_probe.inc','healing_controls.inc'):
        if (ROOT/name).exists():result['sources'][name]=b.pin(ROOT/name)
    (ROOT/('build-results-melee.json' if variant else 'build-results.json')).write_text(json.dumps(result,indent=2)+'\n')
    print('PASS diagnostic linked and pre-startup refusal check', flush=True)


if __name__ == '__main__':
    main()
