#!/usr/bin/env python3
"""Power analysis for the D5 pen pilot.

Three parts:
1. Detector simulation: can a contrast-only rule localize a dip among the word
   boundaries of an 8-word line, as a function of jump size J and stroke noise?
2. S1 (detection) power: exact binomial calculations for the pooled criterion,
   the writer-level consistency gate, and a Wilcoxon check for the paired
   dip-vs-sham specificity test.
3. S2 (mechanism) power: mixed-model simulation for the dip x (angle, pressure,
   pause) factorial with 8 writers, OLS cell means and cluster-robust SEs.

All assumptions are printed with the results. Only the stimulus list and the
f76v noise estimate come from real data.
"""
import csv, json
from itertools import product
from pathlib import Path
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RNG = np.random.default_rng(20261216)


# ---------------------------------------------------------------- part 1
def load_templates():
    rows = list(csv.DictReader(open(DATA / "stimuli.csv", encoding="utf-8")))
    by_set = {}
    for r in rows:
        by_set.setdefault(r["set"], []).append(r)
    return [sorted(v, key=lambda r: int(r["position"])) for _, v in sorted(by_set.items())]


def make_profile(tpl, J, sigma, rng):
    """Stroke depth profile of one 8-word line with one dip after word k."""
    strokes = [int(np.clip(round(1.6 * int(w["glyph_count"]) + rng.normal(0, 0.8)), 2, 8)) for w in tpl]
    k = int(rng.integers(1, 8))                 # dip after word k (boundary index k-1)
    d = []
    for wi, ns in enumerate(strokes):
        base = 0.78 + rng.normal(0, 0.02)
        for s in range(ns):
            d.append(base - 0.015 * s + rng.normal(0, sigma))
    start = sum(strokes[:k])
    for s, f in enumerate((1.0, 0.6, 0.3)):
        if start + s < len(d):
            d[start + s] += J * f
    return np.asarray(d), strokes, k


def boundary_scores(d, strokes, rule):
    """Scores at the 7 inter-word boundaries. rule: 'jump' or 'fade' (161-style)."""
    cum = np.cumsum([0] + strokes)
    scores = []
    for b in cum[1:-1]:
        pre = d[max(0, b - 6):b]
        B = np.median(d[max(0, b - 3):b])
        C = np.median(d[b:b + 3])
        if rule == "jump":
            scores.append(C - B)
        else:
            A = np.median(pre[:-3]) if len(pre) > 3 else np.median(pre)
            scores.append(C - B - max(0.0, 0.04 - (A - B)))
    return np.asarray(scores)


def detector_sim(templates, n_sim=4000):
    out = []
    for sigma in (0.03, 0.05, 0.08):
        for J in (0.0, 0.05, 0.10, 0.15, 0.20, 0.30):
            hits = {"jump": 0, "fade": 0}
            near = {"jump": 0, "fade": 0}
            for _ in range(n_sim):
                tpl = templates[int(RNG.integers(0, len(templates)))]
                d, strokes, k = make_profile(tpl, J, sigma, RNG)
                for rule in hits:
                    s = boundary_scores(d, strokes, rule)
                    top = int(np.argmax(s))
                    hits[rule] += int(top == k - 1)
                    near[rule] += int(abs(top - (k - 1)) <= 1)
            out.append({"sigma": sigma, "J": J, "n_sim": n_sim,
                        "hit_jump": hits["jump"] / n_sim, "hit_fade": hits["fade"] / n_sim,
                        "near_jump": near["jump"] / n_sim, "near_fade": near["fade"] / n_sim})
    return out


# ---------------------------------------------------------------- part 2
def binom_tail(n, p, h):
    return float(stats.binom.sf(h - 1, n, p))


def min_hits(n, p0, alpha):
    return min(h for h in range(1, n + 1) if binom_tail(n, p0, h) <= alpha)


