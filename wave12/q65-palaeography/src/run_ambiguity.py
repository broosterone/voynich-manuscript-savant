"""Q65: inventory of ZL markup alternatives and uncertain readings.

The ZL transcriber's own [a:b] alternatives and {…} uncertain readings are the
loci where a human already hesitated. Aggregate them by reading pair.

Run: python3 src/run_ambiguity.py
Output: data/ambiguity_pairs.csv, data/ambiguity_summary.json
"""
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(__file__))
from ivtff_q65 import parse_lines  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
OUT = os.path.join(BASE, 'data')


def main():
    _, lines = parse_lines(os.path.join(DATA, 'ZL3b-n.txt'))
    alts = Counter()
    alt_pages = Counter()
    uncs = Counter()
    for ln in lines:
        body = re.sub(r'<!.*?>', ' ', ln['body'])
        for m in re.finditer(r'\[([^\[\]]*)\]', body):
            inner = m.group(1)
            alts[inner] += 1
            alt_pages[ln['page']] += 1
        for m in re.finditer(r'\{([^{}]*)\}', body):
            uncs[m.group(1)] += 1
    rows = []
    for inner, n in alts.most_common():
        parts = inner.split(':')
        rows.append({'construct': inner, 'count': n,
                     'left': parts[0] if len(parts) > 1 else inner,
                     'right': parts[1] if len(parts) > 1 else ''})
    with open(os.path.join(OUT, 'ambiguity_pairs.csv'), 'w') as f:
        f.write('construct,count,left,right\n')
        for r in rows:
            f.write(f"{r['construct']},{r['count']},{r['left']},{r['right']}\n")
    summary = {'n_alt_constructs': sum(alts.values()),
               'n_alt_types': len(alts),
               'top_alt': rows[:15],
               'pages_with_alt': len(alt_pages),
               'top_pages_alt': alt_pages.most_common(10),
               'n_unc_constructs': sum(uncs.values()),
               'n_unc_types': len(uncs),
               'top_unc': uncs.most_common(15)}
    with open(os.path.join(OUT, 'ambiguity_summary.json'), 'w') as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
