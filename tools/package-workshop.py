"""Check the standalone site, then assemble a reproducible workshop ZIP."""
import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from html.parser import HTMLParser
from urllib.parse import urlsplit

docs=Path('docs')
assets=['index.html','case.html','case.pdf','present.js','present.css','journey-art.js','flow-map.js','story.js','story.css','swimlanes-data.js','swimlanes.js','swimlanes.css','swimlanes.png','swimlanes.pdf','explorer.html','journey.html','journey-data.js','journey.pdf','journey.png',
        'flow.html','flow.pdf','flow.png','guide.pdf','development-pipeline.png',
        'qa-pipeline.png','pilot-template.md','staff-workshop.md','review.md']
if (docs/'lab.py').exists():
    assets.extend(['lab.py','workshop-data.json'])
def check(value,message):
    if not value:
        raise ValueError(message)
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k not in ('href','src') or not v or v.startswith(('#','https://')):continue
            check(urlsplit(v).path in assets+['workshop.zip'], 'Missing resource '+v)
for name in assets:
    path=docs/name
    check(path.is_file() and path.stat().st_size>0,name)
    check(not path.is_symlink(), name+' may not be a symlink')
    if name.endswith('.html'):
        Links().feed(path.read_text('utf8'))
s=(docs/'journey-data.js').read_text('utf8').strip()
check(s.startswith('window.journey = ') and s.endswith(';'),'Incorrect journey data format')
data=json.loads(s.split(' = ',1)[1][:-1])
check(len(data['stages'])==6 and len(data['labs'])>=3 and len(data['history'])>=6,'Incomplete story')
for row in data['stages']:
    check(all(row.get(f) for f in ('title','question','problem','change','keep','proof','source','deep','owner')),'Incomplete stage')
    check(row['url'].startswith('https://github.com/'),'Expected a public reference')
    view,index=map(int,row['deep'].split(','))
    check(0<=view<8 and 0<=index<[6,7,8,1,5,5,9,1][view],'Broken explorer route')
for row in data['history']:
    check(len(row)==5 and row[3] in range(6) and row[-1].startswith('https://github.com/'),'Incomplete milestone')
for row in data['labs']:
    check(len(row)==7 and all(row) and row[-1].startswith('https://github.com/'),'Incomplete breakthrough')
check((docs/'review.md').read_text('utf8')==Path('skills/ai-native-sdlc/references/workflow-review.md').read_text('utf8'),'Worksheet drift')
archive=docs/'workshop.zip'
if '--check' not in sys.argv:
    with ZipFile(archive,'w') as out:
        for f in sorted(assets):
            info=ZipInfo(f)
            info.external_attr=0o100644 << 16
            out.writestr(info,(docs/f).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(archive) as z:
    check(sorted(z.namelist())==sorted(assets),'Incorrect workshop inventory')
    check(z.testzip() is None,'Invalid archive')
    for f in assets:check(z.read(f)==(docs/f).read_bytes(),'Stale file '+f)
print('Verified',len(assets),'workshop files and',len(data['history']),'milestones')
