"""Stage AA Paths against the newer guide tree without overwriting its ongoing work."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil

link = '<a href="multiclass.html#aa-paths">AA Paths</a>'
guide = """<h2 id="aa-paths">AA Paths</h2>
<p>Choose <strong>Nightcap - Single Class</strong> on the server list. Use your existing Nightcap login and start a fresh character. Your original characters stay on Nightcap. Choose two classes for Alternate Advancement (AA). Your Specialization offers eight class AA lines. Your Affinity offers four. Train each line to its full available rank at normal cost. Your primary class determines access to shared AAs.</p>
<ol><li>Hail the Ancient Chronicler in the East Commonlands tunnel or Plane of Knowledge.</li>
<li>Choose two different classes other than your starting class.</li>
<li>Check the AA names and available ranks. Confirm both choices. Your starting class stays permanent.</li>
<li>Open Alternate Advancement to spend points. Use <code>#classes</code> to check your choices.</li></ol>
<p>Only your starting class gives you class spells, songs, skills, disciplines, equipment access and base resources. You can use abilities that an AA grants. The usual requirements still apply. An AA that improves an existing skill does not teach you that skill.</p>
<p>For example, a Warrior with Cleric Specialization and Rogue Affinity can train Exquisite Benediction to rank 8 and Dirty Fighting to rank 3. The Warrior cannot scribe Cleric heals or learn Backstab from those choices.</p>
<p>Inventory shows the full class first. S identifies your Specialization. A identifies your Affinity. Cairnwright can be your starting class but has no separate AA path.</p>
<p>To replace one path, leave combat and return to the Chronicler. Select the path, choose a replacement and confirm. You keep shared AAs. You lose ranks that no longer qualify and recover eligible points.</p>
<p>Choose Nightcap on the server list for normal multiclass characters.</p>"""


def stage(source, output):
    if output.exists() or output.is_relative_to(source):
        raise ValueError('Choose a new output directory outside the source wiki')
    shutil.copytree(source, output, ignore=shutil.ignore_patterns('dist', '__pycache__', '*.tar.gz', '.git'))
    def write(name, data):
        (output/'articles'/f'{name}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    def revise(name, *pairs, intro='', summary=None):
        data=json.loads((output/'articles'/f'{name}.json').read_bytes())
        for original, new in pairs:
            if data['body'].count(original) != 1:
                raise ValueError(f'Review {name} for source drift at {original}')
            data['body']=data['body'].replace(original,new)
        data['body']=intro+data['body']
        data['updated']='2026-12-26'
        if summary:
            data['summary']=summary
        write(name,data)
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
    import aa_paths
    catalog=aa_paths.catalog()
    from html import escape
    rows=[]
    for c in catalog['classes']:
        cells=[escape(c['name'])]
        for tier in ('specialization','affinity'):
            cells.append(', '.join(escape(p['name'])+' '+str(p[tier]) for p in c['lines'] if p[tier]))
        rows.append('<tr><th scope="row">'+cells[0]+'</th><td>'+cells[1]+'</td><td>'+cells[2]+'</td></tr>')
    chart=('<details class="guide-topic" id="path-ranks"><summary>AA paths by class</summary><div class="topic-body">'
           '<p>Numbers show the highest available rank. Normal prerequisites apply. Train Divine Stun twice before Hand of Disruption.</p>'
           '<table><thead><tr><th>Class</th><th>Specialization</th><th>Affinity</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div></details>')
    revise('multiclass', ('See Primary, Second, and Third', 'On the original Nightcap world, see Primary, Second, and Third'),
           intro=guide+chart,summary='Play three classes on Nightcap or choose Nightcap - Single Class for AA paths.')
    revise('index', ('Combine <strong>three classes</strong> on one character.', 'Play three full classes on Nightcap or one class with two AA paths on Nightcap - Single Class.'),
           ('Choose two extra classes.',f'Choose two extra classes on Nightcap or {link} on Nightcap - Single Class.'))
    revise('getting-started',('Choose two extra classes.',f'Choose two extra classes on Nightcap or {link} on Nightcap - Single Class.'))
    revise('features',('Choose two extra classes from level 1.</li>',f'Choose two extra classes from level 1.</li><li>{link} - Keep one full class. Choose two other classes for AAs only.</li>'))
    revise('commands', ('Show Primary, Second and Third classes.',f'Show your full classes or your starting class and both {link}.'))
    revise('equipment',intro=f'<p>With {link}, only your starting class counts for class restrictions on equipment.</p>')
    revise('build-lab',('<p>The calculator compares Classic level-50 builds.',f'<p>The calculator compares Classic level-50 builds with full classes. It does not model {link}.'))
    revise('recent-changes',intro=f'<h2 id="aa-paths">December 26, 2026 - AA Paths</h2><p>Select Nightcap - Single Class at login and choose {link} at the Ancient Chronicler.</p>')
    topics=output/'changes/topics.json'
    text=topics.read_text(encoding='utf8')
    marker='      ["Three classes", "multiclass#three-classes",'
    assert text.count(marker)==1
    text=text.replace(marker,'      ["AA Paths", "multiclass#aa-paths", "Your class determines which class AAs you can learn.", "Keep one full class and choose two other classes for AAs only. You can replace one path at the Ancient Chronicler."],\n'+marker)
    text=text.replace('Hail the Ancient Chronicler to choose two extra classes.', 'Hail the Ancient Chronicler for two extra classes on Nightcap or AA Paths on Nightcap - Single Class.')
    text=text.replace('Check all three classes in Inventory.', 'Check your full classes or AA paths in Inventory.')
    text=text.replace('Any of your classes can qualify you.', 'Any full class can qualify you. AA paths do not count.')
    topics.write_text(text,encoding='utf8')
    module=output/'changes/article.py'
    module.write_text(module.read_text(encoding='utf8').replace("DATE = '2026-12-25'", "DATE = '2026-12-26'"),encoding='utf8')
    spec=importlib.util.spec_from_file_location('comparisons',module)
    renderer=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    write('changes',renderer.article())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    stage(args.source.resolve(),args.output.resolve())
