"""Q17 full run for one corpus (ZL or IT). See PRE-REGISTRATION.md."""
import json
import sys
import time

import numpy as np

sys.path.insert(0, 'src')
from q17lib import (FAMILY, K, attach_counts, assign_folds, build_sites, decide,
                    load_rows, score_pairs, simulate_counts)

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt'}
MARGIN = 4.6
N_REPS = 1000
N_GRID = 300
GRID_ODDS = [2.0, 3.0, 5.0]


def pairname(p):
    return FAMILY[p[0]] + FAMILY[p[1]]


def run_sims(ds, theta, folds, rng, scenarios):
    out = {}
    for name, kw, reps in scenarios:
        correct = wrong = abst = 0
        chosen = {}
        d_true = []
        for _ in range(reps):
            sim = simulate_counts(ds, theta, rng=rng, **kw)
            res = score_pairs(sim, folds)
            d = decide(res, MARGIN)
            if d['decision'] == 'abstain':
                abst += 1
            elif kw.get('gain') is not None and (d['gainer'], d['loser']) == (kw['gain'], kw['lose']):
                correct += 1
            else:
                wrong += 1
            key = 'abstain' if d['pair'] is None else FAMILY[d['gainer']] + '>' + FAMILY[d['loser']]
            chosen[key] = chosen.get(key, 0) + 1
            if kw.get('gain') is not None:
                tp = tuple(sorted((kw['gain'], kw['lose'])))
                d_true.append(res[tp]['dLL'])
        out[name] = dict(reps=reps, correct=correct, wrong=wrong, abstain=abst,
                         chosen=chosen, dLL_true_mean=float(np.mean(d_true)) if d_true else None)
    return out


