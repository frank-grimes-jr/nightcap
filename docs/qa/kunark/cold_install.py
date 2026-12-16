"""Cold, character-free Kunark QA only. Emits no shared activation SQL."""
import re

import combat
import continuity
import earned
import ladder
import pacing
import preflight
import progression
import saved_peak
import vambraces


def stages(host):
    if not re.fullmatch(r"[a-f0-9]{12}", host):
        raise ValueError("Unrecognized scratch hostname")
    yield "epics", preflight.read("epics")
    yield "hold", saved_peak.stage(host)
    for name in ("qa-gear", "qa-peak"):
        yield name, preflight.read(name)
    for module in (progression, earned, pacing, combat):
        yield module.__name__.split(".")[-1], module.migration()
    # Combat supplies both the upgraded starting stats and inactive focus IDs.
    yield "continuity", continuity.render(host, commit=True)
    yield "vambraces", vambraces.sql()
    yield "ladder", ladder.sql()
    yield "pair", saved_peak.stage(host, restore=True)


def rehearse(host, execute):
    """execute runs one batch in a fresh peq session on the same disposable DB."""
    for name, sql in stages(host):
        guard = f"""SET @kunark_qa_host='{host}';
DELIMITER //
BEGIN NOT ATOMIC
 IF @@hostname <> @kunark_qa_host OR DATABASE() <> 'peq'
 OR (SELECT COUNT(*) FROM login_world_servers)<>1
 OR (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1
 OR EXISTS(SELECT 1 FROM character_data) OR EXISTS(SELECT 1 FROM inventory)
 OR (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND
 ((rule_name='Expansion:CurrentExpansion' AND rule_value='1')
 OR (rule_name IN ('Character:MaxLevel','Character:MaxExpLevel') AND rule_value='60')))<>3
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cold private copy required'; END IF;
END//
DELIMITER ;
"""
        result = execute(guard + sql)
        counts = {"ladder": "323\t323", "vambraces": "4\t4"}
        if name in counts and result.strip() != counts[name]:
            raise ValueError(f"Discard incomplete scratch copy at {name}")
        yield name, result
