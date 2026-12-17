"""Reproduce the S159 ring scope from the pinned transcriptions."""
import csv
import json
from pathlib import Path

from corpus_q05 import DRAW, EDITIONS, check_inputs, corpus

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# Shape exclusions are named in rings159.py: f70r1.1 is an arc, fRos.36 a spiral,
# fRos.113 and fRos.114 arcs.
SHAPES = {'f70r1.1': 'arc', 'fRos.36': 'spiral', 'fRos.113': 'arc', 'fRos.114': 'arc'}
SHEETS = {'I1', 'J1', 'K1', 'L1'}


def scope(editions):
    out, selected = [], []
    for locus, a in editions['ZL'].items():
        b = editions['IT'].get(locus)
        if b:
            assert (a.page, a.hand, a.sheet, a.kind) == (b.page, b.hand, b.sheet, b.kind)
        lengths = [sum(x != DRAW for x in row.fields()) if row else 0 for row in [a, b]]
        if a.hand != '4':
            reason = 'other hand'
        elif locus in SHAPES:
            reason = SHAPES[locus]
        elif a.page == 'f71r':
            reason = 'pilot'
        elif not b:
            reason = 'missing second edition'
        elif a.kind != 'Cc':
            reason = 'not Cc'
        elif min(lengths) < 18:
            reason = 'less than 18'
        else:
            reason = 'in'
            selected.append(locus)
        out.append(dict(locus=locus, panel=a.page, sheet=a.sheet, hand=a.hand,
                        kind=a.kind, line_ZL=a.line_num,
                        line_IT=b.line_num if b else '', n_ZL=lengths[0],
                        n_IT=lengths[1] if b else '', decision=reason))
    assert editions['IT'].keys() <= editions['ZL'].keys()
    if len(selected) < 30 or {editions['ZL'][l].sheet for l in selected} != SHEETS:
        raise RuntimeError('Ineligible sample. Do not score.')
    return selected, out


if __name__ == '__main__':
    check_inputs()
    readings = {e: corpus(e, 'ring') for e in EDITIONS}
    selected, rows = scope(readings)
    ref = list(csv.DictReader((ROOT / 'data/codex-src/resultats/scope159.csv').open()))
    same = len(rows) == len(ref) and all(
        (a['locus'], a['decision'], str(a['n_ZL']), str(a['n_IT'])) ==
        (b['locus'], b['decision'], b['n_ZL'], b['n_IT']) for a, b in zip(rows, ref))
    print('selected:', len(selected), 'rows:', len(rows), 'reference rows:', len(ref))
    print('identical to scope159.csv:', same)
    if not same:
        for a, b in zip(rows, ref):
            if (a['locus'], a['decision']) != (b['locus'], b['decision']):
                print('DIFF', a, b)
    (ROOT / 'data/derived').mkdir(parents=True, exist_ok=True)
    json.dump(dict(selected=selected, n=len(selected), matches_reference=same),
              (ROOT / 'data/derived/scope_check.json').open('w'), indent=1)
