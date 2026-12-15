"""Generate a scoped, reversible item classification correction for Kunark QA."""
import argparse

IDS = (4566, 204566, 404566, 604566)


def sql(rollback=False):
    source, target = (10, 11) if rollback else (11, 10)
    ids = ", ".join(map(str, IDS))
    expected = f"""id IN ({ids})
  AND name = CONCAT('Donal''s Vambraces of Mourning',
      CASE id WHEN 4566 THEN '' WHEN 204566 THEN ' (Polished)'
              WHEN 404566 THEN ' (Exalted)' ELSE ' (Ascended)' END)
  AND classes = 2 AND slots = 128 AND itemclass = 0 AND augtype = 0
  AND augslot1type = 7 AND augslot3type = 22
  AND clickeffect = 312 AND clicktype = 5 AND itemtype = {source}"""
    return f"""START TRANSACTION;
SELECT COUNT(*) INTO @matched_vambraces FROM items
WHERE {expected} FOR UPDATE;
UPDATE items SET itemtype = {target}
WHERE @matched_vambraces = 4 AND {expected};
SELECT @matched_vambraces, ROW_COUNT();
COMMIT;
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rollback", action="store_true")
    print(sql(parser.parse_args().rollback))
