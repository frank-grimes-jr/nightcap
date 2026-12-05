"""Fresh AA-baseline public capture entrypoint. No lifecycle or database writes."""
import argparse
import hashlib
import json
from pathlib import Path
import capture as original
import aa_baseline as pins
import aa_catalog


def run(stage, packaging_source):
    assert not any((stage / n).exists() for n in ('baseline.json', 'preimages.json.gz', 'aa-catalog.json'))
    original.PINS['production'] = (pins.IMAGE, pins.BINARIES['zone'])
    # The retained adapter exposes SQL through Runtime; capture's constructor also
    # verifies its complete transitive helper closure before any public queries.
    original_runtime = original.Runtime
    observed = []

    class CapturingRuntime(original_runtime):
        def snapshot(self):
            value = super().snapshot()
            pins.validate(value)
            observed.append(aa_catalog.capture(self.sql))
            return value

    original.Runtime = CapturingRuntime
    try:
        summary = original.capture('production', stage / 'baseline.json', stage / 'preimages.json.gz')
    finally:
        original.Runtime = original_runtime
    assert len(observed) == 2 and observed[0] == observed[1], 'AA catalog changed across item capture'
    proof = dict(provenance=pins.provenance(packaging_source), tables=observed[0],
                 baseline_sha256=hashlib.sha256((stage/'baseline.json').read_bytes()).hexdigest(),
                 preimages_sha256=hashlib.sha256((stage/'preimages.json.gz').read_bytes()).hexdigest())
    with (stage / 'aa-catalog.json').open('x', encoding='utf8') as stream:
        json.dump(proof, stream, indent=2); stream.write('\n')
    return dict(**summary, provenance=proof['provenance'], aa_catalog=observed[0])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--packaging-source', required=True)
    args = parser.parse_args()
    print(json.dumps(run(Path(__file__).resolve().parent, args.packaging_source)))
