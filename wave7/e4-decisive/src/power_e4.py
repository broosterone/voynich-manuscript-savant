#!/usr/bin/env python3
"""E4 power pilot.

Question: for each proposed decisive test, how much data is needed to detect the
effect sizes the project has actually measured?

No new corpus statistic is computed here. Two sampling errors are estimated from
the existing ZL token stream (jackknife over lines) to set the minimum detectable
difference for F7b position NMI and h2; the rest are closed-form scalings of
numbers already published in wave1-6 reports.

Outputs: ../data/power_e4.json
"""
import json
import math
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TOKENS_ZL = os.path.join(ROOT, "wave1", "b1-corpus", "data", "tokens_zl.jsonl")
OUT = os.path.join(HERE, "..", "data", "power_e4.json")

DIGRAPHS = ("cth", "ckh", "cph", "cfh", "ch", "sh")
TOKEN_RE = re.compile(r"^[a-z]{1,20}$")


def glyphs(token):
    """Greedy longest-match EVA glyph units (same rule as B6/C4)."""
    out = []
    i = 0
    while i < len(token):
        for d in DIGRAPHS:
            if token.startswith(d, i):
                out.append(d)
                i += len(d)
                break
        else:
            out.append(token[i])
            i += 1
    return out


def load_lines():
    lines = []
    with open(TOKENS_ZL, "r", encoding="utf-8") as fh:
        for raw in fh:
            rec = json.loads(raw)
            meta = rec.get("meta") or ""
            if "P" not in meta:
                continue
            toks = [t.lower() for t in rec.get("tokens", []) if TOKEN_RE.match(t.lower())]
            if len(toks) >= 5:
                lines.append([glyphs(t) for t in toks])
    return lines


def position_of(n):
    """first, second, middle, penult, last - B6 convention for n >= 5."""
    pos = ["middle"] * n
    pos[0] = "first"
    pos[1] = "second"
    pos[-2] = "penult"
    pos[-1] = "last"
    return pos


def nmi_from_table(tab):
    """NMI = I(C;P) / sqrt(H(C) H(P)) for a 2-D count table."""
    n = tab.sum()
    if n <= 0:
        return 0.0
    p = tab / n
    pc = p.sum(axis=1)
    pp = p.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        outer = np.outer(pc, pp)
        mi = float(np.nansum(np.where(p > 0, p * np.log2(p / outer), 0.0)))
        hc = float(-np.nansum(np.where(pc > 0, pc * np.log2(pc), 0.0)))
        hp = float(-np.nansum(np.where(pp > 0, pp * np.log2(pp), 0.0)))
    return mi / math.sqrt(hc * hp) if hc > 0 and hp > 0 else 0.0


def jackknife_se(values):
    values = np.asarray(values, dtype=float)
    n = len(values)
    mean = values.mean()
    return float(math.sqrt((n - 1) / n * np.sum((values - mean) ** 2)))


def f7b_and_h2(lines):
    """Per-line count arrays, then vectorised leave-one-out jackknife."""
    classes = {}
    positions = ["first", "second", "middle", "penult", "last"]
    pos_idx = {p: i for i, p in enumerate(positions)}
    glyph_ids = {}
    for line in lines:
        for w in line:
            for g in w:
                glyph_ids.setdefault(g, len(glyph_ids))
    G = len(glyph_ids)
    n_lines = len(lines)
    pos_tab = np.zeros((n_lines, 5, G), dtype=np.float32)
    pair_tab = np.zeros((n_lines, G, G), dtype=np.float32)
    prev_tab = np.zeros((n_lines, G), dtype=np.float32)
    for li, line in enumerate(lines):
        pos = position_of(len(line))
        for wi, w in enumerate(line):
            c = glyph_ids[w[-1]]
            pos_tab[li, pos_idx[pos[wi]], c] += 1
            for g1, g2 in zip(w[:-1], w[1:]):
                pair_tab[li, glyph_ids[g1], glyph_ids[g2]] += 1
                prev_tab[li, glyph_ids[g1]] += 1
    total_pos = pos_tab.sum(axis=0)
    obs_f7b = nmi_from_table(total_pos)
    loo = []
    for i in range(n_lines):
        loo.append(nmi_from_table(total_pos - pos_tab[i]))
    se_f7b = jackknife_se(loo)

    total_pair = pair_tab.sum(axis=0)
    total_prev = prev_tab.sum(axis=0)
    def h2_from(pair, prev):
        n = pair.sum()
        if n <= 0:
            return 0.0
        pp = prev / n
        pxy = pair / n
        with np.errstate(divide="ignore", invalid="ignore"):
            hp = float(-np.nansum(np.where(pp > 0, pp * np.log2(pp), 0.0)))
            hxy = float(-np.nansum(np.where(pxy > 0, pxy * np.log2(pxy), 0.0)))
        return hxy - hp
    obs_h2 = h2_from(total_pair, total_prev)
    loo_h2 = [h2_from(total_pair - pair_tab[i], total_prev - prev_tab[i]) for i in range(n_lines)]
    se_h2 = jackknife_se(loo_h2)
    return dict(
        n_lines=n_lines,
        tokens=int(total_pos.sum()),
        f7b=obs_f7b,
        se_f7b=se_f7b,
        h2=obs_h2,
        se_h2=se_h2,
        glyph_types=G,
    )


