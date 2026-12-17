"""Q01-A film information audit.

Design calculation for the Q01 quill-gesture trial, using the two-compartment
quill model already ported and validated in wave6/x3-pause (copied here
unchanged: inkmodel.py, classify.py; their SHA-256 are recorded in the report).

Sections:
  control  reproduce X3's published O2 sigma=0.082 z=0 cell (T known)
  loading  tip-only vs equilibrated at equal added ink z (mass channel known)
  gesture  pause vs refill, loading fixed, z profiled (film gives T)
  overlap  deterministic shape distance between loading families, z unknown

Usage: python3 q01_film_audit.py [section ...]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
os.makedirs(DATA, exist_ok=True)

from inkmodel import C, P_TIP, profile, prep, stroke_bins
from classify import (DEPTH_REF, F0, F_GRID, Q_A, Q_B, Q_PRE_N, Q_SCALE, auc,
                      classify, dip_profile, generate, q_vector,
                      rss_free_many)

NREP = 2000
SIGMAS = [0.05, 0.082]
Z_GRID = [0.0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069]
N_POOL = [1, 3, 5, 10, 20, 50]
N_BINS = 25
THR_BIC = np.log(N_BINS)          # one extra parameter, per event
RNG_SEED = 20261216


def tip_profile(z):
    """Tip-only dip adding z (capacity units); same definition as X3."""
    pre = prep()
    x = min(1.0, pre[0] + z / P_TIP)
    _, dep = stroke_bins((x, pre[1]), 100.0, 5.0)
    return np.array(dep)


Z_FINE = np.round(np.arange(0.0, 0.2569 + 1e-9, 0.001), 10)
EQ_POST = np.array([dip_profile(f) for f in F_GRID]) / Q_SCALE
TIP_POST = np.array([tip_profile(z) for z in Z_FINE]) / Q_SCALE
EQ_MAT = np.hstack([np.tile(Q_PRE_N, (F_GRID.size, 1)), EQ_POST])
TIP_MAT = np.hstack([np.tile(Q_PRE_N, (Z_FINE.size, 1)), TIP_POST])


def simple_scores(Y, q0, q1):
    """n ln(RSS0/RSS1) with free gain and offset, two simple profiles."""
    r0 = rss_free_many(Y, q0)
    r1 = rss_free_many(Y, q1)
    return N_BINS * np.log(np.maximum(r0, 1e-300) / np.maximum(r1, 1e-300))


def family_scores(Y, q_null, q_alts):
    """n ln(RSS_null / min RSS_alt) with free gain and offset."""
    r0 = rss_free_many(Y, q_null)
    R = np.stack([rss_free_many(Y, q) for q in q_alts], axis=1)
    r1 = R.min(axis=1)
    return N_BINS * np.log(np.maximum(r0, 1e-300) / np.maximum(r1, 1e-300))


def pooled_ber(sA, sB, N, thr, rng, npool=4000, higher_is_A=False):
    """BER of sum of N iid per-event scores, threshold N*thr.

    Default convention (gesture test): the score favours the alternative
    (refill) family, so A (pause) errs when the sum exceeds the threshold and
    B (refill) errs when it does not. With higher_is_A=True (loading test, the
    score favours the equilibrated profile), the roles are swapped and the
    reported p_BA / p_AB keep X3's naming: p_BA = P(call alt | A true),
    p_AB = P(not call alt | B true).
    """
    idxA = rng.integers(0, sA.size, size=(npool, N))
    idxB = rng.integers(0, sB.size, size=(npool, N))
    sumA = sA[idxA].sum(axis=1)
    sumB = sB[idxB].sum(axis=1)
    if higher_is_A:
        p_ba = float(np.mean(sumA <= thr * N))
        p_ab = float(np.mean(sumB > thr * N))
        a = auc(sumA, sumB)
    else:
        p_ba = float(np.mean(sumA > thr * N))
        p_ab = float(np.mean(sumB <= thr * N))
        a = auc(sumB, sumA)
    ber = 0.5 * (p_ba + p_ab)
    se = 0.5 * np.sqrt(p_ba * (1 - p_ba) / npool + p_ab * (1 - p_ab) / npool)
    return p_ba, p_ab, ber, float(a), float(se)


def fmt(x, nd=6):
    return f"{x:.{nd}f}" if isinstance(x, (float, np.floating)) else str(x)


def write_csv(name, rows):
    with open(os.path.join(DATA, name), 'w') as fh:
        fh.write("\n".join(rows) + "\n")


def section_control():
    """Exact reproduction of X3 run_cell('O2', 0.082, 0.0) with its seed."""
    sigma_d, z = 0.082, 0.0
    rng = np.random.default_rng(1234 + int(1000 * sigma_d) + int(1e4 * z))
    sn = sigma_d / DEPTH_REF
    qA = q_vector(Q_A)
    alts = np.hstack([np.tile(Q_PRE_N, (Q_B.shape[0], 1)), Q_B])
    k = int(np.argmin(np.abs(F_GRID - (F0 + z))))
    YA = generate(qA, sn, NREP, rng)
    YB = generate(alts[k], sn, NREP, rng)
    rA = classify(YA, qA, alts, sn, 'O2')
    rB = classify(YB, qA, alts, sn, 'O2')
    ber = 0.5 * (float(rA['call_alt'].mean()) + float(1 - rB['call_alt'].mean()))
    # second control: X3 family.csv cell (sigma 0.082, T true 5, z 0, T profiled)
    rng = np.random.default_rng(909 + int(1000 * sigma_d) + int(1e4 * z) + int(5))
    TFAM = [1.0, 5.0, 10.0, 15.0]
    qfam = [q_vector(profile('pause', T)) for T in TFAM]
    qT = q_vector(np.array(profile('pause', 5.0)))
    alts = np.hstack([np.tile(Q_PRE_N, (Q_B.shape[0], 1)), Q_B])
    k = int(np.argmin(np.abs(F_GRID - (F0 + z))))
    YA = generate(qT, sn, NREP, rng)
    YB = generate(alts[k], sn, NREP, rng)
    rA2 = classify(YA, qfam, alts, sn, 'O2', n_par_null=3, n_par_alt=3)
    rB2 = classify(YB, qfam, alts, sn, 'O2', n_par_null=3, n_par_alt=3)
    ber2 = 0.5 * (float(rA2['call_alt'].mean()) + float(1 - rB2['call_alt'].mean()))
    res = {'x3_published_ber': 0.0598, 'reproduced_ber': ber,
           'within_0.01': abs(ber - 0.0598) <= 0.01,
           'auc': float(auc(rB['score'], rA['score'])), 'nrep': NREP,
           'x3_published_ber_Tprofiled': 0.1688, 'reproduced_ber_Tprofiled': ber2,
           'within_0.01_Tprofiled': abs(ber2 - 0.1688) <= 0.01}
    with open(os.path.join(DATA, 'control.json'), 'w') as fh:
        json.dump(res, fh, indent=2)
    print('control', res)
    return res


def section_loading():
    rng = np.random.default_rng(RNG_SEED + 1)
    rows = ['sigma_D,z,N,N_star,BER,SE,p_BA,p_AB,AUC']
    summary = {}
    for sd in SIGMAS:
        sn = sd / DEPTH_REF
        for z in Z_GRID:
            q_eq = q_vector(dip_profile(F0 + z))
            q_tip = q_vector(tip_profile(z))
            YE = generate(q_eq, sn, NREP, rng)
            YT = generate(q_tip, sn, NREP, rng)
            sE = simple_scores(YE, q_tip, q_eq)   # score favours eq when >0
            sT = simple_scores(YT, q_tip, q_eq)
            nstar = None
            for N in N_POOL:
                p_ba, p_ab, ber, a, se = pooled_ber(sE, sT, N, 0.0, rng, higher_is_A=True)
                if nstar is None and ber <= 0.05:
                    nstar = N
                rows.append(','.join([fmt(sd, 3), fmt(z, 4), str(N),
                                      '' if nstar is None else str(nstar),
                                      fmt(ber, 4), fmt(se, 4), fmt(p_ba, 4), fmt(p_ab, 4), fmt(a, 4)]))
            summary[fmt(z, 4)] = summary.get(fmt(z, 4), {})
            summary[fmt(z, 4)][fmt(sd, 3)] = nstar
            print('loading', sd, z, 'N*', nstar)
    write_csv('loading_power.csv', rows)
    with open(os.path.join(DATA, 'loading_nstar.json'), 'w') as fh:
        json.dump(summary, fh, indent=2)


def section_gesture():
    rng = np.random.default_rng(RNG_SEED + 2)
    rows = ['sigma_D,loading,z,N,N_star,BER,SE,p_BA,p_AB,AUC']
    summary = {}
    for sd in SIGMAS:
        sn = sd / DEPTH_REF
        qA = q_vector(Q_A)
        for loading in ['equilibrated', 'tip_only']:
            alts = EQ_MAT if loading == 'equilibrated' else TIP_MAT
            for z in Z_GRID:
                qB = q_vector(dip_profile(F0 + z)) if loading == 'equilibrated' else q_vector(tip_profile(z))
                YA = generate(qA, sn, NREP, rng)
                YB = generate(qB, sn, NREP, rng)
                sA = family_scores(YA, qA, alts)
                sB = family_scores(YB, qA, alts)
                nstar = None
                for N in N_POOL:
                    p_ba, p_ab, ber, a, se = pooled_ber(sA, sB, N, THR_BIC, rng)
                    if nstar is None and ber <= 0.05:
                        nstar = N
                    rows.append(','.join([fmt(sd, 3), loading, fmt(z, 4), str(N),
                                          '' if nstar is None else str(nstar),
                                          fmt(ber, 4), fmt(se, 4), fmt(p_ba, 4), fmt(p_ab, 4), fmt(a, 4)]))
                summary[f'{loading}|{fmt(sd,3)}|{fmt(z,4)}'] = nstar
                print('gesture', sd, loading, z, 'N*', nstar)
    write_csv('gesture_power.csv', rows)
    with open(os.path.join(DATA, 'gesture_nstar.json'), 'w') as fh:
        json.dump(summary, fh, indent=2)


def _overlap(tip_mat, eq_mat, name):
    """Shape overlap (free gain, O2) and absolute overlap (known gain, O1)."""
    rows = ['z_tip,best_f_eq,rel_residual_O2,best_f_eq_O1,rel_residual_O1']
    best = (1e9, None, None)
    best1 = (1e9, None, None)
    for i, z in enumerate(Z_FINE):
        q = tip_mat[i]
        qm = q.mean()
        ss_y = float(((q - qm) ** 2).sum())
        rr, rr1 = [], []
        for j in range(eq_mat.shape[0]):
            e = eq_mat[j]
            em = e.mean()
            se = float(((e - em) ** 2).sum())
            rr.append((ss_y - float(((q - qm) @ (e - em)) ** 2) / se) / se)
            rr1.append(float(((q - e) ** 2).sum()) / se)
        j = int(np.argmin(rr)); j1 = int(np.argmin(rr1))
        if rr[j] < best[0]:
            best = (rr[j], float(z), float(F_GRID[j]))
        if rr1[j1] < best1[0]:
            best1 = (rr1[j1], float(z), float(F_GRID[j1]))
        if i % 5 == 0:
            rows.append(','.join([fmt(z, 4), fmt(F_GRID[j], 6), fmt(rr[j], 6),
                                  fmt(F_GRID[j1], 6), fmt(rr1[j1], 6)]))
    rows.append(','.join([fmt(best[1], 4), fmt(best[2], 6), fmt(best[0], 6),
                          fmt(best1[2], 6), fmt(best1[0], 6)]))
    write_csv(name, rows)
    print('overlap min', name, 'O2', best, 'O1', best1)
    return best, best1


def section_overlap():
    b_post = _overlap(TIP_POST, EQ_POST, 'overlap_post.csv')
    b_full = _overlap(TIP_MAT, EQ_MAT, 'overlap_full.csv')
    with open(os.path.join(DATA, 'overlap_min.json'), 'w') as fh:
        json.dump({'post_only': {'O2': {'min_rel_residual': b_post[0][0], 'z_tip': b_post[0][1], 'f_eq': b_post[0][2]},
                                 'O1': {'min_rel_residual': b_post[1][0], 'z_tip': b_post[1][1], 'f_eq': b_post[1][2]}},
                   'full_profile': {'O2': {'min_rel_residual': b_full[0][0], 'z_tip': b_full[0][1], 'f_eq': b_full[0][2]},
                                    'O1': {'min_rel_residual': b_full[1][0], 'z_tip': b_full[1][1], 'f_eq': b_full[1][2]}}},
                  fh, indent=2)


def section_explore():
    """Post hoc: loading power exactly at the O2 collision (z = 0.176)."""
    rng = np.random.default_rng(RNG_SEED + 9)
    rows = ['sigma_D,z,N,BER,SE,p_BA,p_AB,AUC']
    for sd in SIGMAS:
        sn = sd / DEPTH_REF
        z = 0.176
        q_eq = q_vector(dip_profile(F0 + z))
        q_tip = q_vector(tip_profile(z))
        YE = generate(q_eq, sn, NREP, rng)
        YT = generate(q_tip, sn, NREP, rng)
        sE = simple_scores(YE, q_tip, q_eq)
        sT = simple_scores(YT, q_tip, q_eq)
        for N in N_POOL:
            p_ba, p_ab, ber, a, se = pooled_ber(sE, sT, N, 0.0, rng, higher_is_A=True)
            rows.append(','.join([fmt(sd, 3), fmt(z, 4), str(N), fmt(ber, 4), fmt(se, 4),
                                  fmt(p_ba, 4), fmt(p_ab, 4), fmt(a, 4)]))
            print('explore', sd, z, N, ber)
    write_csv('loading_explore.csv', rows)


def section_gesture_z_known():
    """Secondary condition promised in the pre-registration: z known (mass)."""
    rng = np.random.default_rng(RNG_SEED + 3)
    rows = ['sigma_D,loading,z,N,BER,SE,p_BA,p_AB,AUC']
    for sd in SIGMAS:
        sn = sd / DEPTH_REF
        qA = q_vector(Q_A)
        for loading in ['equilibrated', 'tip_only']:
            for z in Z_GRID:
                qB = q_vector(dip_profile(F0 + z)) if loading == 'equilibrated' else q_vector(tip_profile(z))
                YA = generate(qA, sn, NREP, rng)
                YB = generate(qB, sn, NREP, rng)
                sA = simple_scores(YA, qA, qB)
                sB = simple_scores(YB, qA, qB)
                for N in N_POOL:
                    p_ba, p_ab, ber, a, se = pooled_ber(sA, sB, N, 0.0, rng)
                    rows.append(','.join([fmt(sd, 3), loading, fmt(z, 4), str(N), fmt(ber, 4),
                                          fmt(se, 4), fmt(p_ba, 4), fmt(p_ab, 4), fmt(a, 4)]))
    write_csv('gesture_z_known.csv', rows)


def section_states():
    """Tip and upper fill fractions for the histories that collide."""
    from inkmodel import pause
    pre = prep()
    out = {'pre': {'x': pre[0], 'y': pre[1], 'total': pre[0] * P_TIP + pre[1] * (1 - P_TIP)}}
    out['pause_5s'] = dict(zip(['x', 'y', 'total'], list(pause(pre, 5.0)) + [None]))
    for z in [0.0569, 0.176]:
        x = min(1.0, pre[0] + z / P_TIP)
        out[f'tip_only_z{z}'] = {'x': x, 'y': pre[1], 'total': x * P_TIP + pre[1] * (1 - P_TIP)}
        f = F0 + z
        out[f'equilibrated_z{z}'] = {'x': f, 'y': f, 'total': f}
    out['pause_5s']['total'] = out['pause_5s']['x'] * P_TIP + out['pause_5s']['y'] * (1 - P_TIP)
    with open(os.path.join(DATA, 'tip_states.json'), 'w') as fh:
        json.dump(out, fh, indent=2)
    print('states', out)


SECTIONS = {'control': section_control, 'loading': section_loading,
            'gesture': section_gesture, 'gesture_z': section_gesture_z_known,
            'overlap': section_overlap, 'explore': section_explore,
            'states': section_states}

if __name__ == '__main__':
    names = sys.argv[1:] or list(SECTIONS)
    for name in names:
        SECTIONS[name]()
