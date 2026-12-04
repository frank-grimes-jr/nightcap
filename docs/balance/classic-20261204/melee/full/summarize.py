"""Summarize retained native outcomes without discarding deaths or timeouts."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import statistics

def main():
    ap=argparse.ArgumentParser();ap.add_argument('results',type=Path);args=ap.parse_args()
    rows=json.loads((args.results/'summary.json').read_bytes());groups=collections.defaultdict(list)
    for row in rows:
        stem=row['id'].split('-seed')[0]
        groups[(stem,'after' if row['after'] else 'before')].append(row)
        raw=gzip.decompress((args.results/(row['id']+'.json.gz')).read_bytes())
        assert hashlib.sha256(raw).hexdigest()==row['output_sha256']
    report=[]
    for (stem,stage),group in sorted(groups.items()):
        wins=[r['elapsed_ms']/1000 for r in group if r['result']=='npc_death']
        report.append(dict(case=stem,stage=stage,n=len(group),outcomes=dict(collections.Counter(r['result'] for r in group)),
                           win_seconds_median=statistics.median(wins) if wins else None,
                           all_terminal_seconds_median=statistics.median(r['elapsed_ms']/1000 for r in group),
                           aa_spent=sorted({r['aa_spent'] for r in group})))
    output=dict(rows=len(rows),groups=report,scope='Fixed-controller pre-boss native arena; not full-room or human QA')
    (args.results/'analysis.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(dict(rows=len(rows),outcomes=dict(collections.Counter(r['result'] for r in rows)))))
    for group in report:
        if '-aa200' in group['case']:print(json.dumps(group))

if __name__=='__main__':main()