def main():
    lines = load_lines()
    est = f7b_and_h2(lines)

    # --- S_dep / F4 scaling (E1: permutation null SD 0.00059 at 33,366 pairs;
    #     alpha 0.01 one-sided, power 0.80 -> registered MDE 0.005 bits) ---
    sd_ref, n_ref = 0.00059, 33366
    z_a, z_b = 1.6449, 0.8416  # one-sided 0.01, 80% power
    z_a2 = 1.9600             # two-sided 0.05
    sd_scale = []
    for n_pairs in (2000, 5000, 10000, 20000, 38000):
        sd = sd_ref * math.sqrt(n_ref / n_pairs)
        sd_scale.append(dict(
            pairs=n_pairs,
            approx_words=round(n_pairs / 0.862),
            sd=round(sd, 6),
            mde_single=round((z_a + z_b) * sd, 5),
            mde_two_corpora=round((z_a2 + z_b) * math.sqrt(2) * sd, 5),
        ))

    # --- paragraph chaining: noncentrality fitted to B9's detection rates
    #     (N=533: NMI excess 0.0206 -> 0.68, 0.0063 -> 0.22) ---
    n_chain = 533
    pts = [(0.0206, 0.68), (0.0063, 0.22)]
    num = den = 0.0
    for mu, pw in pts:
        lam = _norm_ppf(pw) + z_a
        x = mu * math.sqrt(n_chain)
        num += lam * x
        den += x * x
    c = num / den
    chain = []
    for mu in (0.005, 0.01, 0.02):
        lam_target = _norm_ppf(0.80) + z_a
        n_req = (lam_target / (c * mu)) ** 2
        chain.append(dict(nmi_excess=mu, n_pairs_80pct=int(round(n_req))))
    mu_at_80 = ( _norm_ppf(0.80) + z_a) / (c * math.sqrt(n_chain))

    # --- class-level chaining: copy mechanism, noncentral chi-square ---
    # For K equiprobable classes and copy probability q, the noncentrality of
    # the G/chi-square test is lambda = N q^2 (1 - sum p_i^2); df = (K-1)^2.
    from scipy.stats import chi2, ncx2
    def chain_class(q, n, k):
        lam = n * q * q * (1 - 1 / k)
        crit = chi2.ppf(0.95, (k - 1) ** 2)
        return float(1 - ncx2.cdf(crit, (k - 1) ** 2, lam))
    def q_for_power(target, n, k):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if chain_class(mid, n, k) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    def n_for_power(q, k, target=0.80):
        lo, hi = 1.0, 1e6
        for _ in range(60):
            mid = (lo + hi) / 2
            if chain_class(q, mid, k) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    chain_class_power = dict(
        n_pairs=n_chain,
        q_detectable_80pct_k10=round(q_for_power(0.80, n_chain, 10), 3),
        q_detectable_80pct_k30=round(q_for_power(0.80, n_chain, 30), 3),
        pairs_for_q10_k10=int(round(n_for_power(0.10, 10))),
        pairs_for_q10_k30=int(round(n_for_power(0.10, 30))),
        note="equiprobable classes; copy successor = predecessor with prob q",
    )

    # --- PMI formulaic pairs: binomial power ---
    n_pairs_vm = 65
    pmi = []
    for rate in (0.05, 0.1, 0.2, 0.3, 0.5):
        n_req = math.log(0.2) / math.log(1 - rate)
        pmi.append(dict(survival_rate=rate, pairs_needed_80pct=round(n_req, 1)))
    p_zero_if_latin = (1 - 0.85) ** n_pairs_vm

    result = dict(
        estimates=est,
        sd_dep_scaling=sd_scale,
        chain_power=dict(
            fitted_noncentrality_c=round(c, 3),
            d_detectable_80pct_at_n533=round(mu_at_80, 4),
            required_pairs=chain,
            source="B9 detection rates: 0.0206->68%, 0.0063->22% at N=533",
        ),
        chain_class_power=chain_class_power,
        pmi_pairs=dict(
            n_pairs_vm=n_pairs_vm,
            pairs_needed=pmi,
            p_zero_survivors_if_latin_rate=float(f"{p_zero_if_latin:.3e}"),
            note="per-pair power depends on pair counts; sets are not count-matched",
        ),
    )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print(json.dumps(result, indent=2))


def _norm_ppf(p):
    """Inverse standard normal CDF (Acklam's rational approximation)."""
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


if __name__ == "__main__":
    main()
