"""Rebuild the matched equipment and AA priorities on reviewed private inputs."""
from ladder import prioritize

# All other slots, including the five type 7 sockets, stay on shamansteady800.
SLOTS = {2: 204515, 7: 404517, 12: 4519, 13: 405740, 17: 4516, 18: 4520}
EXTRA = {'shaman':[171,1568],'druid':[356,1568],'mind':[172,1693],'magician':[412],'necro':[359,1622],'beast':[170,145,2176],'monk':[],'stab':[],'pal':[]}

def configure(role, encounter):
    if role == "pal":
        return
    if role == "necro":
        encounter.update(water=True, pet6=11, reagent6=13073)
    ids = [1535 if i == 488 else i for i in encounter["preparation"]["spell_ids"] if i != 174]
    encounter["preparation"]["spell_ids"] = ids[:6] + EXTRA[role] + ids[6:]


def optimize(ids, names, chain, needs):
    """Keep the existing pool. The native purchase gate still checks every rank."""
    core = (
        "Natural Durability", "Combat Stability", "Combat Agility", "Shield Block",
        "Shield Specialist", "Stalwart Endurance", "Healing Adept", "Healing Gift",
        "Mental Clarity", "Twinheal", "Spell Casting Mastery", "Sturdiness",
    )
    attacks = (
        "Flurry", "Ferocity", "Double Riposte", "Strikethrough", "Sinister Strikes",
        "Weapon Affinity", "Combat Fury", "Veteran's Wrath", "Tactical Mastery",
        "Enhanced Aggression", "Chaotic Stab", "Triple Backstab", "Seized Opportunity",
        "Technique of Master Wu", "Stunning Kick", "Eye Gouge", "Crippling Strike",
        "Critical Mend", "Speed of the Knight", "Physical Enhancement", "Fury of Magic",
        "Destructive Fury", "Critical Affliction", "Companion", "Gift of Mana", "Twinproc",
        "Twin Heal", "Finishing Blow",
    )
    utility = (
        "Mastery", "Packrat", "Innate Run Speed", "Metabolism", "Lung Capacity",
        "Foraging", "Origin", "Eyes Wide", "Salvage",
    )

    def score(i):
        name = names.get(i, "")
        for weight, group in [(0, core), (1, attacks), (3, utility)]:
            if any(fragment in name for fragment in group):
                return weight
        return 2

    return prioritize(sorted(ids, key=score), chain, needs)
