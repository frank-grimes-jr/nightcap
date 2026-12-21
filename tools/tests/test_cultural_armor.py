"""Explicit cultural armor outputs; no broad recipe or item heuristics."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cultural_armor import plan


def entry(id, item_id, **changes):
    row = dict(id=id, recipe_id=100, item_id=item_id, successcount=0,
               failcount=0, componentcount=0, salvagecount=0, iscontainer=0)
    row.update(changes)
    return row


def fixture():
    base = dict(id=1001, Name='Cultural Breastplate', itemclass=0, itemtype=10,
                slots=131072, bagslots=0, damage=0, delay=0, augtype=0,
                classes=1, races=4, deity=2)
    snapshot = dict(
        recipe=[dict(id=100, name='Cultural Breastplate', enabled=1, quest=0,
                     min_expansion=-1, max_expansion=-1, tradeskill=63,
                     trivial=200, skillneeded=0, nofail=0, replace_container=0,
                     must_learn=0, learned_by_item_id=0,
                     content_flags=None, content_flags_disabled=None)],
        entry=[entry(1, 1001, successcount=2),
               entry(2, 2001, componentcount=3, salvagecount=1),
               entry(3, 3001, failcount=1), entry(4, 31, iscontainer=1)],
        item=[base, dict(base, id=601001, Name='Cultural Breastplate (Ascended)')])
    catalog = [dict(recipe_id=100, entry_id=1, base_item_id=1001,
                    ascended_item_id=601001, name='Cultural Breastplate',
                    container_ids=[31])]
    return snapshot, catalog


class CulturalArmor(unittest.TestCase):
    def test_exact_output_mapping_preserves_materials_failures_tools_and_chances(self):
        snapshot, catalog = fixture()
        before = deepcopy((snapshot, catalog))
        changes = plan(snapshot, catalog)
        self.assertEqual([(r['entry_id'], r['recipe_id'], r['old'], r['new'])
                          for r in changes], [(1, 100, 1001, 601001)])
        self.assertEqual((snapshot, catalog), before)

    def test_unlisted_armor_is_not_selected_by_name_type_or_container(self):
        snapshot, catalog = fixture()
        self.assertEqual(plan(snapshot, []), [])
        snapshot['recipe'].append(dict(snapshot['recipe'][0], id=101))
        snapshot['entry'].extend([entry(10, 1001, recipe_id=101, successcount=1),
                                  entry(11, 31, recipe_id=101, iscontainer=1)])
        self.assertEqual([r['entry_id'] for r in plan(snapshot, catalog)], [1])

    def test_mapped_output_is_idempotent(self):
        snapshot, catalog = fixture()
        snapshot['entry'][0]['item_id'] = 601001
        self.assertEqual(plan(snapshot, catalog), [])

    def test_multiple_reviewed_recipes_can_share_one_finished_output(self):
        snapshot, catalog = fixture()
        snapshot['recipe'].append(dict(snapshot['recipe'][0], id=101))
        snapshot['entry'].extend([entry(10, 1001, recipe_id=101, successcount=1),
                                  entry(11, 31, recipe_id=101, iscontainer=1)])
        catalog.append(dict(catalog[0], recipe_id=101, entry_id=10))
        self.assertEqual({r['entry_id'] for r in plan(snapshot, catalog)}, {1, 10})

    def test_duplicate_catalog_or_snapshot_identity_is_rejected(self):
        for kind in ('catalog', 'recipe', 'entry', 'item'):
            snapshot, catalog = fixture()
            if kind == 'catalog':
                catalog.append(dict(catalog[0]))
            else:
                snapshot[kind].append(dict(snapshot[kind][0]))
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                plan(snapshot, catalog)

    def test_disabled_quest_or_out_of_era_recipes_are_rejected(self):
        for changes in [dict(enabled=0), dict(quest=1), dict(min_expansion=1),
                        dict(max_expansion=0)]:
            snapshot, catalog = fixture()
            snapshot['recipe'][0].update(changes)
            expansion = 1 if 'max_expansion' in changes else 0
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                plan(snapshot, catalog, expansion=expansion)

    def test_expansion_boundaries_are_inclusive(self):
        snapshot, catalog = fixture()
        snapshot['recipe'][0].update(min_expansion=0, max_expansion=0)
        self.assertEqual(len(plan(snapshot, catalog, expansion=0)), 1)

    def test_only_pure_success_rows_can_be_remapped(self):
        for changes in [dict(successcount=0), dict(failcount=1),
                        dict(componentcount=1), dict(salvagecount=1), dict(iscontainer=1)]:
            snapshot, catalog = fixture()
            snapshot['entry'][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                plan(snapshot, catalog)

    def test_missing_recipe_entry_base_or_target_is_rejected(self):
        for kind, index in [('recipe', 0), ('entry', 0), ('item', 0), ('item', 1)]:
            snapshot, catalog = fixture()
            snapshot[kind].pop(index)
            with self.subTest(kind=kind, index=index), self.assertRaises(ValueError):
                plan(snapshot, catalog)

    def test_catalog_identity_container_and_current_output_drift_are_rejected(self):
        for change in [dict(recipe_id=101), dict(entry_id=2), dict(base_item_id=1002),
                       dict(ascended_item_id=401001), dict(name='Other armor'),
                       dict(container_ids=[32])]:
            snapshot, catalog = fixture()
            catalog[0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                plan(snapshot, catalog)
        snapshot, catalog = fixture()
        snapshot['entry'][0]['item_id'] = 201001
        with self.assertRaises(ValueError):
            plan(snapshot, catalog)

    def test_target_name_and_wear_identity_must_match_base(self):
        for change in [dict(Name='Other (Ascended)'), dict(slots=4), dict(classes=2),
                       dict(races=8), dict(deity=4), dict(itemtype=0)]:
            snapshot, catalog = fixture()
            snapshot['item'][1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                plan(snapshot, catalog)

    def test_weapons_jewelry_bags_augments_and_nonwearables_are_rejected(self):
        invalid = [dict(itemclass=1), dict(itemtype=0), dict(damage=1),
                   dict(bagslots=4), dict(augtype=1), dict(slots=0)]
        invalid += [dict(slots=1 << bit) for bit in (1, 4, 11, 13, 14, 15, 16, 21)]
        invalid += [dict(slots=131072 | (1 << 13))]
        for change in invalid:
            snapshot, catalog = fixture()
            for item in snapshot['item']:
                item.update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                plan(snapshot, catalog)

    def test_cultural_gloves_remain_armor(self):
        snapshot, catalog = fixture()
        for item in snapshot['item']:
            item['slots'] = 1 << 12
        self.assertEqual(len(plan(snapshot, catalog)), 1)

    def test_output_used_as_component_anywhere_is_not_finished_armor(self):
        snapshot, catalog = fixture()
        snapshot['entry'].append(entry(20, 1001, recipe_id=999, componentcount=1))
        with self.assertRaises(ValueError):
            plan(snapshot, catalog)

    def test_unknown_content_flags_cannot_establish_current_recipe_availability(self):
        for field in ('content_flags', 'content_flags_disabled'):
            for value in ('requires_unobserved_flag', ['malformed'], 123):
                snapshot, catalog = fixture()
                snapshot['recipe'][0][field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    plan(snapshot, catalog)

    def test_empty_content_flags_are_supported(self):
        snapshot, catalog = fixture()
        snapshot['recipe'][0].update(content_flags='', content_flags_disabled='')
        self.assertEqual(len(plan(snapshot, catalog)), 1)

    def test_container_consuming_recipe_is_outside_reviewed_cultural_armor_scope(self):
        # Native Experiment deletes this container; autocombine rejects it.
        # None of the captured cultural recipe candidates has this behavior.
        snapshot, catalog = fixture()
        snapshot['recipe'][0]['replace_container'] = 1
        with self.assertRaises(ValueError):
            plan(snapshot, catalog)

    def test_duplicate_or_noninteger_catalog_containers_are_rejected(self):
        for container_ids in ([31, 31], [31.0], ['31'], [True]):
            snapshot, catalog = fixture()
            catalog[0]['container_ids'] = container_ids
            with self.subTest(container_ids=container_ids), self.assertRaises(ValueError):
                plan(snapshot, catalog)

    def test_negative_or_noninteger_wear_identity_masks_are_rejected(self):
        for field in ('classes', 'races', 'deity'):
            for value in (-1, 1.5, True):
                snapshot, catalog = fixture()
                for item in snapshot['item']:
                    item[field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    plan(snapshot, catalog)

    def test_required_validation_fields_fail_with_actionable_value_error(self):
        for section, field in [('recipe', 'enabled'), ('recipe', 'content_flags'),
                               ('recipe', 'content_flags_disabled'),
                               ('recipe', 'replace_container'), ('entry', 'componentcount'),
                               ('item', 'classes'), ('item', 'augtype')]:
            snapshot, catalog = fixture()
            del snapshot[section][0][field]
            with self.subTest(section=section, field=field), self.assertRaises(ValueError):
                plan(snapshot, catalog)


if __name__ == '__main__':
    unittest.main()
