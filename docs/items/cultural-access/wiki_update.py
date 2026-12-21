"""Apply the reviewed article updates to a copy of the current wiki and the Git mirror."""
import json
import sys
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec

here=Path(__file__).resolve().parent
root=here.parents[2]
read=lambda f:json.loads(f.read_bytes())
def write(f,data):
    f.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


def guide():
    p=read(here/'plan.json')
    names={int(k):v for k,v in p['names'].items()}
    names.update({10479:'Teir`Dal Smithy Hammer',10449:'Enchanted Lrg. Brick of Adamantite',
        10489:'Smithy Hammer',10466:'Large Brick of Medium Quality Ore',10467:'Small Brick of Medium Quality Ore',
        10434:'Enchanted Lrg. Brick of Brellium',10477:'Dwarven Smithy Hammer',10455:'Enchanted Lrg. Brick of Mithril',
        10478:'Elven Smithy Hammer',10440:'Large Brick of Enchanted Ore',6027:'Forging Hammer',10459:'Large Brick of Skyiron',
        10426:'High Quality Metal Rings',10427:'Medium Quality Metal Rings',10482:'High Quality Folded Sheet Metal',
        10463:'Medium Quality Folded Sheet Metal',12073:'Steel Boning',10457:'Skyiron Scales'})
    places={17:'Regular forge',31:'Northern Felwithe',32:'Neriak 3rd Gate',33:'Oggok',34:'South Kaladim',38:'East Cabilis',
            39:'West Freeport',40:'South Qeynos'}
    parts=[]
    for r in p['recipes'][:-1]:
        subset=[v for v in p['entries'] if v[1]==r[0]]
        out,=[v[2] for v in subset if v[3] and not v[5]]
        ingredients=[names[v[2]] for v in subset if v[5] and v[2] not in (22519,23542)]
        forge=' or '.join(places[v[2]] for v in subset if v[7])
        parts.append('<tr><td>'+names[out]+'</td><td>'+forge+'</td><td>'+', '.join(ingredients)+'</td><td>'+str(r[4])+'</td></tr>')
    assert len(parts)==13
    return """<h3 id="kunark-smithing">Kunark cultural supplies</h3>
<p>Collect Sarnak Blood from sarnaks such as the zealots in Burning Woods. Search for the material name with <strong>(Kunark)</strong> in the smithing window. These alternate recipes work without velium. Use the usual final armor recipe once you have the supplies.</p>
<p><strong>Worn Erudite Sewing Kit.</strong> At an Erudite forge in Paineel or Erudin, combine one each of Sarnak Blood, Needle Mold, Thimble Mold, Water Flask and High Quality Metal Bits. Smithing trivial is 162. Combine two Terrorantula Silks in the kit for a Terrorantula Swatch. Combine that swatch with Celestial Temper in the kit for Infused Terrorantula Silk.</p>
<p><strong>Infused metals.</strong> For each row below, use one Sarnak Blood and one Celestial Temper plus one of each listed ingredient in the indicated forge. Use the cultural forge in each named city. You keep your hammer on success or failure.</p>
<table><thead><tr><th>Result</th><th>Forge</th><th>Additional ingredients</th><th>Trivial</th></tr></thead><tbody>"""+''.join(parts)+"""</tbody></table>
<p>A Luminant Heraldic Girdle needs two Infused High Quality Rings. Make the rings twice, then use them with the usual girdle materials.</p>"""


def update(wiki):
    link='<a href="tradeskills.html#kunark-smithing">Kunark cultural supplies</a>'
    changes={'tradeskills':guide(),
        'index':'<p>Find the forges and ingredients for '+link+'.</p>',
        'equipment':'<p>Ascended Mastercrafted cultural chests have a Type 22 trophy socket beside their Type 7 and Type 21 sockets. See '+link+'.</p>',
        'features':'<p>Use Sarnak Blood for '+link+', including a Worn Erudite Sewing Kit and infused metals.</p>',
        'recent-changes':'<h2 id="kunark-cultural-access">December 21, 2026 · Cultural crafting in Kunark</h2><p>Fourteen smithing recipes open paths to 477 cultural pieces. The 41 Ascended Mastercrafted chests can carry a trophy. See '+link+'.</p>'}
    for slug,content in changes.items():
        f=wiki/'articles'/(slug+'.json')
        obj=read(f)
        if slug=='tradeskills' and '<h3 id="kunark-smithing">' in obj['body']:
            b=obj['body']
            start=b.index('<h3 id="kunark-smithing">')
            end=b.index('<h3 id="kunark-cultural">',start)
            write(f,dict(obj,body=b[:start]+content+b[end:]))
            continue
        if content in obj['body']:continue
        body=obj['body']
        if slug=='tradeskills':
            body=body.replace('They compete with early raid gear.','Compare each piece with your raid drops, including their effects.')
            marker='<h3 id="kunark-cultural">'
            body=body.replace('At level 60 with Kunark unlocked, socket a trophy',
                'All 41 Ascended Mastercrafted cultural chests, including existing copies, have a third socket for one Type 22 trophy. Basic and Imbued chests keep their existing sockets. At level 60 with Kunark unlocked, socket a trophy')
        else:
            marker='<p>Smiths and tailors' if slug=='features' else None
        pos=body.index(marker) if marker else 0
        obj['body']=body[:pos]+content+body[pos:]
        obj['sources'].append('docs/items/cultural-access/README.md')
        obj['keywords']+=['Sarnak Blood','Worn Erudite Sewing Kit','Kunark cultural supplies']
        obj.update(reviewed_at='2026-12-21',updated='2026-12-21')
        write(f,obj)
    f=wiki/'changes/topics.json'
    text=f.read_text(encoding='utf-8')
    old='Peak trophies and Dragonstones upgrade Mastercrafted pieces.'
    new='Use Sarnak Blood for cultural supplies. Mastercrafted chests accept a trophy, and Peak trophies unlock bonuses with Prismatic Dragonstones.'
    assert old in text or new in text
    f.write_bytes(text.replace(old,new).encode())
    spec=spec_from_file_location('article',wiki/'changes/article.py')
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    write(wiki/'articles/changes.json',module.article())


if __name__=='__main__':
    for name in sys.argv[1:]:update(Path(name))
