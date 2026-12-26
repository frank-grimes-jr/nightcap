"""Compare the shipped C++ tier check to an independent reference over every build and rank."""
import gzip
import json
from pathlib import Path
import os
import sys
import subprocess
import tempfile
import unittest
from test_gameplay_policies import ROOT, ZONE
sys.path.insert(0,str(ROOT/'tools'))
import aa_paths


class TierPolicy(unittest.TestCase):
    def test_outputs(self):
        data=aa_paths.catalog()
        for path,expected in aa_paths.render(data).items():
            self.assertEqual(path.read_text(encoding='utf8'),expected,path.name)

    def test_every_ordered_build(self):
        d=json.loads((ROOT/'config/aa-paths.json').read_bytes())
        cfg=json.loads((ROOT/'config/aa-policy.json').read_bytes())
        tables=json.loads(gzip.decompress((ROOT/cfg['catalog']).read_bytes()))
        rows=aa_paths.compile_policy(tables,cfg)
        lines=[]
        for c in d['classes']:
            for p in c['lines']:
                lines.append((p['family'],c['id'],int(p['affinity'])))
        self.assertEqual(len(lines),128)
        # DB masks use zero-based class bits. The server shifts by one.
        catalog=[(r['ability_id'],r['ordinal'],r['classes']) for r in rows]
        catalog.extend((r['ability_id'],r['ordinal'],131071) for r in cfg['native_ranks'])
        def array(rows):
            return ',\n'.join('{'+','.join(map(str,r))+'}' for r in rows)
        source=r'''
#include "aa_paths.h"
#include <cassert>
#include <cstdio>
struct Rank { int family, ordinal; unsigned classes; };
struct Rule { int family, source, minor; };
const Rank ranks[] = { RANKS };
const Rule rules[] = { RULES };
int main(){
    int builds=0, checks=0;
    for(int p=1;p<=17;p++)for(int a=1;a<=16;a++)for(int b=1;b<=16;b++){
        if (a==p || b==p || a==b) continue;
        ++builds;
        NightcapAAPaths::Pair paths{a,b}, standard{};
        int major=0,minor=0;
        for(auto r:ranks){
            const unsigned primary=1u<<(p-1), full=primary|(1u<<(a-1))|(1u<<(b-1));
            auto mask = r.classes<<1;
            bool expected=(r.classes&primary) || ((r.classes&65535)==65535);
            if(!expected) for(auto t:rules){
                if(t.family!=r.family) continue;
                if(a==t.source){expected=true;major+=(r.ordinal==1);}
                if(b==t.source && t.minor){expected=true;minor+=(r.ordinal==1);}
            }
            auto access=paths.Access(primary<<1,r.family,r.ordinal,mask);
            assert(bool(access&mask)==expected);
            assert(standard.Access(full<<1,r.family,r.ordinal,mask)==(full<<1));
            ++checks;
        }
        assert(major==8 && minor==4);
    }
    assert(builds==3600);
    std::printf("%d ordered builds / %d rank checks, including ordinary controls\n",builds,checks);
}
'''.replace('RANKS',array(catalog)).replace('RULES',array(lines))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/'test.cpp').write_text(source)
            if os.name=='nt':
                (path/'build.cmd').write_text('@echo off\ncall "C:/BuildTools/VC/Auxiliary/Build/vcvars64.bat" >nul || exit /b 1\n'
                                             f'cl /nologo /O2 /EHsc /std:c++17 /I"{ZONE}" test.cpp /Fe:test.exe\n')
                command=['cmd','/d','/c','build.cmd']
            else:
                command=['g++','-O2','-std=c++17','-I',str(ZONE),'test.cpp','-o','test.exe']
            subprocess.run(command,cwd=tmp,check=True)
            subprocess.run([str(path/'test.exe')],cwd=tmp,check=True)


if __name__=='__main__':
    unittest.main()
