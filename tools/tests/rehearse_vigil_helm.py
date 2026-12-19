"""Only for an isolated network-none nc-vigil-qa container with public fixture rows."""
from pathlib import Path
import re
import subprocess as sp
import sys

SQL = (Path(__file__).resolve().parents[2]/'server-mods/sql/2026-12-19-vigil-ascended.sql').read_bytes()


def rehearse(container):
    if not re.fullmatch('nc-vigil-qa-[a-f0-9]{10}', container) or sp.check_output(
            ['docker', 'inspect', '--format', '{{.HostConfig.NetworkMode}}', container]).strip() != b'none':
        raise ValueError('Disposable isolated fixture required')

    def query(text, fail=False):
        result = sp.run(['docker', 'exec', '-i', container, 'mariadb', '-uroot', '-B', '--raw', 'peq'],
                        input=text if isinstance(text, bytes) else text.encode(), capture_output=True)
        if fail:
            assert result.returncode and b'45000' in result.stderr, result.stderr
        else:
            result.check_returncode()
        return result.stdout

    def run(action, fail=False):
        query(f"SET @vigil_helm_action='{action}';\n".encode()+SQL+b'\n', fail)

    def items():
        rows = query('SELECT * FROM items ORDER BY id').decode().splitlines()
        return {int(r.split('\t')[0]):dict(zip(rows[0].split('\t'),r.split('\t'),strict=True)) for r in rows[1:]}

    assert set(items()) == {900501, 990500, 990510, 1013317, 604851}
    task = query('SELECT * FROM tasks WHERE id=9800')
    run('rollback')
    before = items()
    query(SQL+b'\n', True)
    run('invalid', True)
    run('apply')
    expected = items()
    changed = dict(Name='Winged Helm of the Dawn (Ascended)', ac=36, hp=50, mana=50, asta=10,
                   awis=14, mr=20, fr=10, cr=10, heroic_sta=3, heroic_wis=4, heroic_mr=5,
                   heroic_fr=3, heroic_cr=3, augslot1type=7, augslot2type=21, augslot3type=22,
                   clickeffect=9, clicktype=4, clicklevel2=50, casttime=1000, maxcharges=-1,
                   recastdelay=300, recasttype=-1)
    assert expected == {**before, 990500:{**before[990500], **{k:str(v) for k,v in changed.items()}}}
    run('apply')
    assert items() == expected
    query('UPDATE items SET maxcharges=1 WHERE id=990500')
    drift = items()
    run('rollback', True)
    run('apply', True)
    assert items() == drift
    query('UPDATE items SET maxcharges=-1 WHERE id=990500')
    run('rollback')
    run('rollback')
    assert items() == before
    query('UPDATE spells_new SET max1=599 WHERE id=9')
    run('apply', True)
    query('UPDATE spells_new SET max1=600 WHERE id=9')
    assert items() == before and query('SELECT * FROM tasks WHERE id=9800') == task
    print('Verified all columns, 24 changes on 990500 alone, replay, inverse, drift and task preservation')


if __name__ == '__main__':
    rehearse(sys.argv[1])
