"""Read-only native world identity/start proof; no player or database access."""
import datetime
import hashlib
import json
import os
from pathlib import Path

WORLD = '/opt/nightcap/bin/world'


def stat_identity(text):
    pid = int(text.split(' ', 1)[0])
    fields = text.rsplit(')', 1)[1].split()
    assert len(fields) >= 20
    ticks = int(fields[19])  # starttime is field 22; fields starts at state (3).
    assert pid > 0 and ticks >= 0
    return pid, ticks


def capture(proc=Path('/proc'), executable=Path(WORLD), hz=None):
    hz = os.sysconf('SC_CLK_TCK') if hz is None else hz
    assert isinstance(hz, int) and hz > 0
    boots = [int(line.split()[1]) for line in (proc/'stat').read_text().splitlines() if line.startswith('btime ')]
    assert len(boots) == 1 and boots[0] > 0
    def worlds():
        found = []
        for process in proc.glob('[0-9]*'):
            try:
                mapped = (process/'exe').readlink()
                name = (process/'comm').read_text().strip()
                if mapped.name == 'world' or name == 'world': found.append((process, mapped))
            except (FileNotFoundError, ProcessLookupError): pass
        return found
    found = worlds()
    assert len(found) == 1, 'Expected exactly one native world process'
    process, mapped = found[0]
    assert mapped == executable, 'Unexpected world executable path'
    identity = stat_identity((process/'stat').read_text())
    assert identity[0] == int(process.name)
    with (process/'exe').open('rb') as stream: pin = hashlib.file_digest(stream, 'sha256').hexdigest()
    assert stat_identity((process/'stat').read_text()) == identity, 'World process changed during capture'
    assert worlds() == found, 'World roster/executable changed during capture'
    return dict(pid=identity[0], executable=mapped.as_posix(), sha256=pin, start_ticks=identity[1],
                boot_epoch=boots[0], clock_ticks_per_second=hz)


def anchor(container_started, evidence, expected_hash):
    assert evidence['executable'] == WORLD and evidence['sha256'] == expected_hash
    assert isinstance(evidence['pid'], int) and evidence['pid'] > 0
    for name in ('start_ticks', 'boot_epoch', 'clock_ticks_per_second'):
        assert isinstance(evidence[name], int) and evidence[name] >= (0 if name == 'start_ticks' else 1)
    container = datetime.datetime.fromisoformat(container_started.replace('Z', '+00:00'))
    assert container.tzinfo is not None
    epoch = evidence['boot_epoch'] + evidence['start_ticks'] / evidence['clock_ticks_per_second']
    world = datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc)
    delay = (world - container).total_seconds()
    assert 0 <= delay <= 600, 'Native world start falls outside this container boot window'
    return dict(world_started=world.isoformat().replace('+00:00', 'Z'),
                container_started=container_started, startup_delay_seconds=delay, **evidence)


if __name__ == '__main__':
    print(json.dumps(capture()))
