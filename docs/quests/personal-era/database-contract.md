# The Road to Kunark database and dialogue contract

Candidate only. No live data or quest activation by these tools.

Task9840 is type2 (Quest), level50 minimum/no maximum, unlimited duration,
nonrepeatable and enabled. It has no item, XP, currency, point or faction reward.
Five required activities each have goalcount1, goalmethod0 and req_activity_id=-1:

| Activity | Step | Type | NPC match list | Zones | Zone version |
|---|---|---|---|---|---|
| 0 Nagafen | 0 | Kill2 | 32040 | 32 | -1 |
| 1 Vox | 0 | Kill2 | 73057 | 73 | -1 |
| 2 Yael | 0 | Kill2 | 39138 | 39 | -1 |
| 3 Either god | 0 | Kill2 | 76007\|72003 | 72;76;186 | -1 |
| 4 Chronicler | 1 | SpeakWith4 | 999220 | 22 | 0 |

Native task parsing uses `|` for NPC alternatives and `;` for zone alternatives.
The broad activity filters are not authorization: the paired native module must
enforce exact public spawn or committed personal Raid objective, alive/nearby/
level/non-GM recipients, and public-only Yael. Final Chronicler spawn is3266022,
group999220, public EC22/version0 on both read-only captures. Kill credit starts
after acceptance. Existing custom task progress and title counters are untouched.

The Chronicler's exact `progression` saylink offers the quest using the verified
Perl `Client::AssignTask(task_id,npc_entity_id,enforce_level_requirement)` binding.
It returns void; the plugin checks IsTaskActive afterward. Existing journal,
classes, popups and SSF branches remain. `server-mods/plugins/personal_era.pl`
uses the established native Database prepare/execute/fetch pattern with a bound
character ID. It reports completion only from persisted task9840/activityid=-1.
Lookup failures refuse the offer. It never inserts a credential, grants era access,
updates activities or uses in-memory completion as authority. Native final hail
owns failed-save retry; plugin tells the player to keep the quest and hail again.

`tools/personal_era_tasks.py` reads public task content, schemas and aggregate
reference counts only. Both targets show the reserved identity unused. It compiles
one task and five activity rows; no live apply operation exists. The SQL requires
InnoDB/no triggers, exact column count/type/key/nullability/ordinal metadata,
serializable transactions and exact binary beforeimages. Every inserted field
is explicit, so default drift cannot introduce a new reward. Schema additions
fail closed. Forward refuses an existing/partial task; replay is not automatic.

Forward and inverse both reject any task9840 row in character_tasks,
character_activities, character_enabledtasks, completed_tasks, tasksets, character_task_timers,
shared_tasks or completed_shared_tasks. Inverse cannot erase earned history,
active progress or timers. SQL only writes tasks/task_activities and never
restores player snapshots. Installation requires paired native support, a fresh
capture/full backup, closed runtime and exact afterimage verification; a task-only
hot reload is insufficient. No client download is required by this data change.

The retained public fixture includes schemas and zero reference counts, no player
rows. `rehearse_tasks.py` only targets the named network-none disposable container,
creates fresh UUID schemas and retains them. Its cases verify exact afterimages,
roundtrip, forward replay refusal, partial content, binary case drift, schema
drift and all eight reference guards before and after installation. An unrelated
task sentinel must survive each case. `test_dialogue.pl` exercises actual plugin
code with native API doubles; it does not establish native or visible Quest UI QA.

Current SQL packages/rehearsals are v3. Earlier task-sql-local.json and
task-sql-production.json retain historical v2 results, which omitted
character_enabledtasks and are not installation authority. Fresh v3 captures
include this eighth guard. task-reference-columns.tsv records the schema-only
reference inventory; the eight guard tables plus task_activities exhaust the
current local taskid/task_id columns. Child shared-task tables refer to their
parent run identities, whose direct task IDs are guarded.
