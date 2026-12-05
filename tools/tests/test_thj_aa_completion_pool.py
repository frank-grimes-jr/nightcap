"""Offline acquisition, identity and combined combat checks for the THJ AA pool."""
from collections import Counter
import json
from pathlib import Path
import unittest

from aa_tbs_policy import compile_policy
from test_aa_availability import execute
from test_gameplay_policies import function
import thj_aa_completion_pool as pool


class THJPool(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before, cls.core, cls.catalog, cls.policy = pool.build()
        cls.archive = {r['id']: r for r in json.loads(pool.ARCHIVE.read_text())['abilities']}
        cls.rows = compile_policy(cls.catalog, cls.policy)
        cls.by_rank = {r['rank_id']: r for r in cls.rows}
        cls.abilities = {r['id']: r for r in cls.catalog['aa_ability']}

    def test_complete_archived_depth_and_stable_earned_identities(self):
        caps = Counter(r['ability_id'] for r in self.rows)
        for family in pool.CORE | pool.GLYPHS | pool.GRANTS:
            evidence = self.archive[family]
            self.assertEqual(caps[family], evidence['rank_count'], family)
            for rank in evidence['ranks']:
                if (family, rank['id']) == (6001, 7340):
                    self.assertEqual(self.by_rank[7861]['ordinal'], 12)
                    continue
                self.assertEqual((self.by_rank[rank['id']]['ability_id'], self.by_rank[rank['id']]['ordinal']),
                                 (family, rank['ordinal']))
        previous = json.loads((pool.RELEASE / 'policy-before.json').read_text())
        for r in compile_policy(self.before, previous):
            current = self.by_rank[r['rank_id']]
            self.assertEqual((current['ability_id'], current['ordinal'], current['level']),
                             (r['ability_id'], r['ordinal'], r['level']))

    def test_class_prerequisites_and_no_bazaar_replacement(self):
        # If each legal single class can follow its prerequisites, their unions
        # can too. Mastery of the Past has a separate native six-class waiver.
        for r in self.rows:
            for family, ordinal in r['prereqs'].items():
                if (r['ability_id'], family) == (341, 30):
                    mask = self.abilities[30]['classes'] | self.abilities[310]['classes'] | self.abilities[311]['classes']
                    self.assertEqual(r['classes'] & ~mask, 0)
                elif (r['ability_id'], family) != (150, 26):
                    self.assertEqual(r['classes'] & ~self.abilities[family]['classes'], 0)
        previous = {r['id']: r for r in self.before['aa_ability']}
        for family in (331, 2220):
            self.assertEqual(previous[family], self.abilities[family])
        self.assertEqual(self.abilities[3837]['classes'], 16512)
        self.assertNotIn(3833, {r['ability_id'] for r in self.rows})

    def test_acquisition_routes_and_prices(self):
        ranks = {r['id']: r for r in self.catalog['aa_ranks']}
        for family in pool.GLYPHS:
            a = self.abilities[family]
            self.assertEqual((a['charges'], a['grant_only']), (1, 0))
            self.assertGreater(ranks[a['first_rank_id']]['cost'], 0)
            self.assertEqual(ranks[a['first_rank_id']]['cost'], self.archive[family]['ranks'][0]['cost'])
        for family in pool.GRANTS:
            self.assertTrue(self.abilities[family]['grant_only'])
        for rank in self.archive[6002]['ranks'][3:]:
            self.assertEqual(ranks[rank['id']]['cost'], rank['cost'])
        effects = {(e['rank_id'], e['effect_id']): e for e in self.catalog['aa_rank_effects']}
        for rank in self.archive[516]['ranks']:
            self.assertEqual(effects[rank['id'], 142]['base1'], 30)
            self.assertEqual(effects[rank['id'], 134]['base1'], 75)
        self.assertEqual(ranks[7861]['spell'], ranks[7340]['spell'])
        for rank in self.archive[334]['ranks']:
            self.assertEqual(effects[rank['id'], 327]['base1'], rank['ordinal'])
        self.assertTrue(all(self.by_rank[r['id']]['level']==50 for r in self.archive[16001]['ranks']))

    def test_archive_aliases_and_class_additions(self):
        from audit_thj_aa_completion import report
        output, counts = report()
        self.assertEqual(sum(counts.values()), 566)
        self.assertEqual(counts['grant route unverified'], 13)
        self.assertEqual((pool.RELEASE / 'coverage.csv').read_text(encoding='utf8'), output)
        effects = {e['rank_id']: e for e in self.catalog['aa_rank_effects'] if e['effect_id'] in (169, 265)}
        for family in (30, 310, 311):
            rows = sorted((r for r in self.rows if r['ability_id'] == family), key=lambda r: r['ordinal'])
            self.assertEqual([(effects[r['rank_id']]['base1'],effects[r['rank_id']]['base2']) for r in rows],
                             [(n, -1) for n in (15, 40, 75, 146, 172, 198)])
        mastery = sorted((r for r in self.rows if r['ability_id'] == 150), key=lambda r: r['ordinal'])
        self.assertEqual([effects[r['rank_id']]['base1'] for r in mastery], [54,56,58,62,64,66])
        for f, mask in pool.CLASS_ADDITIONS.items():
            previous = next(a for a in self.before['aa_ability'] if a['id'] == f)
            self.assertEqual(self.abilities[f]['classes'], previous['classes'] | mask)

    def test_saved_artifacts(self):
        for path, expected in pool.outputs().items():
            raw = path.read_bytes()
            if path.suffix == '.gz':
                import gzip
                self.assertEqual(gzip.decompress(raw), gzip.decompress(expected))
            else:
                self.assertEqual(raw.replace(b'\r\n', b'\n'), expected)

    def test_native_execute_limits_across_level_and_target_combinations(self):
        fixture = Path(__file__).with_name('fixtures') / 'thj_aa_execute.cpp'
        execute(fixture.read_text())

    def test_native_multiclass_combat_fury_bonuses_and_database_masks(self):
        source = (pool.ROOT / 'server-mods/code/zone/bonuses.cpp').read_text(encoding='utf8')
        fixture = Path(__file__).with_name('fixtures') / 'thj_combat_fury.cpp'
        masks = '\n'.join(
            f'static_assert(CombatFuryVariants[{i}].family == {family} && '
            f'CombatFuryVariants[{i}].database_mask == {self.abilities[family]["classes"]}u);'
            for i, family in enumerate((30, 310, 311)))
        execute(fixture.read_text() + '\n' + masks + '\n' + function(source, 'void Mob::CalcAABonuses('))


if __name__ == '__main__':
    unittest.main()
