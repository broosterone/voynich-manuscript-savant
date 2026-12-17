#!/usr/bin/env python3
"""Q14 Part C: audit of the study 149 numbers (text tables only).

C1 reproduction of pairs.csv distances from points.csv (M0, translation only).
C1b reproduction of sensitivity.csv ranges (one point moved by <= limit px per axis).
C2/C3 as pre-registered: see report - not applicable, because a junction has only
two correspondences (left pair and right pair), so leave-one-out and rotation fits
are exactly determined and carry no information.
"""
import csv
import json
import math

ROOT = __file__.rsplit('/src/', 1)[0]


def load(name):
    with open(f'{ROOT}/src/{name}') as f:
        return list(csv.DictReader(f))


def main():
    pts = load('study149_points.csv')
    P = {(r['version'], r['crop'], r['kind']): r for r in pts}
    pairs = load('study149_resultats_pairs.csv')
    out = {'C1': [], 'C1b': []}
    # C1
    worst = 0.0
    for row in pairs:
        v, top, bot = row['version'], row['top'], row['bottom']
        try:
            A = (float(P[(v, top, 'top')]['lx']), float(P[(v, top, 'top')]['ly']))
            B = (float(P[(v, top, 'top')]['rx']), float(P[(v, top, 'top')]['ry']))
            C = (float(P[(v, bot, 'under')]['lx']), float(P[(v, bot, 'under')]['ly']))
            D = (float(P[(v, bot, 'under')]['rx']), float(P[(v, bot, 'under')]['ry']))
        except KeyError:
            out['C1'].append({'pair': [v, top, bot], 'note': 'missing points'})
            continue
        t = (C[0] - A[0], C[1] - A[1])
        pred = (B[0] + t[0], B[1] + t[1])
        err = (D[0] - pred[0], D[1] - pred[1])
        dval = math.hypot(*err)
        rep = float(row['distance'])
        worst = max(worst, abs(dval - rep))
        out['C1'].append({'pair': [v, top, bot], 'recomputed': round(dval, 4),
                          'reported': rep, 'match': abs(dval - rep) < 0.01,
                          'dx_dy': [t[0], t[1]],
                          'reported_dx_dy': [float(row['dx']), float(row['dy'])]})
    out['C1_max_abs_diff'] = worst
    # C1b sensitivity
    sens = load('study149_resultats_sensitivity.csv')
    for row in sens:
        v, tn, bn, limit = row['version'], row['top_n'], row['under_n'], int(row['limit'])
        # identify crops by quire/number: top_n and bottom_n index the mark sequence
        # in points.csv via the 'quire' column and kind
        tops = [r for r in pts if r['version'] == v and r['kind'] == 'top' and r['quire'] == tn]
        unders = [r for r in pts if r['version'] == v and r['kind'] == 'under' and r['quire'] == bn]
        if not tops or not unders:
            out['C1b'].append({'row': row, 'note': 'not found'})
            continue
        tr, ur = tops[0], unders[0]
        A = (float(tr['lx']), float(tr['ly']))
        B = (float(tr['rx']), float(tr['ry']))
        C = (float(ur['lx']), float(ur['ly']))
        D = (float(ur['rx']), float(ur['ry']))
        base = dist(A, B, C, D)
        ds = []
        for idx in range(4):
            for dx in range(-limit, limit + 1):
                for dy in range(-limit, limit + 1):
                    pts2 = [list(A), list(B), list(C), list(D)]
                    pts2[idx][0] += dx
                    pts2[idx][1] += dy
                    ds.append(dist(*[tuple(p) for p in pts2]))
        out['C1b'].append({'pair': [v, tr['crop'], ur['crop']], 'limit': limit,
                           'd_min': round(min(ds), 4), 'd_orig': round(base, 4),
                           'd_max': round(max(ds), 4),
                           'rep_min': float(row['d_min']),
                           'rep_max': float(row['d_max']),
                           'match': abs(min(ds) - float(row['d_min'])) < 0.01 and
                                    abs(max(ds) - float(row['d_max'])) < 0.01})
    # descriptive margins
    out['margins'] = {
        'Y_24v_23v': 3.6056, 'Y_threshold': 6, 'Y_margin': 6 - 3.6056,
        'Y_8v_7v': 10.0, 'Y_8v_fail_by': 10.0 - 6,
        'Y_decoy_32v_23v': 7.6158, 'Y_decoy_fail_by': 7.6158 - 6,
        'specificity_ratio': 7.6158 / 3.6056,
        'D_24v_23v': 5.831, 'D_threshold': 9, 'D_margin': 9 - 5.831,
        'note_at_9px_threshold_decoy_passes': True,
    }
    with open(ROOT + '/data/repro149_results.json', 'w') as f:
        json.dump(out, f, indent=2)
    print('C1 all match:', all(x.get('match') for x in out['C1'] if 'match' in x),
          'max diff', out['C1_max_abs_diff'])
    print('C1b:', [(x['pair'], x['match']) for x in out['C1b']])
    print(json.dumps(out['margins'], indent=2))


def dist(A, B, C, D):
    t = (C[0] - A[0], C[1] - A[1])
    err = (D[0] - (B[0] + t[0]), D[1] - (B[1] + t[1]))
    return math.hypot(*err)


if __name__ == '__main__':
    main()
