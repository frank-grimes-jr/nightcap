-- Pause new purchases only. Read back the switch, leave all history in place.
UPDATE nightcap_treasure_config SET sales=0 WHERE id=1 AND revision=2026122601 AND sales=1;