def wilcoxon_power(n_pairs=36, deltas=(0.0, 0.5, 0.8, 1.0, 1.5), alpha=0.01, n_sim=2000):
    """One-sided Wilcoxon signed-rank on paired z-differences ~ N(delta, 1)."""
    out = {}
    crit = int(stats.wilcoxon(np.ones(n_pairs) * 2, alternative="greater").statistic)  # placeholder
    # exact critical value under H0 by simulation is expensive; use normal approx
    mu = n_pairs * (n_pairs + 1) / 4
    sd = np.sqrt(n_pairs * (n_pairs + 1) * (2 * n_pairs + 1) / 24)
    for delta in deltas:
        rej = 0
        for _ in range(n_sim):
            d = RNG.normal(delta, 1.0, n_pairs)
            stat = stats.wilcoxon(d, alternative="greater").statistic
            p = stats.norm.sf((stat - mu) / sd)
            rej += int(p <= alpha)
        out[str(delta)] = rej / n_sim
    return {"n_pairs": n_pairs, "alpha": alpha, "one_sided": True,
            "power": out, "note": "normal approximation to the signed-rank null"}


def s1_power():
    n_dips, p0 = 72, 1 / 7
    h_min = min_hits(n_dips, p0, 0.005)
    power_pooled = {str(p): binom_tail(n_dips, p, h_min) for p in (p0, 0.3, 0.4, 0.5, 0.6, 0.7)}
    # writer-level gate: 12 dips/writer, >=5 hits, at least 5 of 6 writers
    p_writer = {str(p): 1 - stats.binom.cdf(4, 12, p) for p in (p0, 0.3, 0.4, 0.5, 0.6, 0.7)}
    gate = {p: float(stats.binom.sf(4, 6, q)) for p, q in p_writer.items()}
    gate4 = {p: float(stats.binom.sf(3, 6, q)) for p, q in p_writer.items()}
    return {"n_dips": n_dips, "chance": p0, "alpha": 0.005, "h_min": int(h_min),
            "type_I_pooled": binom_tail(n_dips, p0, h_min),
            "power_pooled": power_pooled,
            "per_writer_5of12": p_writer,
            "writer_gate_5of6": gate,
            "writer_gate_4of6": gate4,
            "wilcoxon_specificity": wilcoxon_power()}


# ---------------------------------------------------------------- part 3
def s2_design():
    """24 cells per session: 16 factorial + 4 dip-with-0s + 4 baseline."""
    cells = []
    for dip, pause, ang, pres in product((0, 1), (5, 20), (0, 1), (0, 1)):
        cells.append((dip, pause, ang, pres))
    for ang, pres in product((0, 1), (0, 1)):
        cells.append((1, 0, ang, pres))
        cells.append((0, 0, ang, pres))   # baseline, no event
    return cells


def contrast_vector(cells, kind):
    idx = {c: i for i, c in enumerate(cells)}
    v = np.zeros(len(cells))
    for dip, pause, ang, pres in product((0, 1), (5, 20), (0, 1), (0, 1)):
        i = idx[(dip, pause, ang, pres)]
        sgn = 1 if dip else -1
        if kind == "dip_main":
            v[i] += sgn / 16
        elif kind == "dip_x_pause":
            v[i] += sgn * (1 if pause == 20 else -1) / 16
        elif kind == "dip_x_angle":
            v[i] += sgn * (1 if ang else -1) / 16
        elif kind == "dip_x_pressure":
            v[i] += sgn * (1 if pres else -1) / 16
    return v


