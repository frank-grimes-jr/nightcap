import copy
import unittest
import aa_baseline as pins
import aa_catalog as catalog


class CatalogTests(unittest.TestCase):
    def fake(self, mutation=None):
        calls = []
        def sql(query):
            calls.append(query)
            if query.startswith('SELECT table_name'):
                return '\n'.join(t + '\tInnoDB' for t in catalog.TABLES)
            if query.startswith('SHOW FULL'):
                return 'id\tint(11)\tNULL\tNO\tPRI\tNULL\t\tselect\t\nvalue\ttext\tutf8mb4_bin\tYES\t\tNULL\t\tselect\t'
            if query.startswith('SHOW CREATE'):
                return query + ' ENGINE=InnoDB'
            self.assertIn('START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;', query)
            self.assertTrue(query.endswith('ROLLBACK;'))
            self.assertNotIn('character_', query)
            lines = [t + '\t' + 'a'*64 for t in catalog.TABLES]
            if mutation:
                lines = mutation(lines)
            return '\n'.join(lines)
        return sql, calls

    def test_complete_public_catalog(self):
        sql, calls = self.fake()
        result = catalog.capture(sql)
        self.assertEqual(set(result), set(catalog.TABLES))
        self.assertTrue(all(x['row_count'] == 1 for x in result.values()))
        self.assertEqual(catalog.verify(sql, result), result)
        self.assertEqual(sum('START TRANSACTION' in q for q in calls), 2)

    def test_duplicate_rows_preserved(self):
        sql, _ = self.fake(lambda rows: [rows[0]] + rows)
        self.assertEqual(catalog.capture(sql)['aa_ability']['row_count'], 2)

    def test_drift_rejected(self):
        sql, _ = self.fake()
        expected = catalog.capture(sql)
        expected['aa_ranks']['rows_sha256'] = '0'*64
        with self.assertRaisesRegex(AssertionError, 'drift'):
            catalog.verify(sql, expected)

    def test_owner_or_malformed_stream_rejected(self):
        for bad in ('character_alternate_abilities\t' + 'a'*64, 'aa_ranks\tbad'):
            sql, _ = self.fake(lambda rows: rows + [bad])
            with self.assertRaises(AssertionError):
                catalog.capture(sql)

    def test_missing_table_rejected(self):
        sql, _ = self.fake(lambda rows: rows[:-1])
        with self.assertRaisesRegex(AssertionError, 'empty'):
            catalog.capture(sql)


class PinTests(unittest.TestCase):
    def baseline(self):
        return dict(image=pins.IMAGE, restarts=0, binaries=copy.deepcopy(pins.BINARIES),
                    cache=copy.deepcopy(pins.CACHE), runtime=copy.deepcopy(pins.RUNTIME),
                    publication={'channels':{'channel.json':pins.CHANNEL}})

    def test_current_pins_and_old_baseline_rejected(self):
        baseline = self.baseline()
        pins.validate(baseline)
        for section, key in (('binaries','world'), ('binaries','zone'), ('binaries','shared_memory'),
                             ('cache','items'), ('cache','spells'), ('runtime','plugins/multiclass.pl')):
            value = copy.deepcopy(baseline); value[section][key] = '0'*64
            with self.assertRaises(AssertionError): pins.validate(value)
        baseline['publication']['channels']['channel.json'] = '0'*64
        with self.assertRaises(AssertionError): pins.validate(baseline)

    def test_provenance_distinguishes_sources(self):
        proof = pins.provenance('f'*40)
        self.assertEqual(proof['rounding_delta_source'], pins.DELTA_SOURCE)
        self.assertEqual(proof['baseline_source'], pins.BASELINE_SOURCE)
        self.assertEqual(proof['packaging_source'], 'f'*40)
        with self.assertRaises(AssertionError): pins.provenance('HEAD')


if __name__ == '__main__': unittest.main()
