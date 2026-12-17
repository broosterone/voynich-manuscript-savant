"""Run the pre-registered detectors on the 161 injection protocol and save results."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detectors as D

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results"
AMP = (0.0, 0.25, 0.5, 0.75)
NBOOT = 2000
RNG = np.random.default_rng(20261216)


def main():
    parts = D.load_profile()
    stats, pooled = D.row_stats(parts)
    pl = D.placements(parts)
    n = len(pl)
    rows = np.stack([p["rows"] for p in pl])
    part = np.array([p["part"] for p in pl])
    origin = np.array([(p["part"], p["origin"]) for p in pl], dtype=object)
    cut = np.array([p["cut"] for p in pl])
    blocks = np.stack([p["block"] for p in pl])

    cl = sorted({(p["part"], p["origin"]) for p in pl})
    cl_index = {c: k for k, c in enumerate(cl)}
    cluster = np.array([cl_index[(p["part"], p["origin"])] for p in pl])
    ncl = len(cl)

    d5mu, d5sd = D.d5_mats(rows, part, stats, pooled)
    boot_idx = RNG.integers(0, ncl, size=(NBOOT, ncl))

    summary = []
    scores_all = {}
    hits_all = {}
    guesses_all = {}
    for a in AMP:
        x = np.stack([D.inject(b, c, a) for b, c in zip(blocks, cut)])
        sc = D.scores(x, stats, pooled)
        sc["D5_POOL"] = D.d5_z(x, d5mu, d5sd)
        for name in D.NAMES:
            s = sc[name]
            guess = D.CUTS[np.argmax(s, axis=1)]
            hit = (np.abs(guess - cut) <= 2).astype(int)
            win = s[np.arange(n), np.argmax(s, axis=1)]
            scores_all[(name, a)] = win
            hits_all[(name, a)] = hit
            guesses_all[(name, a)] = guess
            # cluster bootstrap
            per = np.bincount(cluster, weights=hit, minlength=ncl)
            tot = np.bincount(cluster, minlength=ncl)
            rates = per[boot_idx].sum(1) / tot[boot_idx].sum(1)
            lo, hi = np.percentile(rates, [2.5, 97.5])
            summary.append(dict(detector=name, amplitude=a, hits=int(hit.sum()), n=n,
                                rate=round(float(hit.mean()), 6),
                                ci_lo=round(float(lo), 6), ci_hi=round(float(hi), 6),
                                null_rate=round(float(hits_all.get((name, 0.0), np.array([0])).mean()), 6) if a == 0.0 else ""))
    # save
    lines = ["detector\tamplitude\thits\tn\trate\tci_lo\tci_hi"]
    for r in summary:
        lines.append(f"{r['detector']}\t{r['amplitude']}\t{r['hits']}\t{r['n']}\t{r['rate']}\t{r['ci_lo']}\t{r['ci_hi']}")
    (OUT / "hit_rates.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    np.savez_compressed(OUT / "winning_scores.npz",
                        **{f"{k[0]}|{k[1]}": v for k, v in scores_all.items()},
                        **{f"hit|{k[0]}|{k[1]}": v for k, v in hits_all.items()},
                        **{f"guess|{k[0]}|{k[1]}": v for k, v in guesses_all.items()},
                        cut=cut, cluster=cluster)
    (OUT / "run_meta.json").write_text(json.dumps(
        dict(placements=n, clusters=ncl, amplitudes=list(AMP), boot=NBOOT,
             seed=20261216, profile=str(D.PROFILE)), indent=1), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
