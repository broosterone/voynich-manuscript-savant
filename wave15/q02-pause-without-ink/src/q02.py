"""Q02 - pause without added ink: text-only closure of the measurement question.

Sections
  port       reproduce the published reference values (wave6 X3 + ESSAI.md)
  structure  P1 proportionality, P2 ratios 4:6:7 and lambda recovery, P3 crossing
  dip        P4 flat duration dependence of an equilibrated dip
  mass       P6 absolute-charge channel
  power      P7 matched-filter precision required from a deposit-only bench
  multi      P5 joint 3-duration classifier (Monte Carlo)
  controls   multi-duration controls

Model: two-compartment linear exchange, generalized here to arbitrary tip share p
and exchange rate lambda (same matrix-exponential formula as inkmodel.move).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
os.makedirs(DATA, exist_ok=True)
sys.path.insert(0, HERE)

from inkmodel import (C, K, LAMBDA, P_TIP, Q0, SPEED, dip_equilibrated, move,
                      pause, prep, pre_profile, profile, stroke_bins, total)

LN2 = math.log(2.0)
BIN = 5.0
LENGTH = 100.0
NB = int(LENGTH / BIN)
PRE = np.array(pre_profile())            # 5 pre-event bins, nL/mm
F0 = total(prep())                       # 0.7431079515
CAP_NL = C * 1000.0

# ------------------------------------------------------------------ helpers
def write_json(name, obj):
    with open(os.path.join(DATA, name), 'w') as fh:
        json.dump(obj, fh, indent=2)
    print('wrote', name)


def write_csv(name, header, rows):
    with open(os.path.join(DATA, name), 'w') as fh:
        fh.write(','.join(header) + '\n')
        for r in rows:
            fh.write(','.join(str(x) for x in r) + '\n')
    print('wrote', name)


def move_g(state, time, p, lam, touch=True, k=K):
    """Two-compartment evolution for arbitrary p, lambda (same formula as inkmodel.move)."""
    x, y = state
    a = -(1 - p) * lam - (k if touch else 0.0) / p
    b = (1 - p) * lam
    c = p * lam
    d = -p * lam
    m = (a + d) / 2
    h = math.hypot((a - d) / 2, math.sqrt(b * c))
    if h == 0:
        return (x, y)
    up, lo = m + h, m - h
    g = (math.exp(up * time) - math.exp(lo * time)) / (2 * h)
    return (x * math.exp(lo * time) + g * ((a - lo) * x + b * y),
            y * math.exp(lo * time) + g * (c * x + (d - lo) * y))


def total_g(state, p):
    return p * state[0] + (1 - p) * state[1]


def prep_g(p, lam, length=25.0):
    state = (1.0, 1.0)
    for _ in range(int(round(length * 10))):
        state = move_g(state, 0.1 / SPEED, p, lam, True)
    return state


def stroke_g(state, length, p, lam, bin_mm=BIN, speed=SPEED, touch=True):
    n = int(round(length / bin_mm))
    ds = length / n
    deps = []
    for _ in range(n):
        start = state
        state = move_g(state, ds / speed, p, lam, touch)
        deps.append((total_g(start, p) - total_g(state, p)) * C / ds * 1000.0)
    return state, deps


def profile_g(pre, p, lam, event, param, length=LENGTH, bin_mm=BIN):
    if event == 'pause':
        state = move_g(pre, param, p, lam, touch=False)
    elif event == 'dip':
        state = (param, param)
    else:
        raise ValueError(event)
    _, deps = stroke_g(state, length, p, lam, bin_mm)
    return np.array(deps)


def fine_diff(pre, p, lam, T, ds=0.01, length=LENGTH):
    """Difference against the uninterrupted continuation on a fine grid, and s axis."""
    n = int(round(length / ds))
    d0 = np.array(stroke_g(pre, length, p, lam, ds)[1])
    if T == 0:
        return np.arange(n) * ds, np.zeros(n)
    st = move_g(pre, T, p, lam, touch=False)
    dT = np.array(stroke_g(st, length, p, lam, ds)[1])
    return np.arange(n) * ds, dT - d0


def first_crossing(s, diff):
    """First positive-to-negative zero crossing, linearly interpolated."""
    pos = diff > 0
    for i in range(1, len(diff)):
        if pos[i - 1] and not pos[i]:
            a, b = diff[i - 1], diff[i]
            return float(s[i - 1] + (s[i] - s[i - 1]) * a / (a - b))
    return float('nan')


# ------------------------------------------------------------------- port
def section_port():
    pre = prep()
    rested = pause(pre, 5.0)
    qA = np.array(profile('pause', 5.0))
    q0 = np.array(profile('pause', 0.0))
    qF = np.array(profile('dip', 1.0))
    cum = np.cumsum(qA - q0) * BIN
    checks = {
        'pre_tip': (pre[0], 0.3921168668),
        'pre_upper': (pre[1], 0.9186034938),
        'pre_total': (total(pre), 0.7431079515),
        'rest_tip': (rested[0], 0.5676124092),
        'rest_upper': (rested[1], 0.8308557226),
        'rest_total': (total(rested), 0.7431079515),
        'bin0_rest_nL': (qA[0] * BIN, 20.7989816843),
        'bin0_zero_nL': (q0[0] * BIN, 14.9353461102),
        'bin0_full_nL': (qF[0] * BIN, 35.8798707579),
        'cum_excess_100mm_nL': (cum[-1], 11.4302510257),
        'max_cum_excess_nL': (cum.max(), 15.6420499097),
        'bin70_75_diff_nL': ((qA[14] - q0[14]) * BIN, -0.3990041138),
        # ESSAI.md section 3 numbers
        'essai_bin70_75_rest_nL': (qA[14] * BIN, 6.668),
        'essai_bin70_75_zero_nL': (q0[14] * BIN, 7.067),
        'essai_rel_margin_70_75': (abs(qA[14] - q0[14]) / (qA[14] + q0[14]), 0.02905),
        'essai_rel_margin_bin0': (abs(qA[0] - q0[0]) / (qA[0] + q0[0]), 0.1641),
    }
    out = {}
    ok = True
    for k, (got, want) in checks.items():
        good = bool(abs(float(got) - want) < 2e-9) if not k.startswith('essai') else bool(abs(float(got) - want) < 6e-4)
        ok &= good
        out[k] = {'got': float(got), 'expected': want, 'ok': good}
    out['all_ok'] = bool(ok)
    write_json('port_check.json', out)
    print('port all_ok =', ok)
    assert ok, 'port does not reproduce the published values'


# -------------------------------------------------------------- structure
P_GRID = [1 / 5, 1 / 3, 1 / 2]
LAM_GRID = [LN2 / 10, LN2 / 5, LN2 / 2.5]
T_GRID = [1.0, 5.0, 10.0, 15.0]


def section_structure():
    # ---- P1 proportionality and P2 ratios
    p1_rows = []
    p1_ok = True
    p2_rows = []
    p2_ok = True
    for p in P_GRID:
        for lam in LAM_GRID:
            pre = prep_g(p, lam)
            D0 = profile_g(pre, p, lam, 'pause', 0.0)
            Deq = profile_g(pre, p, lam, 'pause', 2000.0)
            ref = Deq - D0
            ref_max = np.max(np.abs(ref))
            for T in T_GRID:
                DT = profile_g(pre, p, lam, 'pause', T)
                ratio = 1 - math.exp(-lam * T)
                dev = np.max(np.abs(DT - D0 - ratio * ref)) / ref_max
                p1_ok &= dev <= 1e-10
                p1_rows.append([p, lam, T, ratio, dev, dev <= 1e-10])
            if abs(lam - LAMBDA) < 1e-12:
                amp = {T: np.max(np.abs(profile_g(pre, p, lam, 'pause', T) - D0)) for T in (5.0, 10.0, 15.0)}
                r1 = amp[5.0] / amp[10.0]
                r2 = amp[10.0] / amp[15.0]
                r3 = amp[5.0] / amp[15.0]
                u = amp[10.0] / amp[5.0] - 1.0
                lam_hat = -math.log(u) / 5.0 if u > 0 else float('nan')
                good = (abs(r1 - 2 / 3) <= 1e-10 and abs(r2 - 6 / 7) <= 1e-10
                        and abs(r3 - 4 / 7) <= 1e-10 and abs(lam_hat - LAMBDA) <= 1e-8)
                p2_ok &= good
                p2_rows.append([p, r1, r2, r3, lam_hat, good])
    write_csv('p1_proportionality.csv',
              ['p', 'lambda', 'T', 'predicted_ratio', 'max_dev_over_ref', 'pass'], p1_rows)
    write_csv('p2_ratios.csv',
              ['p', 'A5_over_A10', 'A10_over_A15', 'A5_over_A15', 'lambda_hat', 'pass'], p2_rows)

    # ---- P3 crossing invariance
    p3_rows = []
    p3_ok = True
    for p in P_GRID:
        for lam in LAM_GRID:
            pre = prep_g(p, lam)
            cr = {}
            for T in T_GRID:
                s, diff = fine_diff(pre, p, lam, T)
                cr[T] = first_crossing(s, diff)
            dev = max(abs(cr[T] - cr[5.0]) for T in T_GRID)
            p3_ok &= dev <= 0.02
            p3_rows.append([p, lam, cr[1.0], cr[5.0], cr[10.0], cr[15.0], dev, dev <= 0.02])
    crossings = [r[3] for r in p3_rows]
    port_ok = abs(crossings[4] - 37.007) <= 0.02   # p=1/3, lam=ln2/5 is the 5th cell
    spread = max(crossings) - min(crossings)
    p3_ok &= port_ok and spread >= 1.0
    write_csv('p3_crossing.csv',
              ['p', 'lambda', 's_star_T1', 's_star_T5', 's_star_T10', 's_star_T15',
               'max_dev_mm', 'pass'], p3_rows)
    write_json('structure_summary.json', {
        'P1_pass': bool(p1_ok), 'P2_pass': bool(p2_ok), 'P3_pass': bool(p3_ok),
        'P3_port_37.007_ok': bool(port_ok), 'P3_crossing_range_mm': [min(crossings), max(crossings)],
        'P3_spread_mm': spread, 'P3_tolerance_mm': 0.02})
    print('P1', p1_ok, 'P2', p2_ok, 'P3', p3_ok, 'spread', round(spread, 3))


# -------------------------------------------------------------------- dip
def section_dip():
    rows = []
    ok = True
    for f in [F0, 0.75, 0.775, 0.8]:
        pre = prep()
        profs = {}
        for T in [0.0] + T_GRID:
            st = move_g(pre, T, P_TIP, LAMBDA, touch=False)
            st = (f, f)  # dip equilibrates both compartments
            _, deps = stroke_g(st, LENGTH, P_TIP, LAMBDA)
            profs[T] = np.array(deps)
        Dref = profile_g(pre, P_TIP, LAMBDA, 'pause', 0.0)  # uninterrupted continuation
        scale = np.max(np.abs(profs[5.0]))
        maxdev = max(np.max(np.abs(profs[T] - profs[T2])) for T in profs for T2 in profs)
        amps = {T: np.max(np.abs(profs[T] - Dref)) for T in T_GRID}
        ratios = [amps[5.0] / amps[5.0], amps[10.0] / amps[5.0], amps[15.0] / amps[5.0]]
        gap = min(abs(np.array(ratios) - np.array([0.5, 0.75, 0.875])))
        good = (maxdev <= 1e-12 * scale) and all(abs(r - 1) <= 1e-12 for r in ratios) and gap >= 0.124
        ok &= good
        rows.append([f, maxdev / scale, ratios[0], ratios[1], ratios[2], gap, good])
    write_csv('p4_dip_duration.csv',
              ['f', 'max_dev_over_scale', 'r5', 'r10', 'r15', 'min_gap_to_exchange', 'pass'], rows)
    write_json('dip_summary.json', {'P4_pass': bool(ok)})
    print('P4', ok)


# ------------------------------------------------------------------- mass
def section_mass():
    cons = []
    for p in P_GRID:
        for lam in LAM_GRID:
            pre = prep_g(p, lam)
            m0 = total_g(pre, p)
            for T in T_GRID:
                mt = total_g(move_g(pre, T, p, lam, touch=False), p)
                cons.append(abs(mt - m0) / (m0 * 0 + 1) / 1.0)
    max_conservation = float(max(cons))  # absolute change, in units of C (states are fill fractions)
    max_conservation_C = max_conservation
    z_grid = [0.0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069, 0.2569]
    x3_added = [0.00, 3.35, 15.47, 27.59, 51.83, 76.07, 100.31, 124.55]
    rows = []
    ok = True
    for z, ref in zip(z_grid, x3_added):
        f = F0 + z
        added = (f - F0) * CAP_NL
        if z == 0:
            good = added == 0
        else:
            good = abs(added - ref) <= 0.01
        ok &= good
        rows.append([z, f, added, ref, added / 3.0, good])
    write_csv('p6_mass.csv',
              ['z', 'f', 'added_nL', 'x3_table_nL', 'sigmaM_max_nL_for_3sigma', 'pass'], rows)
    write_json('mass_summary.json', {
        'max_pause_charge_change_fraction_of_C': float(max_conservation_C),
        'pause_conservation_pass': bool(max_conservation_C <= 1e-15),
        'dip_addition_pass': bool(ok),
        'note': '1 nL of ink of density 1 g/mL weighs 1 microgram'})
    print('pause conservation', max_conservation_C, 'dip', ok)


# ------------------------------------------------------------------ power
def section_power():
    pre = prep()
    q0 = np.array(profile('pause', 0.0))
    q5 = np.array(profile('pause', 5.0))
    mean5 = q5.mean()

    def perp(delta):
        X = np.column_stack([np.ones_like(q0), q0])
        beta, *_ = np.linalg.lstsq(X, delta, rcond=None)
        return delta - X @ beta

    norms = {}
    for T in T_GRID:
        norms[T] = float(np.linalg.norm(perp(np.array(profile('pause', T)) - q0)))
    z95 = 1.6448536269514722
    z80 = 0.8416212335729143
    need = z95 + z80
    req = {T: norms[T] / (mean5 * need) for T in T_GRID}
    snr_joint = math.sqrt(sum(norms[T] ** 2 for T in (5.0, 10.0, 15.0)))
    req_joint = snr_joint / (mean5 * need)
    ratio = req_joint / req[5.0]
    ok = abs(ratio - 2.5125) <= 0.01
    rows = [[T, norms[T], req[T]] for T in T_GRID]
    rows.append(['joint_5_10_15', snr_joint, req_joint])
    write_csv('p7_power.csv', ['design', 'signal_norm_nL_per_mm', 'sigma_rel_for_80pct_power'], rows)
    write_json('power_summary.json', {
        'sigma_rel_5s': req[5.0], 'sigma_rel_15s': req[15.0], 'sigma_rel_joint': req_joint,
        'joint_over_single_ratio': ratio, 'predicted_ratio': 2.5125, 'P7_pass': bool(ok),
        'd5_central_sigma_rel': 0.127, 'd5_pessimistic_sigma_rel': 0.2089,
        'decision_5pct': 'profile-only possible on scans' if req[5.0] > 0.05 else 'profile-only impractical',
        'decision_1pct': 'needs high-precision channel' if req[5.0] < 0.01 else 'ordinary precision sufficient',
        'note_decision_rule': 'The PRE-REGISTRATION stated the 5% rule with the inequality backwards; this JSON applies the intended reading (a larger tolerated error means an easier measurement). The pre-registered wording is quoted in REPORT.md and both readings are reported.'})
    print('required sigma_rel: 5s', req[5.0], '15s', req[15.0], 'joint', req_joint, 'ratio', ratio)


def explore_tip_only():
    """POST HOC, not pre-registered: a dip that fills only the tip, after the pause."""
    rows = []
    rng = np.random.default_rng(20261218)
    for sigma in SIGMA_D:
        for added in [0.0069 * C, 0.0319 * C, 0.0569 * C, 0.1069 * C]:
            qs = []
            for T in T_MULTI:
                pre = prep_g(P_TIP, LAMBDA)
                st = move_g(pre, T, P_TIP, LAMBDA, touch=False)
                x = min(1.0, st[0] + added / P_TIP)
                _, deps = stroke_g((x, st[1]), LENGTH, P_TIP, LAMBDA)
                qs.append(np.concatenate([PRE, deps]) / Q_SCALE)
            Ys = gen_multi(qs, sigma, 2000, rng)
            _, call, which = classify_multi(Ys, 'primary')
            rows.append([sigma, added / C, float(call.mean()), float(F_GRID[which].mean())])
    write_csv('explore_tip_only.csv', ['sigma_D', 'z_added', 'call_B_rate', 'mean_fhat'], rows)
    print(rows)

# ------------------------------------------------------------------ multi
T_MULTI = [5.0, 10.0, 15.0]
SIGMA_D = [0.05, 0.082]
SIGMA_D2 = [0.011, 0.03]
Z_GRID = [0.0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069, 0.2569]

# X3 single-duration baseline, read from wave6/x3-pause/data/error_rates.csv (O2)
X3_BER_Z0 = {0.05: 0.0018, 0.082: 0.0598}


def q_pause(T, lam=LAMBDA, p=P_TIP):
    pre = prep_g(p, lam)
    st = move_g(pre, T, p, lam, touch=False)
    _, deps = stroke_g(st, LENGTH, p, lam)
    return np.concatenate([PRE, deps])


def q_dip(f):
    _, deps = stroke_g((f, f), LENGTH, P_TIP, LAMBDA)
    return np.concatenate([PRE, deps])


Q_SCALE = float(np.mean(q_pause(5.0)[len(PRE):]))
Q_A_PRIMARY = [q_pause(T) / Q_SCALE for T in T_MULTI]
Q_A_FAMILY = {lam: [q_pause(T, lam) / Q_SCALE for T in T_MULTI] for lam in LAM_GRID}
F_GRID = np.round(np.arange(F0, 1.0000001, 0.001), 10)
if F_GRID[-1] != 1.0:
    F_GRID = np.append(F_GRID, 1.0)
Q_B = np.array([q_dip(f) for f in F_GRID]) / Q_SCALE


def _proj(Y):
    Yp = Y - Y.mean(axis=1, keepdims=True)
    return Yp, np.einsum('ij,ij->i', Yp, Yp)


def classify_multi(Ys, null_mode):
    """Joint classification over the three runs. Returns score, call, which f."""
    n = sum(Y.shape[1] for Y in Ys)
    P = [_proj(Y) for Y in Ys]
    yy_tot = sum(yy for _, yy in P)

    def rss_pair(qs):
        """RSS when run t is fitted by qs[t] (one profile per run)."""
        r = 0.0
        for (Yp, yy), q in zip(P, qs):
            qp = q - q.mean()
            r = r + yy - (Yp @ qp) ** 2 / float(qp @ qp)
        return r

    if null_mode == 'primary':
        rss0 = rss_pair(Q_A_PRIMARY)
        npar0 = 2 * len(Ys)
    else:
        rss0 = None
        for lam in LAM_GRID:
            r = rss_pair(Q_A_FAMILY[lam])
            rss0 = r if rss0 is None else np.minimum(rss0, r)
        npar0 = 2 * len(Ys) + 1

    # alternative: equilibrated dip, f shared by the three runs
    R = np.empty((Ys[0].shape[0], len(Q_B)))
    for j, q in enumerate(Q_B):
        qp = q - q.mean()
        ss = float(qp @ qp)
        R[:, j] = yy_tot - sum((Yp @ qp) ** 2 / ss for Yp, _ in P)
    rss1 = R.min(axis=1)
    which = R.argmin(axis=1)
    npar1 = 2 * len(Ys) + 1
    score = n * np.log(np.maximum(rss0, 1e-300) / np.maximum(rss1, 1e-300))
    call = score > (npar1 - npar0) * np.log(n)
    return score, call, which


def gen_multi(qs, sigma, nrep, rng):
    return [q[None, :] + sigma * rng.standard_normal((nrep, q.size)) for q in qs]


def _cell(Ys, null_mode='primary'):
    score, call, which = classify_multi(Ys, null_mode)
    return call, which


def section_multi():
    rng = np.random.default_rng(20261216)
    rows = []
    summary = {}
    for sigma in SIGMA_D + SIGMA_D2:
        nrep = 2000 if sigma in SIGMA_D else 1000
        YA = gen_multi(Q_A_PRIMARY, sigma, nrep, rng)
        callA, whichA = _cell(YA, 'primary')
        for z in Z_GRID:
            k = int(np.argmin(np.abs(F_GRID - (F0 + z))))
            YB = gen_multi([Q_B[k]] * len(T_MULTI), sigma, nrep, rng)
            callB, whichB = _cell(YB, 'primary')
            pBA = float(callA.mean())
            pAB = float(1 - callB.mean())
            ber = 0.5 * (pBA + pAB)
            rows.append([sigma, z, F_GRID[k], pBA, pAB, ber, float(F_GRID[whichA].mean()),
                         float(F_GRID[whichB].mean())])
        sub = [r for r in rows if r[0] == sigma]
        zstar = None
        for r in sub:
            if r[5] <= 0.05:
                zstar = r[1]
                break
        summary[str(sigma)] = {'z_star': zstar, 'ber_z0': sub[0][5], 'n_rep': nrep}
    write_csv('p5_multi_error_rates.csv',
              ['sigma_D', 'z', 'f', 'p_BA', 'p_AB', 'BER', 'fhat_A_mean', 'fhat_B_mean'], rows)

    # verdict against X3 single-duration baseline
    verdict = {}
    for sigma in SIGMA_D:
        ber = summary[str(sigma)]['ber_z0']
        verdict[str(sigma)] = {'ber_multi_z0': ber, 'ber_single_z0': X3_BER_Z0[sigma],
                               'ratio': ber / X3_BER_Z0[sigma]}
    superior = all(verdict[str(s)]['ratio'] <= 0.5 for s in SIGMA_D)
    inferior = any(verdict[str(s)]['ratio'] > 0.8 for s in SIGMA_D)
    verdict['overall'] = 'superior' if superior else ('inferior' if inferior else 'no material change')
    summary['verdict'] = verdict

    # secondary H_A family (lambda profiled)
    for sigma in SIGMA_D:
        YA = gen_multi(Q_A_PRIMARY, sigma, 2000, np.random.default_rng(7))
        callA, _ = _cell(YA, 'family')
        YB = gen_multi([Q_B[1]] * len(T_MULTI), sigma, 2000, np.random.default_rng(8))
        callB, _ = _cell(YB, 'family')
        summary['family_' + str(sigma)] = {
            'p_BA': float(callA.mean()), 'p_AB': float(1 - callB.mean()),
            'BER_z0': float(0.5 * (callA.mean() + 1 - callB.mean()))}
    write_json('p5_verdict.json', summary)
    print('multi verdict:', verdict['overall'])
    for s in SIGMA_D:
        print('  sigma', s, summary[str(s)])


def section_controls():
    out = {}
    rng = np.random.default_rng(20261217)
    # positive control: full dip at sigma = 0.05
    YF = gen_multi([Q_B[-1]] * len(T_MULTI), 0.05, 2000, rng)
    callF, _ = _cell(YF, 'primary')
    out['full_dip_call_B_rate_sigma0.05'] = float(callF.mean())
    # null control: H_A against itself
    Y1 = gen_multi(Q_A_PRIMARY, 0.05, 2000, rng)
    Y2 = gen_multi(Q_A_PRIMARY, 0.05, 2000, rng)
    c1, _ = _cell(Y1, 'primary')
    c2, _ = _cell(Y2, 'primary')
    out['null_BER'] = float(0.5 * (c1.mean() + 1 - c2.mean()))
    out['null_FPR'] = float(c1.mean())
    # no-exchange pause (lambda = 0): same profile for every duration
    qN = q_pause(0.0) / Q_SCALE
    YN = gen_multi([qN] * len(T_MULTI), 0.05, 2000, rng)
    cN, _ = _cell(YN, 'primary')
    out['no_exchange_call_B_rate'] = float(cN.mean())
    # one-reservoir rival, rate x 1.5 (X3/RIVALES construction)
    z0 = F0
    s_mm = np.arange(5, 105, 5.0)
    q_rival = np.concatenate([PRE / Q_SCALE, z0 * np.exp(-1.5 * K * s_mm / SPEED) * Q0 / Q_SCALE])
    YR = gen_multi([q_rival] * len(T_MULTI), 0.05, 2000, rng)
    cR, whichR = _cell(YR, 'primary')
    out['rival_1p5x_call_B_rate'] = float(cR.mean())
    out['rival_1p5x_mean_fhat'] = float(F_GRID[whichR].mean())
    out['sigma_D'] = 0.05
    out['positive_control_pass'] = bool(out['full_dip_call_B_rate_sigma0.05'] >= 0.99)
    write_json('multi_controls.json', out)
    print(out)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'port'):
        section_port()
    if which in ('all', 'structure'):
        section_structure()
    if which in ('all', 'dip'):
        section_dip()
    if which in ('all', 'mass'):
        section_mass()
    if which in ('all', 'power'):
        section_power()
    if which in ('all', 'multi'):
        section_multi()
    if which in ('all', 'controls'):
        section_controls()

