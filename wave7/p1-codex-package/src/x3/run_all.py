"""Run the X3 experiments and write data/x3 tables.

Contribution to alxbouchard/voynich-research, extending
research/2026-12-16-physique-de-la-plume/ (2026-12-16).

Usage: python3 src/run_all.py [section ...]
Sections: port shape main ablation family mult tiponly controls verdict
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', '..', 'data', 'x3')
os.makedirs(DATA, exist_ok=True)

from inkmodel import (C, K, Q0, SPEED, pause, prep, profile, stroke_bins,
                      total)
from classify import (DEPTH_REF, F0, F_GRID, NB, PRE, Q_A, Q_A_N, Q_B, Q_PRE_N,
                      Q_SCALE, auc, classify, dip_profile, generate, q_vector,
                      rss_free, rss_free_many)

NREP = 2000
SIGMA_D = [0.011, 0.03, 0.05, 0.082]
SIGMA_N = [s / DEPTH_REF for s in SIGMA_D]
Z_GRID = [0.0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069, 0.2569]
CAP_NL = C * 1000.0


def f_of(z):
    return F0 + z


def alt_index(z):
    return int(np.argmin(np.abs(F_GRID - f_of(z))))


def fmt(x, nd=6):
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def write_csv(name, rows):
    path = os.path.join(DATA, name)
    with open(path, 'w') as fh:
        fh.write("\n".join(rows) + "\n")
    print("wrote", path)


# --------------------------------------------------------------------------
def section_port():
    pre = prep()
    rested = pause(pre, 5.0)
    qA = profile('pause', 5.0)
    q0 = profile('pause', 0.0)
    qF = profile('dip', 1.0)
    cum = np.cumsum(np.array(qA) - np.array(q0)) * 5.0
    checks = {
        'pre_tip': [pre[0], 0.3921168668],
        'pre_upper': [pre[1], 0.9186034938],
        'pre_total': [total(pre), 0.7431079515],
        'rest_tip': [rested[0], 0.5676124092],
        'rest_upper': [rested[1], 0.8308557226],
        'rest_total': [total(rested), 0.7431079515],
        'bin0_rest_nL': [qA[0] * 5, 20.7989816843],
        'bin0_zero_nL': [q0[0] * 5, 14.9353461102],
        'bin0_full_nL': [qF[0] * 5, 35.8798707579],
        'cum_excess_100mm_nL': [cum[-1], 11.4302510257],
        'max_cum_excess_nL': [cum.max(), 15.6420499097],
        'bin70_75_diff_nL': [(qA[14] - q0[14]) * 5, -0.3990041138],
    }
    out = {}
    ok = True
    for k, (got, want) in checks.items():
        good = bool(abs(float(got) - want) < 2e-9)
        ok &= good
        out[k] = {'got': float(got), 'expected': want, 'ok': good}
    out['all_ok'] = bool(ok)
    with open(os.path.join(DATA, 'port_check.json'), 'w') as fh:
        json.dump(out, fh, indent=2)
    print("port check all_ok =", ok)
    assert ok, "port does not reproduce the other project's tables"


# --------------------------------------------------------------------------
def shape_stats(q, base):
    q = np.asarray(q)
    diff = (q - base) * 5.0            # nL per 5 mm bin
    cum = np.cumsum(diff)
    sign = np.where(np.diff(np.sign(diff)) != 0)[0]
    return {
        'max_cum_nL': float(cum.max()),
        'argmax_mm': float(5 * (int(np.argmax(cum)) + 1)),
        'cum_100_nL': float(cum[-1]),
        'min_local_nL': float(diff.min()),
        'argmin_local_mm': float(5 * int(np.argmin(diff))),
        'first_sign_change_mm': float(5 * (int(sign[0]) + 1)) if len(sign) else float('nan'),
    }


def shape_distances():
    """Noiseless separability of H_A(5 s) from each B(f), O2 and O1."""
    fullA = q_vector(Q_A)
    out = []
    for j, f in enumerate(F_GRID):
        fullB = np.concatenate([Q_PRE_N, Q_B[j]])
        # O2: relative residual after best free gain+offset fit of A by B
        yp = fullA - fullA.mean()
        qp = fullB - fullB.mean()
        corr2 = (yp @ qp) ** 2 / ((yp @ yp) * (qp @ qp))
        d_o2 = float(np.sqrt(max(0.0, 1 - corr2)))
        # O1: known gain, zero offset
        d_o1 = float(np.linalg.norm(fullA - fullB) / np.linalg.norm(fullA))
        out.append((f, d_o2, d_o1))
    return np.array(out)


def section_shape():
    base = np.array(profile('pause', 0.0))
    rows = ['history,f,rest_s,max_cum_nL,argmax_mm,cum_100_nL,min_local_nL,argmin_local_mm,first_sign_change_mm,d_o2,d_o1']
    dist = shape_distances()
    for T in [0.0, 1.0, 5.0, 10.0, 15.0]:
        q = np.array(profile('pause', T))
        s = shape_stats(q, base)
        rows.append(",".join(['pause', '', fmt(T, 1), fmt(s['max_cum_nL']), fmt(s['argmax_mm'], 1),
                              fmt(s['cum_100_nL']), fmt(s['min_local_nL']), fmt(s['argmin_local_mm'], 1),
                              fmt(s['first_sign_change_mm'], 1), '', '']))
    for j, f in enumerate(F_GRID):
        if abs(f - F0) > 1e-9 and min(abs(f - g) for g in [0.75, 0.775, 0.80, 0.85, 0.90, 0.95, 1.0]) > 0.0005:
            continue
        q = np.array(dip_profile(f))
        s = shape_stats(q, base)
        rows.append(",".join(['dip', fmt(f), '', fmt(s['max_cum_nL']), fmt(s['argmax_mm'], 1),
                              fmt(s['cum_100_nL']), fmt(s['min_local_nL']), fmt(s['argmin_local_mm'], 1),
                              fmt(s['first_sign_change_mm'], 1), fmt(dist[j, 1]), fmt(dist[j, 2])]))
    write_csv('shape_summary.csv', rows)
    jmin_o2 = int(np.argmin(dist[:, 1]))
    jmin_o1 = int(np.argmin(dist[:, 2]))
    summary = {
        'd_o2_min': float(dist[jmin_o2, 1]), 'd_o2_argmin_f': float(dist[jmin_o2, 0]),
        'd_o1_min': float(dist[jmin_o1, 2]), 'd_o1_argmin_f': float(dist[jmin_o1, 0]),
        'note': 'noiseless shape distance of H_A(5 s) to the nearest dip profile',
    }
    with open(os.path.join(DATA, 'shape_distance.json'), 'w') as fh:
        json.dump(summary, fh, indent=2)
    print(summary)


# --------------------------------------------------------------------------
def run_cell(obs, sigma_d, z, kind='additive', nrep=NREP, seed=1234):
    rng = np.random.default_rng(seed + int(1000 * sigma_d) + int(1e4 * z))
    sn = sigma_d / DEPTH_REF
    k = alt_index(z)
    qA = q_vector(Q_A)
    # alternatives: full profile for every f
    alts = np.hstack([np.tile(Q_PRE_N, (Q_B.shape[0], 1)), Q_B])
    YA = generate(qA, sn, nrep, rng, kind)
    YB = generate(alts[k], sn, nrep, rng, kind)
    resA = classify(YA, qA, alts, sn, obs)
    resB = classify(YB, qA, alts, sn, obs)
    p_ba = float(resA['call_alt'].mean())
    p_ab = float(1 - resB['call_alt'].mean())
    ber = 0.5 * (p_ba + p_ab)
    a = auc(resB['score'], resA['score'])
    fhA = F_GRID[resA['which']]
    fhB = F_GRID[resB['which']]
    return {'p_ba': p_ba, 'p_ab': p_ab, 'ber': ber, 'auc': float(a),
            'fhat_A': float(fhA.mean()), 'fhat_B': float(fhB.mean()),
            'fhat_A_frac_at_bound': float(np.mean(np.isclose(fhA, F0)))}


MAIN = []


def section_main():
    rows = ['obs,sigma_D,sigma_rel,z,f,added_nL,p_BA,p_AB,BER,AUC,fhat_A_mean,fhat_B_mean,fhat_A_frac_bound']
    global MAIN
    MAIN = []
    for obs in ['O2', 'O1']:
        for sd in SIGMA_D:
            for z in Z_GRID:
                r = run_cell(obs, sd, z)
                r.update({'obs': obs, 'sigma_D': sd, 'z': z})
                MAIN.append(r)
                rows.append(",".join([obs, fmt(sd, 3), fmt(sd / DEPTH_REF, 4), fmt(z, 4),
                                      fmt(f_of(z), 6), fmt(z * CAP_NL, 2),
                                      fmt(r['p_ba'], 4), fmt(r['p_ab'], 4), fmt(r['ber'], 4),
                                      fmt(r['auc'], 4), fmt(r['fhat_A'], 4), fmt(r['fhat_B'], 4),
                                      fmt(r['fhat_A_frac_at_bound'], 3)]))
                print(rows[-1])
    write_csv('error_rates.csv', rows)


# --------------------------------------------------------------------------
def section_ablation():
    rows = ['sigma_D,window,z,BER,AUC,p_BA,p_AB']
    windows = {'early': slice(5, 10), 'late': slice(10, 25), 'full': slice(0, 25)}
    for sd in [0.03, 0.05, 0.082]:
        sn = sd / DEPTH_REF
        for name, sl in windows.items():
            for z in Z_GRID:
                rng = np.random.default_rng(77 + int(1000 * sd) + int(1e4 * z))
                k = alt_index(z)
                qA = q_vector(Q_A)[sl]
                alts = np.hstack([np.tile(Q_PRE_N, (Q_B.shape[0], 1)), Q_B])[:, sl]
                YA = generate(q_vector(Q_A), sn, NREP, rng)[:, sl]
                YB = generate(np.hstack([Q_PRE_N, Q_B[k]]), sn, NREP, rng)[:, sl]
                resA = classify(YA, qA, alts, sn, 'O2')
                resB = classify(YB, qA, alts, sn, 'O2')
                p_ba = float(resA['call_alt'].mean())
                p_ab = float(1 - resB['call_alt'].mean())
                rows.append(",".join([fmt(sd, 3), name, fmt(z, 4), fmt(0.5 * (p_ba + p_ab), 4),
                                      fmt(auc(resB['score'], resA['score']), 4),
                                      fmt(p_ba, 4), fmt(p_ab, 4)]))
    write_csv('ablation.csv', rows)


# --------------------------------------------------------------------------
def section_family():
    rows = ['sigma_D,T_true,z,p_BA,p_AB,BER,AUC']
    TFAM = [1.0, 5.0, 10.0, 15.0]
    qfam = [q_vector(profile('pause', T)) for T in TFAM]
    for sd in [0.03, 0.05, 0.082]:
        sn = sd / DEPTH_REF
        for T in [5.0, 10.0]:
            qT = q_vector(np.array(profile('pause', T)))
            alts = np.hstack([np.tile(Q_PRE_N, (Q_B.shape[0], 1)), Q_B])
            for z in Z_GRID:
                rng = np.random.default_rng(909 + int(1000 * sd) + int(1e4 * z) + int(T))
                k = alt_index(z)
                YA = generate(qT, sn, NREP, rng)
                YB = generate(alts[k], sn, NREP, rng)
                resA = classify(YA, qfam, alts, sn, 'O2', n_par_null=3, n_par_alt=3)
                resB = classify(YB, qfam, alts, sn, 'O2', n_par_null=3, n_par_alt=3)
                p_ba = float(resA['call_alt'].mean())
                p_ab = float(1 - resB['call_alt'].mean())
                rows.append(",".join([fmt(sd, 3), fmt(T, 1), fmt(z, 4), fmt(p_ba, 4),
                                      fmt(p_ab, 4), fmt(0.5 * (p_ba + p_ab), 4),
                                      fmt(auc(resB['score'], resA['score']), 4)]))
    write_csv('family.csv', rows)


# --------------------------------------------------------------------------
def section_mult():
    rows = ['sigma_log,z,p_BA,p_AB,BER,AUC']
    for sl in [0.076, 0.127, 0.209]:
        for z in Z_GRID:
            r = run_cell('O2', sl * DEPTH_REF, z, kind='multiplicative')
            rows.append(",".join([fmt(sl, 3), fmt(z, 4), fmt(r['p_ba'], 4), fmt(r['p_ab'], 4),
                                  fmt(r['ber'], 4), fmt(r['auc'], 4)]))
    write_csv('multiplicative.csv', rows)


# --------------------------------------------------------------------------
def section_tiponly():
    rows = ['sigma_D,z,p_BA,p_AB,BER,AUC']
    for sd in [0.03, 0.05, 0.082]:
        sn = sd / DEPTH_REF
        alts = np.hstack([np.tile(Q_PRE_N, (Q_B.shape[0], 1)), Q_B])
        for z in Z_GRID:
            rng = np.random.default_rng(555 + int(1000 * sd) + int(1e4 * z))
            qT = q_vector(np.array(dip_profile(f_of(z), tip_only=True, added=z)))
            qA = q_vector(Q_A)
            YA = generate(qA, sn, NREP, rng)
            YB = generate(qT, sn, NREP, rng)
            resA = classify(YA, qA, alts, sn, 'O2')
            resB = classify(YB, qA, alts, sn, 'O2')
            p_ba = float(resA['call_alt'].mean())
            p_ab = float(1 - resB['call_alt'].mean())
            rows.append(",".join([fmt(sd, 3), fmt(z, 4), fmt(p_ba, 4), fmt(p_ab, 4),
                                  fmt(0.5 * (p_ba + p_ab), 4),
                                  fmt(auc(resB['score'], resA['score']), 4)]))
    write_csv('tip_only.csv', rows)


# --------------------------------------------------------------------------
def section_controls():
    out = {}
    sn = 0.05 / DEPTH_REF
    qA = q_vector(Q_A)
    alts = np.hstack([np.tile(Q_PRE_N, (Q_B.shape[0], 1)), Q_B])
    # 1. full refill positive control (already in main, recompute compactly)
    rng = np.random.default_rng(2024)
    YF = generate(alts[-1], sn, NREP, rng)
    resF = classify(YF, qA, alts, sn, 'O2')
    out['full_refill_call_B_rate_sigma0.05'] = float(resF['call_alt'].mean())
    # 2. null control A vs A
    rng = np.random.default_rng(2025)
    Y1 = generate(qA, sn, NREP, rng)
    Y2 = generate(qA, sn, NREP, rng)
    r1 = classify(Y1, qA, alts, sn, 'O2')
    r2 = classify(Y2, qA, alts, sn, 'O2')
    out['null_BER'] = float(0.5 * (r1['call_alt'].mean() + 1 - r2['call_alt'].mean()))
    out['null_FPR'] = float(r1['call_alt'].mean())
    # 3. no-exchange pause (lambda=0)
    pre = prep()
    state = pre
    _, dep_noex = stroke_bins(state, 100.0, 5.0, lam=0.0)
    qN = q_vector(np.array(dep_noex))
    rng = np.random.default_rng(2026)
    YN = generate(qN, sn, NREP, rng)
    rN = classify(YN, qA, alts, sn, 'O2')
    out['no_exchange_call_B_rate'] = float(rN['call_alt'].mean())
    # 4. one-reservoir rival, rate x 1.5, same starting total
    z0 = total(pre)
    s_mm = np.arange(5, 105, 5.0)
    q_rival = z0 * np.exp(-1.5 * K * s_mm / SPEED) * Q0
    rng = np.random.default_rng(2027)
    YR = generate(q_vector(q_rival), sn, NREP, rng)
    rR = classify(YR, qA, alts, sn, 'O2')
    out['rival_1p5x_call_B_rate'] = float(rR['call_alt'].mean())
    out['rival_1p5x_mean_fhat'] = float(F_GRID[rR['which']].mean())
    out['rival_1p5x_det_best_f'] = float(F_GRID[np.argmin([rss_free(q_vector(q_rival), q) for q in alts])])
    out['no_exchange_det_best_f'] = float(F_GRID[np.argmin([rss_free(qN, q) for q in alts])])
    out['sigma_D'] = 0.05
    with open(os.path.join(DATA, 'controls.json'), 'w') as fh:
        json.dump(out, fh, indent=2)
    print(out)


# --------------------------------------------------------------------------
def section_verdict():
    if MAIN:
        rows_in = MAIN
    else:
        import csv as _csv
        rows_in = []
        with open(os.path.join(DATA, 'error_rates.csv')) as fh:
            for row in _csv.DictReader(fh):
                rows_in.append({'obs': row['obs'], 'sigma_D': float(row['sigma_D']),
                                'z': float(row['z']), 'ber': float(row['BER'])})
    main = {(m['obs'], m['sigma_D'], m['z']): m for m in rows_in}
    verdict = {}
    for obs in ['O2', 'O1']:
        for sd in SIGMA_D:
            zstar = None
            for z in Z_GRID:
                m = main.get((obs, sd, z))
                if m and m['ber'] <= 0.05:
                    zstar = z
                    break
            share = None if zstar is None else zstar / 0.2569
            if zstar is None:
                label = 'not identifiable'
            elif zstar <= 0.0051:
                label = 'identifiable'
            elif zstar <= 0.0257:
                label = 'partially identifiable'
            else:
                label = 'not identifiable'
            verdict[f"{obs}_sigma{sd}"] = {'z_star': zstar, 'share_of_refill_family': share,
                                          'verdict': label}
    with open(os.path.join(DATA, 'verdict.json'), 'w') as fh:
        json.dump(verdict, fh, indent=2)
    print(json.dumps(verdict, indent=2))


SECTIONS = {'port': section_port, 'shape': section_shape, 'main': section_main,
            'ablation': section_ablation, 'family': section_family,
            'mult': section_mult, 'tiponly': section_tiponly,
            'controls': section_controls, 'verdict': section_verdict}

if __name__ == '__main__':
    wanted = sys.argv[1:] or list(SECTIONS)
    for name in wanted:
        print('==', name, '==')
        SECTIONS[name]()