def s2_power(n_writers=8, n_sessions=2, reps=2, n_sim=500):
    cells = s2_design()
    nc = len(cells)
    rows = np.array([(w, s, c) for w in range(n_writers) for s in range(n_sessions)
                     for c in range(nc) for _ in range(reps)])
    n = len(rows)
    X = np.zeros((n, nc + n_writers - 1))
    X[np.arange(n), rows[:, 2]] = 1
    for i, w in enumerate(rows[:, 0]):
        if w > 0:
            X[i, nc + w - 1] = 1
    XtX_inv = np.linalg.pinv(X.T @ X)
    contrasts = {k: np.concatenate([contrast_vector(cells, k), np.zeros(n_writers - 1)])
                 for k in ("dip_main", "dip_x_pause", "dip_x_angle", "dip_x_pressure")}
    df = n_writers - 1
    tcrit = stats.t.ppf(0.975, df)
    truth_main = np.array([0.02 * ang + 0.03 * pres for _, _, ang, pres in cells])
    dip_ind = np.array([c[0] for c in cells], dtype=float)
    out = {}
    for sd_w in (0.01, 0.03, 0.05):
        out[str(sd_w)] = {"null_type_I": {}, "power": {}}
        for target, L in contrasts.items():
            for effect in (0.0, 0.02, 0.03, 0.04, 0.05):
                rej = 0
                Lc = L[:nc]
                cell_eff = truth_main + Lc * effect / float(Lc @ Lc)
                het = Lc / float(Lc @ Lc)   # per-writer heterogeneity on the tested contrast
                for _ in range(n_sim):
                    u = RNG.normal(0, sd_w, n_writers)
                    u_slope = RNG.normal(0, 0.03, n_writers)   # effect heterogeneity across writers
                    v = RNG.normal(0, 0.01, (n_writers, n_sessions))
                    dev = RNG.normal(0, 0.03, n_writers)
                    y = (cell_eff[rows[:, 2]] + u[rows[:, 0]] + v[rows[:, 0], rows[:, 1]]
                         + u_slope[rows[:, 0]] * dip_ind[rows[:, 2]]
                         + dev[rows[:, 0]] * het[rows[:, 2]]
                         + RNG.normal(0, 0.05, n))
                    beta = np.linalg.lstsq(X, y, rcond=None)[0]
                    resid = y - X @ beta
                    meat = np.zeros_like(XtX_inv)
                    for w in range(n_writers):
                        m = rows[:, 0] == w
                        sc = X[m].T @ resid[m]
                        meat += np.outer(sc, sc)
                    cov = XtX_inv @ meat @ XtX_inv * n_writers / (n_writers - 1)
                    est = float(L @ beta)
                    se = float(np.sqrt(L @ cov @ L))
                    rej += int(abs(est / se) > tcrit if se > 0 else 0)
                key = f"{target}@{effect}"
                if effect == 0.0:
                    out[str(sd_w)]["null_type_I"][target] = rej / n_sim
                else:
                    out[str(sd_w)]["power"][key] = rej / n_sim
    return {"n_writers": n_writers, "n_sessions": n_sessions, "reps_per_cell": reps,
            "n_obs": int(n), "cells": nc, "resid_sd": 0.05, "session_sd": 0.01,
            "writer_sd_levels": [0.01, 0.03, 0.05], "writer_effect_sd": 0.03,
            "writer_contrast_heterogeneity_sd": 0.03,
            "alpha": 0.05, "two_sided": True,
            "n_sim": n_sim, "details": out}


def draft_v11_power():
    """Power of the repository draft v1.1 success rule (3/4 per writer, 5/6 writers)."""
    out = {}
    for p in (0.3, 0.5, 0.7, 0.8):
        per_writer = float(1 - stats.binom.cdf(2, 4, p))
        out[str(p)] = {"per_writer": per_writer, "study": float(stats.binom.sf(4, 6, per_writer))}
    return out


def main():
    templates = load_templates()
    det = detector_sim(templates)
    s1 = s1_power()
    s2 = s2_power()
    noise = json.loads((DATA / "noise_estimate.json").read_text())
    out = {"noise_anchor": noise, "detector_sim": det, "s1_power": s1, "s2_power": s2,
           "draft_v11_power": draft_v11_power()}
    (DATA / "power_results.json").write_text(json.dumps(out, indent=2) + "\n")
    print("detector sim")
    for r in det:
        print("  sigma=%.2f J=%.2f  jump hit=%.3f  fade hit=%.3f  near(jump)=%.3f"
              % (r["sigma"], r["J"], r["hit_jump"], r["hit_fade"], r["near_jump"]))
    print("\nS1:", json.dumps({k: v for k, v in s1.items() if k != "wilcoxon_specificity"}, indent=2))
    print("S1 wilcoxon:", json.dumps(s1["wilcoxon_specificity"], indent=2))
    print("\nS2 null type I (writer sd=0.03):", json.dumps(s2["details"]["0.03"]["null_type_I"], indent=2))
    print("S2 power (writer sd=0.03):", json.dumps(s2["details"]["0.03"]["power"], indent=2))


if __name__ == "__main__":
    main()
