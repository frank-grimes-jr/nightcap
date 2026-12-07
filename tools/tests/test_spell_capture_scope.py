import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_spell_availability as capture
import capture_spell_acquisition_context as context


class CaptureScope(unittest.TestCase):
    def test_complete_spawn_groups_and_no_private_tables(self):
        statements = []
        with tempfile.TemporaryDirectory() as tmp, patch.object(capture, 'query',
                side_effect=lambda sql, env: statements.append(sql) or []):
            target = Path(tmp) / 'capture.json'
            capture.capture('local', target)
            result = json.loads(target.read_text())
            self.assertEqual(result['spawnentry_scope'], 'all_entries_in_merchant_groups')
            self.assertEqual(len(result['capture_tool_sha256']), 64)
            sql = next(s for s in statements if ' FROM spawnentry WHERE ' in s)
            self.assertIn('FROM spawnentry WHERE spawngroupID IN (SELECT spawngroupID FROM spawnentry', sql)
            for statement in statements:
                self.assertTrue(statement.startswith('SELECT '))
                self.assertNotIn('character_', statement)
                self.assertNotIn('account', statement)
            with self.assertRaises(AssertionError):
                capture.capture('local', target)

    def test_context_includes_actual_era_and_zone_rulesets(self):
        statements = []
        with tempfile.TemporaryDirectory() as tmp, patch.object(context, 'query',
                side_effect=lambda sql, env: statements.append(sql) or []):
            target = Path(tmp) / 'context.json'
            context.capture('local', target)
            self.assertTrue(any('Expansion:CurrentExpansion' in s for s in statements))
            self.assertTrue(any("'ruleset',ruleset" in s for s in statements))
            with self.assertRaises(ValueError):
                context.capture('local', target)


if __name__ == '__main__':
    unittest.main()