def main(corpus):
    t0 = time.time()
    rows = load_rows(f'{DATA}/{FILES[corpus]}', corpus)
    sites = build_sites(rows)
    ds = attach_counts(sites)
    folds, fold_of = assign_folds(ds)
    T = sum((d['n0'] + d['n1'] for d in ds), np.zeros(K))
    theta = T / T.sum()
    out = dict(corpus=corpus, sites=len(ds), pages=len({d['page'] for d in ds}),
               family_total=[int(v) for v in T], shares=[round(float(v), 4) for v in theta],
               bucket=[int(sum(d['N0'] for d in ds)), int(sum(d['N1'] for d in ds))])

    # ---- real data
    res = score_pairs(ds, folds)
    dec = decide(res, MARGIN)
    out['real'] = dict(pairs={pairname(p) + ('+' if res[p]['beta'] > 0 else '-'):
                               round(res[p]['dLL'], 3) for p in res},
                       decision=(None if dec['pair'] is None else pairname(dec['pair'])),
                       gainer=(None if dec['gainer'] is None else FAMILY[dec['gainer']]),
                       loser=(None if dec['loser'] is None else FAMILY[dec['loser']]),
                       dLL=round(dec['dLL'], 3), beta=round(float(dec['beta']), 2))

    # ---- C1 placebo (line two above), same subset for true and placebo
    sub = attach_counts(sites, prev_key='prev2')
    if sub:
        folds2, _ = assign_folds(sub)
        r_plac = score_pairs([dict(s, n0=s['n0'], n1=s['n1']) for s in sub], folds2)
        # true space on the same subset: recompute counts with prev
        sub_true = attach_counts([s for s in sites if s['prev2'] is not None], prev_key='prev')
        r_true = score_pairs(sub_true, assign_folds(sub_true)[0])
        d1 = decide(r_true, MARGIN)
        d2 = decide(r_plac, MARGIN)
        out['C1_placebo'] = dict(n=len(sub_true),
                                 true_max=round(d1['dLL'], 3), placebo_max=round(d2['dLL'], 3),
                                 true_pair=(None if d1['pair'] is None else pairname(d1['pair'])),
                                 placebo_pair=(None if d2['pair'] is None else pairname(d2['pair'])))

    # ---- C2 within-page permutation of prev
    rng = np.random.default_rng(20261216)
    obs = decide(res, MARGIN)['dLL']
    by_page = {}
    for idx, s in enumerate(ds):
        by_page.setdefault(s['page'], []).append(idx)
    ge = 0
    nperm = 999
    for _ in range(nperm):
        perm = [s['prev'] for s in ds]
        for page, idxs in by_page.items():
            vals = [ds[i]['prev'] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                perm[i] = v
        perm_sites = []
        for s, pv in zip(ds, perm):
            clear = s['xs'] > pv
            n1 = np.bincount(s['ms'][clear], minlength=K).astype(float)
            n0 = np.bincount(s['ms'][~clear], minlength=K).astype(float)
            if n0.sum() + n1.sum() == 0:
                continue
            perm_sites.append(dict(s, n0=n0, n1=n1, N0=n0.sum(), N1=n1.sum()))
        pf, _ = assign_folds(perm_sites)
        d = decide(score_pairs(perm_sites, pf), MARGIN)['dLL']
        if d >= obs:
            ge += 1
    out['C2_permutation'] = dict(observed=round(obs, 3), n_perm=nperm, ge=ge, p=round((ge + 1) / (nperm + 1), 4))

    # ---- C4 hand-3 subset
    h3 = [s for s in ds if s['hand'] == '3']
    if len(h3) > 50:
        f3, _ = assign_folds(h3)
        d3 = decide(score_pairs(h3, f3), MARGIN)
        out['C4_hand3'] = dict(n=len(h3), decision=(None if d3['pair'] is None else pairname(d3['pair'])),
                               gainer=(None if d3['gainer'] is None else FAMILY[d3['gainer']]),
                               dLL=round(d3['dLL'], 3))

    # ---- C6 token-level covariate
    dst = attach_counts(sites, prev_key='prev', level='token')
    ft, _ = assign_folds(dst)
    dt = decide(score_pairs(dst, ft), MARGIN)
    out['C6_token_level'] = dict(n=len(dst), decision=(None if dt['pair'] is None else pairname(dt['pair'])),
                                 gainer=(None if dt['gainer'] is None else FAMILY[dt['gainer']]),
                                 dLL=round(dt['dLL'], 3))

    # ---- C5 margin sensitivity on the real table
    out['C5_margins'] = {str(m): decide(res, m)['decision'] for m in [2, 3, 4.6, 5, 8]}

    # ---- simulations
    rng = np.random.default_rng(777)
    scenarios = [('S0_null', dict(odds=1.0), N_REPS),
                 ('S14_family_gain', dict(odds=4.0), N_REPS),
                 ('S13_two_gainer', dict(odds=9.0, two=[(2, 0), (3, 1)]), N_REPS)]
    for A in range(K):
        for B in range(K):
            if A != B:
                scenarios.append((f'S_{FAMILY[A]}gains_{FAMILY[B]}', dict(odds=9.0, gain=A, lose=B), N_REPS))
    for o in GRID_ODDS:
        for A in range(K):
            for B in range(K):
                if A != B:
                    scenarios.append((f'G{o:g}_{FAMILY[A]}gains_{FAMILY[B]}', dict(odds=o, gain=A, lose=B), N_GRID))
    out['sims'] = run_sims(ds, theta, folds, rng, scenarios)

    # ---- S16 label permutation control
    rng = np.random.default_rng(999)
    correct = wrong = abst = 0
    for _ in range(200):
        perm_sites = []
        for s in ds:
            clear = s['xs'] > s['prev']
            m = s['ms'].copy()
            for mask in (~clear, clear):
                idx = np.where(mask)[0]
                m[idx] = rng.permutation(m[idx])
            n1 = np.bincount(m[clear], minlength=K).astype(float)
            n0 = np.bincount(m[~clear], minlength=K).astype(float)
            perm_sites.append(dict(s, n0=n0, n1=n1, N0=n0.sum(), N1=n1.sum()))
        pf, _ = assign_folds(perm_sites)
        d = decide(score_pairs(perm_sites, pf), MARGIN)
        if d['decision'] == 'abstain':
            abst += 1
        else:
            wrong += 1
    out['S16_label_permuted'] = dict(reps=200, wrong=wrong, abstain=abst)

    out['runtime_s'] = round(time.time() - t0, 1)
    with open(f'data/results_{corpus}.json', 'w') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print(json.dumps({k: v for k, v in out.items() if k != 'sims'}, indent=1))
    for name, v in out['sims'].items():
        print(name, 'correct', v['correct'], 'wrong', v['wrong'], 'abstain', v['abstain'],
              'dLL_true_mean', None if v['dLL_true_mean'] is None else round(v['dLL_true_mean'], 2))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'ZL')
