-- After paired release checks only. Require exactly one changed row.
UPDATE nightcap_treasure_config SET sales=1
WHERE id=1 AND revision=2026122601 AND sales=0
 AND EXISTS (SELECT 1 FROM npc_types n JOIN spawnentry e ON e.npcID=n.id
   JOIN spawn2 s ON s.spawngroupID=e.spawngroupID
   WHERE n.id=999840 AND BINARY n.name='Tessa_Farcoin' AND n.merchant_id=0 AND n.isquest=1
   AND s.id=999840 AND s.zone='ecommons' AND s.version=0 AND s.x=-82 AND s.y=-1788)
 AND (SELECT COUNT(*) FROM npc_types WHERE loottable_id=0 AND skip_global_loot=1 AND exp_mod=0 AND npc_faction_id=0
   AND ((id=999850 AND name='a_dustbound_sentinel' AND level=25)
   OR (id=999851 AND name='a_gilded_warden' AND level=45)
   OR (id=999852 AND name='a_royal_vaultbreaker' AND level=55)))=3
 AND NOT EXISTS (SELECT 1 FROM spawnentry WHERE npcID BETWEEN 999850 AND 999852)
 AND NOT EXISTS (SELECT 1 FROM zone_state_spawns WHERE npc_id BETWEEN 999850 AND 999852)
 AND EXISTS (SELECT 1 FROM items WHERE id=900000 AND BINARY name='Essence of Ascension')
 AND (SELECT COUNT(*) FROM items WHERE id IN (10031,10032,10034,10035,10036,10037,10053,16507,22503))=9
 AND (SELECT COUNT(*) FROM items WHERE slots<>0 AND maxcharges=0 AND norent<>0
   AND id IN (1401,1409,1412,2468,10141,10165,1360,1365,2406,4407,5500,10151,5161,7222,9027,11974,14714,14722))=18
 AND (SELECT COUNT(*) FROM items WHERE itemtype=54 AND augtype=64 AND (
   (reqlevel=15 AND (id BETWEEN 186408 AND 186415 OR id BETWEEN 386408 AND 386415)) OR
   (reqlevel=45 AND (id BETWEEN 386424 AND 386431 OR id BETWEEN 586424 AND 586431)) OR
   (reqlevel=55 AND (id BETWEEN 386432 AND 386439 OR id BETWEEN 586432 AND 586439))))=48
 AND EXISTS (SELECT 1 FROM nightcap_ornament_design d JOIN items i ON i.id=d.id
   WHERE d.active=1 AND i.id BETWEEN 1000000 AND 1048575 AND i.itemtype=54
   AND i.augtype IN (524288,1048576) AND BINARY i.lore='Nightcap appearance ornament');
