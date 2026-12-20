-- Export this read-only query as headerless TSV for verify_rolls.py.
-- December 20. Expansion 1, loot multiplier 4. No content flags in these pools.
SET SESSION max_statement_time=12;
START TRANSACTION READ ONLY;
SELECT n.id,n.loottable_id,l.lootdrop_id,l.droplimit,l.mindrop,l.probability,d.item_id,d.chance,d.multiplier
FROM npc_types n JOIN loottable t ON n.loottable_id=t.id
JOIN loottable_entries l ON l.loottable_id=t.id
JOIN lootdrop p ON p.id=l.lootdrop_id
JOIN lootdrop_entries d ON d.lootdrop_id=p.id
JOIN items i ON i.id=d.item_id
WHERE n.id IN (32040,73057,86014,91090,91093,39205)
AND (d.npc_min_level=0 OR d.npc_min_level<=n.level) AND (d.npc_max_level=0 OR d.npc_max_level>=n.level)
AND t.min_expansion<=1 AND (t.max_expansion=-1 OR t.max_expansion>=1)
AND p.min_expansion<=1 AND (p.max_expansion=-1 OR p.max_expansion>=1)
AND d.min_expansion<=1 AND (d.max_expansion=-1 OR d.max_expansion>=1)
ORDER BY n.id,l.lootdrop_id,d.item_id;
ROLLBACK;
