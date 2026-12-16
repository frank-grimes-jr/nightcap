"""Private Kunark roster and scoring utilities. Native AA checks remain authoritative."""
import check_matched
import ladder


def order(catalog, original):
    """Merge the held-class catalog with prior priorities, excluding consumables."""
    valid = [i for i in catalog if not i["grant_only"] and not i["charges"] and "Glyph" not in i["name"]]
    chain = {i["rank_id"]: i["next_rank_id"] for i in catalog}
    names = {i["rank_id"]: i["name"] for i in valid}
    first = {i["ability_id"]: i["rank_id"] for i in catalog if i["rank"] == 1}
    needs = {
        i["rank_id"]: [(first[p["ability_id"]], p["ranks"]) for p in i["prereqs"] if p["ability_id"] in first]
        for i in catalog
    }
    ids = list(dict.fromkeys([i for i in original if i in names] + list(names)))
    priority = (
        "Technique of Master Wu", "Ferocity", "Companion", "Elemental", "Warder", "Theft of Life",
        "Triple Backstab", "Chaotic Stab", "Seized Opportunity", "Quick Damage", "Twincast",
        "Critical Affliction", "Destructive Cascade", "Spell Casting Deftness", "Touch of the Divine",
        "Combat Stability", "Combat Agility", "Healing Adept", "Healing Gift", "Mental Clarity",
        "Shield Specialist", "Flurry", "Natural Durability", "Double Riposte", "Stalwart Endurance",
        "Combat Fury", "Spell Casting Mastery",
    )
    utility = ("Craft", "Fishing", "Forag", "Salvage", "Mastery", "Lung Capacity", "Packrat")

    def weight(i):
        if any(term in names[i] for term in priority):
            return 0
        return 2 if any(term in names[i] for term in utility) else 1

    return ladder.prioritize(sorted(ids, key=weight), chain, needs)


def summarize(rows, *, extended=()):
    for score in check_matched.summarize(rows, extended=extended):
        if score["boss"] == "all":
            group = [r for r in rows if r["plan"] == score["plan"]]

            def total(k):
                return sum(float(r[k]) for r in group)

            score.update(buttons=int(total("buttons")), skill_hits=int(total("skill_hits")),
                         physical_requests=int(total("melee_requests")),
                         heals=int(total("heal_cost")), light_cost=int(total("light_cost")),
                         light_casts=int(total("light_casts")), seconds_mean=round(total("seconds") / len(group), 1))
            yield score
