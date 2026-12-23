"""Check the approved timings, six planar guards and isolated comparison set."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tools/balance')]
import ascended_clicks as clicks
import click_trials
import dungeon_catalog
from dungeon_contract import render_header
from item_stat_contracts import rounded_contract_item
import test_free_trade as native


class Clicks(unittest.TestCase):
    def test_compilers_reject_mismatched_era_and_cap(self):
        import chapterhouse_content
        import warhelm_content
        read = Path.read_text
        era = json.loads((ROOT/'era.json').read_bytes())
        for expansion, level in ((0, 50), (1, 60), (1, 50), (0, 60), (2, 60)):
            data = json.dumps(dict(era, expansion=expansion, max_level=level))
            with patch.object(Path, 'read_text', lambda p: data if p.name=='era.json' else read(p)):
                for module in (chapterhouse_content, warhelm_content):
                    if (expansion, level) in ((0, 50), (1, 60)):
                        self.assertEqual(module.access_policy()['min_level'], 50)
                    else:
                        self.assertRaises(AssertionError, module.access_policy)

    def test_only_reviewed_timings(self):
        rows = clicks.changes()
        approved = ''.join(f"{k}:{r['old_ms']}:{r['new_ms']}\n" for k, r in rows.items())
        self.assertEqual(hashlib.sha256(approved.encode()).hexdigest(),
                         '6d0698bd621939af106f682d74a745988a103961bffe94d113748cb49bc3d31e')
        self.assertEqual(clicks.SQL.read_text(encoding='utf8'), clicks.render())
        self.assertEqual(sum(not r['new_ms'] for r in rows.values()), 7)
        with (click_trials.DATA/'trials.csv').open(encoding='utf8') as f:
            trials = {int(r['id']) for r in csv.DictReader(f)}
        self.assertEqual(len(trials), 33)
        self.assertTrue(trials.isdisjoint(rows))
        self.assertIn(960405, trials)

    def test_reproduce_trials(self):
        with (click_trials.DATA/'results.csv').open(encoding='utf8') as f:
            saved = list(csv.DictReader(f))
        actual = [{k:str(v) for k,v in r.items()} for r in click_trials.run()]
        self.assertEqual(len(actual), 132)
        self.assertEqual(actual, saved)
        self.assertEqual(len({r['id'] for r in actual}), 33)
        base = {r['id']:r for r in actual if r['level']=='60' and r['haste_pct']=='0'}
        self.assertEqual([sum(r['recommend_ms']==r[label+'_ms'] for r in base.values())
                          for label in ('trial','old')], [5,14])
        for r in base.values():
            for label in ('old','trial','recommend'):
                chances = [float(r[label+'_'+k]) for k in
                           ('move_8s_pct','move_and_melee_pct','move_18s_pct','melee_pct')]
                self.assertEqual(chances, sorted(chances))
                self.assertLessEqual(chances[-1],100)
                self.assertGreaterEqual(chances[0],0)
                self.assertEqual(base['828034'][label+'_uses_800'],'1')
                self.assertEqual(base['960405'][label+'_uses_800'],'1')

    def test_preserve_other_dungeon_fields(self):
        before = dungeon_catalog.socket_rewards()
        after = dungeon_catalog.items()
        for row in before:
            ms = {960399: 0, 960413: 3000}.get(row['id'])
            if ms is not None:
                row['values'].update(casttime=ms, casttime_=ms)
            if row['id'] == 960399:
                row['values'].update(clickeffect=44406, clickname='Indomitable Will')
        self.assertEqual(before, after)
        self.assertEqual(after, json.loads((ROOT/'docs/dungeons/catalog.json').read_bytes())['items'])
        with self.assertRaises(ValueError):
            clicks.apply_planar(after)

    def test_native_cache(self):
        # Compile the current shipped predicates and predecessor predicates against
        # the real ItemData declaration. Only platform typedefs and socket count are stubbed.
        header = (native.CODE/'common/item_data.h').read_text(encoding='utf8')
        shipped = (native.CODE/'common/dungeon_contract.h').read_text(encoding='utf8')
        src = ['''#define _CRT_SECURE_NO_WARNINGS
#include <cstdint>
#include <cstring>
#include <cassert>
using int8=int8_t; using int16=int16_t; using int32=int32_t;
using uint8=uint8_t; using uint16=uint16_t; using uint32=uint32_t;
namespace EQ { namespace invaug { constexpr int SOCKET_COUNT=6; } }
''', header[header.index('namespace EQ'):]]
        ids = {960398,960399,960404,960405,960412,960413}
        calls = ['int main(){']
        for old in (True,False):
            data = dungeon_catalog.socket_rewards() if old else dungeon_catalog.items()
            selected = [dict(values=rounded_contract_item(r['values'])) for r in data if r['id'] in ids]
            self.assertEqual(len(selected),6)
            cases = [s for s in render_header([],[],selected).splitlines() if s.startswith('case ')]
            if not old:
                for line in cases:
                    self.assertIn(line, shipped)
            fn = 'old_guard' if old else 'current_guard'
            src += ['bool '+fn+'(const EQ::ItemData &i){switch(i.ID){', *cases, 'default:return false;}}']
            for case in cases:
                k = int(case.split()[1][:-1])
                calls.append('{ EQ::ItemData i{}; i.ID='+str(k)+';')
                for expr in case.split('return ')[1].rstrip(';').split(' && '):
                    if expr.startswith('std::strcmp'):
                        calls.append(expr.replace('std::strcmp','std::strcpy').removesuffix('==0')+';')
                    else:
                        self.assertRegex(expr, r'^i\.[\w.\[\]]+==-?\d+(\.\d+)?$')
                        calls.append(expr.replace('==','=')+';')
                calls.append(f'assert({fn}(i));')
                if k in clicks.PLANAR:
                    calls.append('assert(old_guard(i)!=current_guard(i));')
                else:
                    calls.append('assert(old_guard(i) && current_guard(i));')
                calls.append(f'++i.CastTime_; assert(!{fn}(i)); --i.CastTime_;')
                calls.append(f'++i.CastTime; assert(!{fn}(i)); --i.CastTime;')
                calls.append(f'++i.RecastType; assert(!{fn}(i)); }}')
        native.FreeTradeTests.compile_run(self, '\n'.join(src+calls+['}']))
