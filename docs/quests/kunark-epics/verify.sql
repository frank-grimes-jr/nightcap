-- Each count must be zero. These are read-only checks for the staged PEQ schema.
SELECT 'journal' AS check_name, 16-COUNT(*) AS missing FROM tasks
 WHERE id BETWEEN 9851 AND 9866 AND type=2 AND enabled=1 AND repeatable=0
 AND cash_reward=0 AND exp_reward=0 AND reward_points=0 AND reward_method=2
UNION ALL
SELECT 'objectives',18-COUNT(*) FROM task_activities
 WHERE taskid BETWEEN 9851 AND 9866 AND goalmethod=2 AND step=IF(taskid IN (9854,9865),1,0) AND req_activity_id=-1 AND optional=0 AND goalcount=1
 AND (activityid=0 OR (activityid=1 AND taskid IN (9854,9865)))
UNION ALL
SELECT 'rewards',20-COUNT(*) FROM items WHERE (id, classes) IN
 ((810908,1),(810909,1),(810910,1),(805532,2),(810099,4),(820487,8),(820488,8),
  (814383,16),(820490,32),(810652,64),(820542,128),(811057,256),(810651,512),
  (820544,1024),(814341,2048),(828034,4096),(810650,8192),(808495,16384),
  (808496,16384),(868299,32768))
UNION ALL
SELECT 'new profiles',6-COUNT(*) FROM items WHERE (id,damage,delay,hp,mana,healamt,spelldmg,procEffect,wornEffect,clickEffect) IN
 ((808495,18,22,120,0,20,20,2679,-1,-1),(808496,18,22,300,0,20,20,-1,-1,-1),
  (810909,19,24,120,0,20,20,-1,1934,-1),(810910,19,24,120,0,20,20,1935,-1,-1),
  (828034,27,30,0,240,0,40,-1,-1,1936),(868299,62,37,300,0,20,20,-1,4725,-1))
UNION ALL
SELECT 'public placements',3-COUNT(*) FROM spawn2 WHERE version=0 AND (id,zone,spawngroupid,min_expansion,max_expansion) IN
 ((9805140,'emeraldjungle',21623,1,2),(674,'permafrost',3908,1,-1),(6015,'cauldron',362,1,-1))
UNION ALL
SELECT 'scabbard recipes',3-COUNT(*) FROM tradeskill_recipe
 WHERE quest=0 AND replace_container=0 AND nofail=1 AND enabled=1
 AND (id=9834 OR (id IN (99051,99052) AND tradeskill=75 AND min_expansion=1))
UNION ALL
SELECT 'original combine',6-COUNT(*) FROM tradeskill_recipe_entries
 WHERE recipe_id=9834 AND (item_id,successcount,componentcount,iscontainer) IN
 ((20667,0,1,0),(20670,0,1,0),(20671,0,1,0),(20672,0,1,0),(10908,1,0,0),(17859,0,0,1))
UNION ALL
SELECT 'split and rejoin',8-COUNT(*) FROM tradeskill_recipe_entries
 WHERE (recipe_id,item_id,successcount,componentcount,iscontainer) IN
 ((99051,810908,0,1,0),(99051,810909,1,0,0),(99051,810910,1,0,0),(99051,17859,0,0,1),
  (99052,810908,1,0,0),(99052,810909,0,1,0),(99052,810910,0,1,0),(99052,17859,0,0,1));
