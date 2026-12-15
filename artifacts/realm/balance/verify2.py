from pathlib import Path
p=Path('docs/qa/kunark/check_combat.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("    print('Verified 708 unique trials')","""    with (path/'extended.csv').open() as f:
        extended = list(csv.DictReader(f))
    assert len(extended) == 72
    for r in extended:
        assert r['profile'] in ('Wizard','Monk') and r['gear'] in ('Peak','Raid')
        assert int(r['aa']) == 200 and 0 < float(r['seconds']) <= 900
        r['series'] = 'extended'
    with (ROOT/'combat-results.csv').open() as f:
        report = list(csv.DictReader(f))
    assert len(report) == 260
    keys = ('boss','profile','gear','mode','heal','series')
    seen = set()
    for match in report:
        key = tuple(match[k] for k in keys)
        assert key not in seen
        seen.add(key)
        samples = [r for r in rows + extended if tuple(r[k] for k in keys) == key]
        assert sorted(r['seed'] for r in samples) == ['1','2','3']
        for label,result in zip(('wins','deaths','timeouts'),('npc_death','player_death','timeout')):
            assert int(match[label]) == sum(r['result']==result for r in samples)
        for label in ('seconds','remaining_pct','dps','spell','net','hps','incoming'):
            vals = [float(r[label]) for r in samples if r[label]]
            if vals:
                assert float(match[label]) == round(sorted(vals)[1],1)
            else:
                assert not match[label]
    print('Verified 780 trials across 260 conditions')""")
p.write_text(s.rstrip()+chr(10))
