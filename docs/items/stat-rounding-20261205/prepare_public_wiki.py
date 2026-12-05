"""Build-only rounding overlay on the exact retained public/AA wiki source.

Default audits hashes without writing. --prepare requires verified production;
this module contains no upload, SSH, deployment, or publication operation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import wiki_update
from aa_baseline import DELTA_SOURCE

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=Path('E:/EQ_Local_Dev/_worktrees/thj-aa-completion/artifacts/thj-aa-completion/wiki-package')
PUBLIC=Path('E:/EQ_Local_Dev/artifacts/ascended-seven-20261127/wiki-public-candidate')
SOURCE_PIN='2100582fa6557fcfebc146b80737cdf76e9400c30b7ff1dd58cc06c9a5681dde'
MANIFEST_PIN='0610a804f874786cfde887b1ef2ec5a20d4293f08204816232487d66252d641c'
PACKAGE_PIN='b9d50ac7ac7d61744286bae75aa6dddcb43fddd7c1417537de42c520d5433dac'
PUBLIC_PIN='25d30a222e7716f69532e94d8f927e1270f6865ed50b81fbfcb0097b73c7ee38'
RENDERER_BEFORE='b2e58ba0bb0046d816129861ef8e16d3b6a7154ed60f9fe1cc580fd3e3dae552'
RENDERER_AFTER='4c448550181b96a0ef8eebc91939575ab34095943378a5c697ede1077f887757'
LABEL='<strong>Live testing; player acceptance remains open.</strong> '
SLUGS=('equipment','features','recent-changes')
LONG_SENTENCE='Positive AC, HP, mana, healing amount, spell damage, ordinary attributes and heroic stats round upward to multiples of five on stock and custom equipment and augments.'
SHORT_SENTENCES='Positive AC, HP, mana, healing amount, spell damage, ordinary attributes and heroic stats round upward to multiples of five. This covers stock and custom equipment and augments.'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(rows):
    return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def source_inventory(root):
    rows={}
    for directory in ('wiki','config','docs'):
        for path in sorted((root/directory).rglob('*')):
            rel=path.relative_to(root)
            if any(part in ('dist','__pycache__') for part in rel.parts):continue
            assert not path.is_symlink(), 'Unexpected public source symlink'
            if path.is_file():rows[rel.as_posix()]=sha(path)
    return rows


def outputs(dist):
    return {p.relative_to(dist).as_posix():sha(p) for p in dist.rglob('*') if p.is_file()}


def audit():
    assert sha(BASE/'20261205-thj-advancement-v2.tar.json')==MANIFEST_PIN
    assert sha(BASE/'20261205-thj-advancement-v2.tar.gz')==PACKAGE_PIN
    assert sha(PUBLIC/'20261127-ascended-seven-final.tar.json')==PUBLIC_PIN
    rows=source_inventory(BASE)
    assert len(rows)==114 and fingerprint(rows)==SOURCE_PIN, 'Retained source drift'
    manifest=json.loads((BASE/'20261205-thj-advancement-v2.tar.json').read_bytes())
    assert len(manifest)==631 and outputs(BASE/'wiki/dist')==manifest
    public=json.loads((PUBLIC/'20261127-ascended-seven-final.tar.json').read_bytes())
    assert set(public)==set(manifest)
    expected={slug+'.html' for slug in ('commands','equipment','features','multiclass','pets','recent-changes')}|{'search-index.json'}
    assert {k for k in public if public[k]!=manifest[k]}==expected
    assert sha(BASE/'wiki/raid_augment_catalog.py')==RENDERER_BEFORE
    assert sha(ROOT/'wiki/raid_augment_catalog.py')==RENDERER_AFTER
    return rows,manifest


def public_article(article):
    """Remove only our new internal status label, not inherited public text."""
    import copy
    value=copy.deepcopy(article)
    body=value['body'];assert body.startswith('<h2 id="rounded-existing-gear">')
    end=body.find('<h2',1);end=len(body) if end<0 else end
    section,tail=body[:end],body[end:]
    assert section.count(LABEL)==1
    if LONG_SENTENCE in section:
        assert section.count(LONG_SENTENCE)==1
        section=section.replace(LONG_SENTENCE,SHORT_SENTENCES,1)
    value['body']=section.replace(LABEL,'',1)+tail
    return value


def verify_numeric_projection(before,after,approved,native=False):
    """Independently preserve every non-stat field and exact reachable membership."""
    import copy
    restored=copy.deepcopy(after)
    def group(old,new):
        assert set(new)==set(old)
        assert [item['id'] for item in new['items']]==[item['id'] for item in old['items']]
        for original,item in zip(old['items'],new['items']):
            assert set(item)==set(original)
            expected=approved[item['id']]
            if native:
                for field in wiki_update.policy.FIELDS & item.keys():
                    assert item[field]==expected[field], (item['id'],field)
                    item[field]=original[field]
            else:
                assert set(item.get('stats',{}))==set(original.get('stats',{}))
                for label in item.get('stats',{}):
                    field=wiki_update.stat_field(label)
                    if field:
                        assert field in wiki_update.policy.FIELDS and item['stats'][label]==expected[field], (item['id'],field)
                        item['stats'][label]=original['stats'][label]
            assert item==original,'Non-stat item data changed'
        assert new['updated']=='2026-12-05'
        assert new['sources']==list(dict.fromkeys(old['sources']+[wiki_update.SOURCE]))
        new['updated']=old['updated'];new['sources']=old['sources']
        if 'chapterhouse' in old:group(old['chapterhouse'],new['chapterhouse'])
        assert new==old,'Non-stat catalog data changed'
    group(before,restored)


def update_numeric_fixture(destination,approved):
    """Advance exactly two numeric pins only after complete protected-data proof."""
    relative=Path('docs/releases/wiki-simple-ste-20261113/public-contract.json')
    original=json.loads((BASE/relative).read_bytes())
    current=json.loads((destination/relative).read_bytes())
    assert current==original,'Fixture changed before scoped numeric update'
    assert set(current['inputs'])=={'catalog.json','last-lantern-catalog.json','build-lab-data.json'}
    for name,native in (('catalog.json',False),('last-lantern-catalog.json',True)):
        assert sha(BASE/'wiki'/name)==original['inputs'][name]
        verify_numeric_projection(json.loads((BASE/'wiki'/name).read_bytes()),
                                  json.loads((destination/'wiki'/name).read_bytes()),approved,native)
        current['inputs'][name]=sha(destination/'wiki'/name)
    assert sha(destination/'wiki/build-lab-data.json')==original['inputs']['build-lab-data.json']
    (destination/relative).write_text(json.dumps(current,indent=2)+'\n',encoding='utf8')
    return relative.as_posix()


def receipt_gate(path):
    receipt=json.loads(path.read_bytes())
    assert receipt['result']=='PASS' and receipt['workers']==12 and receipt['gateway_open']
    assert receipt['errors']=={'native':0,'quest':0,'database':0}
    assert receipt['aa_catalog_preservation']['status']=='PASS'
    assert receipt['source']==DELTA_SOURCE
    return receipt


def test_site(wiki):
    code="""import json,unittest
