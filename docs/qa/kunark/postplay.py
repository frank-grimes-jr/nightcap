"""Read-only private rehearsal proof. Digest state locally, never log player rows."""
from hashlib import sha256

QUERIES = {
    "progress": "select id,level,level2,exp,aa_points_spent,aa_points,aa_exp from character_data order by id",
    "book": "select id,slot_id,spell_id from character_spells order by id,slot_id",
    "aa": "select id,aa_id,aa_value,charges from character_alternate_abilities order by id,aa_id",
    "bag": "select * from inventory order by character_id,slot_id",
    "task": "select charid,taskid,completedtime,activityid from completed_tasks order by charid,taskid,activityid",
    "quest": "select * from character_activities order by charid,taskid,activityid",
    "faction": "select * from faction_values order by char_id,faction_id",
}


def capture(read):
    """Call only on quiescent scratch copies. Use the same batch client throughout."""
    result = {}
    for key, query in QUERIES.items():
        rows = read(query)
        result[key] = [len(rows.splitlines()), sha256(rows.encode()).hexdigest()]
    return result


def verify(before, after):
    if set(before) != set(QUERIES) or set(after) != set(QUERIES):
        raise ValueError("Incomplete recovery evidence")
    for required in ("progress", "aa", "book", "bag", "task"):
        if not before[required][0]:
            raise ValueError("Missing post-play data for " + required)
    drift = [k for k in QUERIES if before[k] != after[k]]
    if drift:
        raise ValueError("Post-play drift in " + ", ".join(drift))

# Storage with six physical augment columns in the private production-shaped copy.
_WORDS = ("one", "two", "three", "four", "five", "six")
STORES = {
    **{table: tuple("augment_" + word for word in _WORDS) for table in
       ("inventory", "sharedbank", "character_pet_armor", "nightcap_bazaar_items")},
    "guild_bank": tuple("augment_" + word + "_id" for word in _WORDS),
    "character_corpse_items": tuple(f"aug_{i}" for i in range(1, 7)),
    **{table: tuple(f"aug_slot_{i}" for i in range(1, 7)) for table in
       ("character_parcels", "character_parcels_containers", "trader")},
    "character_pet_inventory": (),
}
REWARDS = (808495, 808496, 810909, 810910, 828034, 868299, *range(963220, 963229))


def removal_risks(read):
    """Read-only diagnostic for this rehearsal. A clean result alone never permits removal."""
    lost = "select id from items where id not in (select id from rc25returned.items)"
    keys = sorted(int(key) for key in read(lost).splitlines())
    if keys != list(REWARDS):
        raise ValueError("Review added item IDs")
    hosts = ("select i.id from items i join rc25returned.items j using(id) "
             "where i.augslot3type=22 and j.augslot3type=0")
    socket_ids = sorted(int(k) for k in read(hosts).splitlines())
    if len(socket_ids) != 376:
        raise ValueError("Review changed sockets")
    ids = ",".join(map(str, keys))
    hosts = ",".join(map(str, socket_ids))
    result = {}
    for table, cols in STORES.items():
        terms = [f"{col} in ({ids})" for col in ("item_id", *cols)]
        if cols:
            terms.append(f"(item_id in ({hosts}) and {cols[2]}<>0)")
        count = int(read(f"select count(*) from {table} where " + " or ".join(terms)))
        if count:
            result[table] = count
    for table in ("character_tasks", "completed_tasks", "character_activities"):
        count = int(read(f"select count(*) from {table} where taskid between 9851 and 9866"))
        if count:
            result[table] = count
    return result
