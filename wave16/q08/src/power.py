"""Extended power analysis of the S155 line-order test (Q08).

Uses the ported reading (lines155.py) and randomization machinery (orders155.py).
All numbers written under data/. See PRE-REGISTRATION.md for the fixed rules.
"""
from __future__ import annotations
import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

from lines155 import read, retained, inventory, score, write, OUT
from orders155 import Table, series, one_sided, classify, binom

WEIGHTS_FULL = (1.0, 0.5, 1.25, 2.0)
# Fine 0.05 step where the compatibility bound lives, coarser above.
GRID = tuple(sorted(set([round(1.0 + 0.05*i, 2) for i in range(13)] + [1.8, 2.0, 2.5])))  # 1.0 .. 1.6 + 1.8, 2.0, 2.5
SYNTH = 4000
SEED = {"ZL": 260816, "IT": 260817}


def clopper_pearson(k, n, alpha=0.05):
    """Exact Clopper-Pearson interval, by bisection on the binomial CDF."""
    def binom_cdf(x, p):
        return sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(0, x+1))
    def solve_lower():
        # P(X >= k; p) = alpha/2, survival is increasing in p
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo+hi)/2
            if 1-binom_cdf(k-1, mid) < alpha/2:
                lo = mid
            else:
                hi = mid
        return (lo+hi)/2
    def solve_upper():
        # P(X <= k; p) = alpha/2, cdf is decreasing in p
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo+hi)/2
            if binom_cdf(k, mid) > alpha/2:
                lo = mid
            else:
                hi = mid
        return (lo+hi)/2
    low = 0.0 if k == 0 else solve_lower()
    high = 1.0 if k == n else solve_upper()
    return low, high


def quarters(runs):
    out = []
    for g in runs:
        for i in range(0, len(g)-3, 4):
            block = g[i:i+4]
            swap = [block[0], block[2], block[1], block[3]]
            out.append((score(block), score(swap)))
    return out


def calibrate_like_source(runs, seed):
    """Exact structure of orders155.calibrate (defaults WEIGHTS, SYNTH=1000)."""
    sims, mu = series(runs, "paragraph", seed)
    sorted_scores = np.sort(sims)
    rng = np.random.default_rng(seed+901)
    trials = np.zeros((len(WEIGHTS_FULL), 1000), dtype=np.int32)
    for g in runs:
        t = Table([g])
        values = t.draw(rng, 512)
        for i, w in enumerate(WEIGHTS_FULL):
            probs = np.power(w, values.astype(float))
            trials[i] += rng.choice(values, size=1000, p=probs/probs.sum())
    tails = 19999 - np.searchsorted(sorted_scores, trials, side="left")
    found = ((1+tails)/(19999+1) <= 0.025).sum(axis=1)
    crit = int(sorted_scores[19999-500])+1
    return dict(expected=float(mu), crit=crit,
                detected={str(w): int(f) for w, f in zip(WEIGHTS_FULL, found)})


