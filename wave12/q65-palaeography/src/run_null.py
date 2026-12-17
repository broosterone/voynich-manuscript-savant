"""Q65 control 1: line-shuffled null for ZL-IT token agreement.

Each ZL line is paired with a random IT line from a different page, then the
same token alignment is run. 200 shuffles, seed 0, pre-registered.

Run in background: python3 src/run_null.py [n_shuffles]
Output: data/null_lineshuffle.json
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ivtff_q65 import parse_lines, tokenize_events  # noqa: E402
from align_q65 import nw_tokens  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
OUT = os.path.join(BASE, 'data')


def index_lines(lines):
    idx = {}
    for ln in lines:
        idx.setdefault((ln['page'], ln['line']), ln)
    return idx


def tokens_of(ln):
    return [t['text'] for t in tokenize_events(ln['body'])
            if t['text'] and t['text'].isalpha() and t['text'].islower()]


def main():
    n_shuffles = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    _, zl_lines = parse_lines(os.path.join(DATA, 'ZL3b-n.txt'))
    _, it_lines = parse_lines(os.path.join(DATA, 'IT2a-n.txt'))
    zi, ii = index_lines(zl_lines), index_lines(it_lines)
    keys = sorted(set(zi) & set(ii))
    it_by_page = {}
    for k in keys:
        it_by_page.setdefault(k[0], []).append(ii[k])
    pages = sorted(it_by_page)
    zt = {k: tokens_of(zi[k]) for k in keys}
    random.seed(0)
    totals = []
    for s in range(n_shuffles):
        tot = 0
        for k in keys:
            other = random.choice(pages)
            while other == k[0] and len(pages) > 1:
                other = random.choice(pages)
            ln = random.choice(it_by_page[other])
            bt = tokens_of(ln)
            at = zt[k]
            if not at or not bt:
                continue
            for op, ia, ib in nw_tokens(at, bt):
                if op == 'M' and at[ia] == bt[ib]:
                    tot += 1
        totals.append(tot)
        if s % 10 == 0:
            print('shuffle', s, 'identical', tot, flush=True)
    observed = sum(1 for k in keys for op, ia, ib in nw_tokens(zt[k], tokens_of(ii[k]))
                   if op == 'M' and zt[k][ia] == tokens_of(ii[k])[ib])
    totals.sort()
    out = {'n_shuffles': n_shuffles, 'observed_identical': observed,
           'null_mean': sum(totals) / len(totals), 'null_max': totals[-1],
           'null_p99': totals[int(0.99 * (len(totals) - 1))],
           'exceeds_p99': observed > totals[int(0.99 * (len(totals) - 1))],
           'totals': totals}
    with open(os.path.join(OUT, 'null_lineshuffle.json'), 'w') as f:
        json.dump(out, f)
    print(json.dumps({k: v for k, v in out.items() if k != 'totals'}, indent=2))


if __name__ == '__main__':
    main()