from pathlib import Path
from test_public_language import STATUS,Text
result=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['test_wiki','test_refresh','test_public_language']))
assert not result.errors and not result.skipped
labels={}
for p in sorted(Path('dist').glob('*.html')):
 words=STATUS.findall(' '.join(Text(p.read_text(encoding='utf8')).text))
 if words:labels[p.name]=words
for item in json.loads(Path('dist/search-index.json').read_bytes()):
 words=STATUS.findall(' '.join(item[k] for k in ('title','summary','text')))
 if words:labels['search/'+item['slug']]=words
print(json.dumps(dict(tests=result.testsRun,failures=sorted(case.id() for case,_ in result.failures),labels=labels)))
"""
    result=json.loads(subprocess.check_output([sys.executable,'-B','-c',code],cwd=wiki).splitlines()[-1])
    assert result['tests']==24 and result['failures']==[
        'test_public_language.PublicLanguageTests.test_no_public_development_labels',
        'test_public_language.PublicLanguageTests.test_search_has_no_internal_release_status']
    return result


def prepare(destination):
    receipt=HERE/'ops/production-verified.json'
    receipt_gate(receipt)
    rows,manifest=audit()
    assert not destination.exists(), 'Fresh candidate directory required'
    destination.mkdir(parents=True)
    for rel,pin in rows.items():
        target=destination/rel;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(BASE/rel,target);assert sha(target)==pin
    wiki=destination/'wiki'
    def run(*args):subprocess.run(args,cwd=wiki,check=True)
    run(sys.executable,'-B','build.py')
    assert outputs(wiki/'dist')==manifest, 'Copied source must reproduce all 631 AA-base outputs'
    before_tests=test_site(wiki)
    # The original updater retains its complete production receipt and snapshot
    # gates. Only its output root moves to this fresh source candidate.
    tools=destination/'tools';tools.mkdir()
    shutil.copy2(ROOT/'tools/item_stat_rounding.py',tools/'item_stat_rounding.py')
    shutil.copy2(ROOT/'wiki/raid_augment_catalog.py',wiki/'raid_augment_catalog.py')
    original_root,argv=wiki_update.ROOT,sys.argv
    try:
        wiki_update.ROOT=destination;sys.argv=['wiki_update.py','--deployed']
        wiki_update.main()
    finally:
        wiki_update.ROOT=original_root;sys.argv=argv
    for slug in SLUGS:
        path=wiki/'articles'/(slug+'.json')
        value=public_article(json.loads(path.read_bytes()))
        path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    fixture_path=update_numeric_fixture(destination,wiki_update.approved_rows())
    after=source_inventory(destination)
    allowed={'wiki/catalog.json','wiki/last-lantern-catalog.json','wiki/raid-augment-stats.json','wiki/raid_augment_catalog.py'}
    allowed|={'wiki/articles/'+slug+'.json' for slug in SLUGS}
    allowed|={'wiki/articles/item-'+str(i)+'.json' for i in range(961020,961024)}
    allowed.add(fixture_path)
    changed={name for name in rows.keys()|after.keys() if rows.get(name)!=after.get(name)}
    assert changed==allowed, 'Unreviewed source change: '+str(changed^allowed)
    run(sys.executable,'-B','build.py')
    after_tests=test_site(wiki)
    assert after_tests==before_tests, 'Inherited public labels or test results changed'
    run('node','test_search.cjs')
    assert set(outputs(wiki/'dist'))==set(manifest), 'Public output membership changed'
    archive=destination/'rounding-public-candidate.tar.gz'
    run(sys.executable,'-B','build.py','--package',str(archive.resolve()))
    assert json.loads(archive.with_suffix('.json').read_bytes())==outputs(wiki/'dist')
    result=dict(status='BUILT_NOT_PUBLISHED',base_source_sha256=SOURCE_PIN,base_manifest_sha256=MANIFEST_PIN,
        production_receipt_sha256=sha(receipt),source_changes=sorted(changed),files=len(outputs(wiki/'dist')),
        output_changes=sorted(k for k,v in outputs(wiki/'dist').items() if manifest.get(k)!=v),
        source_manifest_sha256=fingerprint(after),python_tests=after_tests['tests'],
        inherited_python_failures=after_tests['failures'],public_labels_unchanged=True,
        candidate_package_sha256=sha(archive),candidate_manifest_sha256=sha(archive.with_suffix('.json')))
    with (destination/'review.json').open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.write('\n')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--prepare',type=Path)
    args=parser.parse_args()
    if args.prepare:print(json.dumps(prepare(args.prepare)))
    else:
        rows,manifest=audit()
        print(json.dumps(dict(status='READ_ONLY_BASE_PASS',source_files=len(rows),public_files=len(manifest),
            source_sha256=SOURCE_PIN,manifest_sha256=MANIFEST_PIN,package_sha256=PACKAGE_PIN)))