def main():
    OUT.mkdir(exist_ok=True)
    result = {}
    for ed in ("ZL", "IT"):
        print("Reading", ed, flush=True)
        rows = read(ed)
        inv = inventory(ed, rows, "B")
        runs = retained(rows, "B")
        obs = sum(score(g) for g in runs)
        seed = 155311 if ed == "ZL" else 155411

        # T1a reference distribution and observed rank
        sims, mu = series(runs, "paragraph", seed)
        above, p = one_sided(sims, obs)

        # T1b quadruples
        qs = quarters(runs)
        wins = sum(1 for a, b in qs if a > b)
        losses = sum(1 for a, b in qs if a < b)
        ties = len(qs) - wins - losses
        pq = binom(wins, losses)
        cp = clopper_pearson(wins, wins+losses)

        # T1c exact reproduction of the published calibration
        cal = calibrate_like_source(runs, seed)

        # T2/T3: extended calibration on a weight grid
        rng = np.random.default_rng(SEED[ed])
        trials = {w: np.zeros(SYNTH, dtype=np.int32) for w in GRID}
        for g in runs:
            t = Table([g])
            values = t.draw(rng, 512)
            for w in GRID:
                probs = np.power(w, values.astype(float))
                trials[w] += rng.choice(values, size=SYNTH, p=probs/probs.sum())
        crit = int(np.sort(sims)[19999-500])+1
        power = {w: float((trials[w] >= crit).mean()) for w in GRID}
        ple = {w: float((trials[w] <= obs).mean()) for w in GRID}

        # T3 bound: largest w with P(T <= obs) >= 0.05, one-sided 95%
        bound = None
        for w in GRID:
            if ple[w] >= 0.05:
                bound = w
        # linear interpolation between last passing and first failing grid point
        if bound is not None and bound < GRID[-1]:
            w0 = bound
            w1 = GRID[GRID.index(bound)+1]
            f0, f1 = ple[w0]-0.05, ple[w1]-0.05
            bound_interp = w0 + (w1-w0)*f0/(f0-f1)
        else:
            bound_interp = bound

        # T4: sample-size scaling, k independent copies of the run pool
        scaling = {}
        for w in (1.25, 1.5):
            scaling[w] = {}
            for k in (1, 2, 3, 4):
                rng2 = np.random.default_rng(SEED[ed]+1000+k)
                ref_k = np.zeros(SYNTH, dtype=np.int64)
                tr_k = np.zeros(SYNTH, dtype=np.int64)
                for g in runs:
                    t = Table([g])
                    values = t.draw(rng2, 512)
                    ref_k += rng2.choice(values, size=(SYNTH, k)).sum(axis=1)
                    probs = np.power(w, values.astype(float))
                    tr_k += rng2.choice(values, size=(SYNTH, k), p=probs/probs.sum()).sum(axis=1)
                crit_k = int(np.sort(ref_k)[int(0.975*SYNTH)])+1
                scaling[w][k] = float((tr_k >= crit_k).mean())

        # T5: block-local win probability under w
        abst = [(a, b) for a, b in qs if a != b]
        win_prob = {}
        for w in (1.0, 1.25, 1.5, 2.0):
            win_prob[w] = float(np.mean([w**a/(w**a+w**b) for a, b in abst])) if abst else None

        trial_mean = {w: float(trials[w].mean()) for w in GRID}
        trial_sd = {w: float(trials[w].std(ddof=1)) for w in GRID}
        result[ed] = dict(inventory=inv, observed=obs, expected=float(mu),
                          trial_mean=trial_mean, trial_sd=trial_sd,
                          excess=obs-float(mu), ratio=obs/float(mu),
                          mc_mean=float(sims.mean()), mc_sd=float(sims.std(ddof=1)),
                          at_least=above, p_upper=p,
                          wins=wins, losses=losses, ties=ties, p_choice=pq,
                          win_ci=list(cp), calibration=cal,
                          power=power, p_lower_tail=ple, w_bound=bound_interp,
                          scaling={str(w): {str(k): v for k, v in d.items()} for w, d in scaling.items()},
                          win_prob={str(w): v for w, v in win_prob.items()})
        print(ed, "obs", obs, "mu", float(mu), "p", p, "quad", wins, losses, ties,
              "bound", bound_interp, flush=True)
        print("power", power, flush=True)
        print("scaling", scaling, flush=True)

    # Seed-to-seed spread of the power estimate (pool randomness, not binomial noise)
    spread = {}
    for ed in ("ZL", "IT"):
        runs = retained(read(ed), "B")
        for w in (1.25, 1.5):
            vals = []
            for s in range(5):
                rng3 = np.random.default_rng(SEED[ed] + 7000 + 17*s + int(100*w))
                tr = np.zeros(2000, dtype=np.int64)
                for g in runs:
                    t = Table([g])
                    values = t.draw(rng3, 512)
                    probs = np.power(w, values.astype(float))
                    tr += rng3.choice(values, size=2000, p=probs/probs.sum())
                # threshold from the published reference run of this edition
                vals.append(float((tr >= (118 if ed == "ZL" else 134)).mean()))
            spread["%s_%s" % (ed, w)] = dict(values=vals, mean=float(np.mean(vals)),
                                            min=min(vals), max=max(vals))
    result["seed_spread"] = spread
    (OUT / "power.json").write_text(json.dumps(result, indent=1))
    print((OUT / "power.json").read_text()[:2000])


if __name__ == "__main__":
    main()
