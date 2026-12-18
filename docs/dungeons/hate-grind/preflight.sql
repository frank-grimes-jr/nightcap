-- Read-only. Expect 223 baseline points, 4 objectives, 1 final boss,
-- 0 collisions, 1 eligible entry, 1 quest pool row and no overrides.
START TRANSACTION READ ONLY;
SELECT COUNT(*) AS points, SUM(boss_id>0) AS bosses, SUM(is_final) AS finals,
       MIN(SQRT(POW(x+300,2)+POW(y+645,2))) AS nearest
FROM nightcap_dungeon_spawns WHERE zone_id=186;
SELECT COUNT(*) AS collisions FROM nightcap_dungeon_spawns
WHERE zone_id=186 AND (spawn_id=9458862 OR group_id=48315 OR npc_id=186150);
SELECT COUNT(*) AS collisions FROM spawn2 WHERE id=9458862;
SELECT COUNT(*) AS overrides_found FROM spawn2_disabled WHERE spawn2_id=9458862;
SELECT s.id, s.zone, s.version, s.respawntime, s.variance, e.*, n.level,
       n.hp, n.mindmg, n.maxdmg, n.aggroradius, n.loottable_id
FROM spawnentry e JOIN spawn2 s ON s.spawngroupID=e.spawngroupID
JOIN npc_types n ON n.id=e.npcID WHERE e.spawngroupID=48315;
SELECT l.loottable_id,l.probability,l.multiplier,l.droplimit,l.mindrop,d.*
FROM loottable_entries l JOIN lootdrop_entries d ON d.lootdrop_id=l.lootdrop_id
WHERE l.loottable_id=2681 AND l.lootdrop_id=5041;
ROLLBACK;
