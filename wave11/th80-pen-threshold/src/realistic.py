"""TH80 realistic ink-noise simulation (pre-registered section 7).

Additive ramp of absolute depth J over the 8 bins before the cut, plus iid
Gaussian noise sigma on the whole 32-value block. 100 replications per cell.

Seed note: the pre-registration wrote seed + 1000*rep + window_origin, which
collides for origins >= 1000. We use np.random.SeedSequence([20261216, rep])
per replication and draw fresh noise for every placement; documented in the
report as an implementation deviation that cannot move any threshold.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detectors as D

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results"
JS = (0.05, 0.10, 0.15, 0.20)
SIGMAS = (0.03, 0.05, 0.08)
REPS = 100


def main():
    parts = D.load_profile()
    stats, pooled = D.row_stats(parts)
    pl = D.placements(parts)
    rows = np.stack([p["rows"] for p in pl])
    part = np.array([p["part"] for p in pl])
    cut = np.array([p["cut"] for p in pl])
    blocks = np.stack([p["block"] for p in pl])
    n = len(pl)
    d5mu, d5sd = D.d5_mats(rows, part, stats, pooled)
    lines = ["J\tsigma\tdetector\thits\tn\trate"]
    for sigma in SIGMAS:
        # null (J = 0), same noise model
        hits = {k: 0 for k in D.NAMES}
        for rep in range(REPS):
            rng = np.random.default_rng(np.random.SeedSequence([20261216, rep]))
            x = blocks + rng.normal(0, sigma, blocks.shape)
            sc = D.scores(x, stats, pooled)
            sc["D5_POOL"] = D.d5_z(x, d5mu, d5sd)
            for name in D.NAMES:
                g = D.CUTS[np.argmax(sc[name], axis=1)]
                hits[name] += int((np.abs(g - cut) <= 2).sum())
        for name in D.NAMES:
            lines.append(f"0.0\t{sigma}\t{name}\t{hits[name]}\t{n*REPS}\t{hits[name]/(n*REPS):.6f}")
    for J in JS:
        for sigma in SIGMAS:
            hits = {k: 0 for k in D.NAMES}
            for rep in range(REPS):
                rng = np.random.default_rng(np.random.SeedSequence([20261216, rep]))
                ramp = np.zeros_like(blocks)
                ar = np.arange(n)
                for j in range(1, 9):
                    ramp[ar, cut-9+j] += J*j/8
                x = blocks - ramp
                x = np.maximum(x, 0.001) + rng.normal(0, sigma, blocks.shape)
                sc = D.scores(x, stats, pooled)
                sc["D5_POOL"] = D.d5_z(x, d5mu, d5sd)
                for name in D.NAMES:
                    g = D.CUTS[np.argmax(sc[name], axis=1)]
                    hits[name] += int((np.abs(g - cut) <= 2).sum())
            for name in D.NAMES:
                lines.append(f"{J}\t{sigma}\t{name}\t{hits[name]}\t{n*REPS}\t{hits[name]/(n*REPS):.6f}")
    (OUT / "realistic_noise.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
