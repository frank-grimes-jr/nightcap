"""Accessible shell for the production-backed item finder."""
import html

CLASSES = ['Warrior','Cleric','Paladin','Ranger','Shadow Knight','Druid','Monk','Bard',
           'Rogue','Shaman','Necromancer','Wizard','Magician','Enchanter','Beastlord','Berserker']
SLOTS = [(0,'Charm'),(1,'Ear'),(2,'Head'),(3,'Face'),(5,'Neck'),(6,'Shoulders'),(7,'Arms'),
         (8,'Back'),(9,'Wrist'),(11,'Range'),(12,'Hands'),(13,'Primary'),(14,'Secondary'),
         (15,'Finger'),(17,'Chest'),(18,'Legs'),(19,'Feet'),(20,'Waist'),(21,'Power source'),(22,'Ammo')]


def render():
    classes = ''.join(f'<option value="{i+1}">{name}</option>'
                      for i, name in sorted(enumerate(CLASSES), key=lambda row: row[1]))
    slots = ''.join(f'<option value="{i}">{html.escape(name)}</option>'
                    for i, name in sorted(SLOTS, key=lambda row: row[1]))
    return f'''<div id="loot-finder" data-index="/loot-data/current/index.json">
<div class="loot-intro"><div id="loot-era"><p id="loot-freshness" role="status">Loading loot data…</p></div><a href="#how-to-use">How to read the rates</a></div>
<div id="loot-error" class="notice" role="alert" hidden><p></p><button type="button" id="loot-retry">Try again</button></div>
<section id="loot-search-panel" aria-label="Find loot">
<form id="loot-filters" autocomplete="off">
<div id="loot-source-limit" hidden><strong></strong> <button type="button" id="loot-all-sources">Show all sources</button></div>
<div class="loot-controls">
<label class="loot-search">Item name<input type="search" id="loot-query" maxlength="100" placeholder="Search by name or item ID"></label>
<label>Class<select id="loot-class"><option value="">Any class</option>{classes}</select></label>
<label>Item slot<select id="loot-slot"><option value="">Any slot</option>{slots}<option value="bag">Bags</option><option value="spell">Spells and tomes</option><option value="material">Other drops</option></select></label>
<label>Stat<select id="loot-stat"><option value="">Any stat</option></select></label>
<label>Quality<select id="loot-quality"><option value="">Any quality</option><option value="0">Normal</option><option value="1">Polished</option><option value="2">Exalted</option><option value="3">Ascended</option></select></label>
<label class="loot-zone">Zone<select id="loot-zone"><option value="">Any zone</option></select></label>
</div>
<div class="loot-options">
<details id="loot-more"><summary>More options<span id="loot-selection"></span></summary>
<div class="loot-controls">
<label>Second class<select id="loot-second"><option value="">None</option>{classes}</select></label>
<label>Third class<select id="loot-third"><option value="">None</option>{classes}</select></label>
<label>Class matching<select id="loot-match"><option value="any">Any held class</option><option value="all">All selected classes</option></select></label>
<label>Max required level<input type="number" id="loot-level" min="1" max="125" placeholder="Any level"></label>
</div><p id="loot-class-hint">Choose a class first. An item can match any held class or all selected classes.</p></details>
<button type="button" id="loot-reset">Reset filters</button>
</div></form>
<div class="loot-result-heading"><h2 id="loot-result-title" tabindex="-1">Results</h2>
<p id="loot-count" role="status"></p>
<label>Sort by <select id="loot-sort"><option value="">Name</option><option value="name">Name</option><option value="hp">Highest HP</option><option value="mana">Highest mana</option><option value="ac">Highest AC</option><option value="ratio">Damage / delay</option><option value="rate">Best drop chance</option></select></label></div>
<div id="loot-results" aria-busy="true"></div><div class="loot-pagination" hidden><button type="button" id="loot-prev">← Previous</button><span id="loot-page" aria-live="polite"></span><button type="button" id="loot-next">Next →</button></div>
</section><section id="loot-detail" aria-label="Item and drop locations" hidden><a id="loot-back" href="loot-finder.html">← Back to results</a><div id="loot-item"></div></section>
<noscript><p>The filters need JavaScript. Browse the <a href="items.html">Hunt equipment catalog</a> and <a href="dungeon-modes.html">dungeon rewards</a> without it.</p></noscript></div>'''
