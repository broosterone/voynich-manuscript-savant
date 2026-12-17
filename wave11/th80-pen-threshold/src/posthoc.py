"""Post hoc diagnostics for TH80. NOT pre-registered; reported separately."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detectors as D

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results"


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
    lines = ["amplitude\tdetector\tabs_dip_median\tscore_cut_median\tscore_win_median\trank_cut_median\thitrate_withinline\tn_withinline"]
    for a in (0.0, 0.25, 0.5, 0.75):
        x = np.stack([D.inject(b, c, a) for b, c in zip(blocks, cut)])
        sc = D.scores(x, stats, pooled)
        sc["D5_POOL"] = D.d5_z(x, d5mu, d5sd)
        for name in D.NAMES:
            s = sc[name]
            win = s[np.arange(n), np.argmax(s, axis=1)]
            at = s[np.arange(n), cut - 6]
            order = np.argsort(-s, axis=1)
            rank = np.array([np.where(order[k] == cut[k] - 6)[0][0] + 1 for k in range(n)])
            within = np.array([rows[k, cut[k]-6] == rows[k, cut[k]+2] for k in range(n)])
            g = D.CUTS[np.argmax(s, axis=1)]
            hit = np.abs(g - cut) <= 2
            lines.append(f"{a}\t{name}\t{np.nanmedian(np.abs(x[np.arange(n), cut-1] - x[np.arange(n), cut])):.4f}\t{np.median(at):.4f}\t{np.median(win):.4f}\t{np.median(rank):.1f}\t{hit[within].mean():.4f}\t{within.sum()}")
    (OUT / "posthoc_diagnostics.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
