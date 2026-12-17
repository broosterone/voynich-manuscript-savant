"""TH80 operating-point analysis: FPR at the 80% point, AUC, multiplicity, separation."""
import json
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results"
NAMES = ("D0_R161", "D1_J", "D2_DER", "D3_MF6", "D4_CUSUM", "D5_POOL")


def main():
    z = np.load(OUT / "winning_scores.npz")
    cut = z["cut"]
    res = {}
    lines = ["detector\tnull_rate\ttau5\tpower5\talarm5\tfalse_loc5\ttau1\tpower1\talarm1\tAUC\tsep100\tsep1000\ttau80\talarm80\tpower80"]
    for name in NAMES:
        null = z[f"{name}|0.0"]
        alt = z[f"{name}|0.75"]
        hit_alt = z[f"hit|{name}|0.75"].astype(bool)
        hit_null = z[f"hit|{name}|0.0"].astype(bool)
        # tie-aware AUC (midrank)
        allv = np.concatenate([null, alt])
        order = allv.argsort()
        ranks = np.empty(len(allv))
        sv = allv[order]
        # average ranks for ties
        i = 0
        r = np.arange(1, len(allv)+1)
        while i < len(sv):
            j = i
            while j+1 < len(sv) and sv[j+1] == sv[i]:
                j += 1
            r[i:j+1] = (i+j+2)/2
            i = j+1
        ranks[order] = r
        rn, ra = ranks[:len(null)], ranks[len(null):]
        auc = (ra.sum() - len(alt)*(len(alt)+1)/2) / (len(alt)*len(null))
        tau5, tau1 = np.quantile(null, [.95, .99])
        def at(tau):
            return (float(np.mean(alt >= tau)), float(np.mean(null >= tau)),
                    float(np.mean(hit_alt & (alt >= tau))), float(np.mean(hit_null & (null >= tau))))
        power5 = float(np.mean(hit_alt & (alt >= tau5)))
        power1 = float(np.mean(hit_alt & (alt >= tau1)))
        false5 = float(np.mean(hit_null & (null >= tau5)))
        # separation of alt score from max of n nulls: E[F0(s)^n]
        srt = np.sort(null)
        F0 = np.searchsorted(srt, alt, side="right") / len(null)
        sep100 = float(np.mean(F0**100)); sep1000 = float(np.mean(F0**1000))
        # smallest tau achieving power >= .8
        cand = np.unique(alt)[::-1]
        ptau = None
        for tau in cand:
            if np.mean(hit_alt & (alt >= tau)) >= .8:
                ptau = tau
            else:
                break
        if ptau is None:
            tau80 = alarm80 = power80 = None
        else:
            tau80 = float(ptau); alarm80 = float(np.mean(null >= ptau)); power80 = float(np.mean(hit_alt & (alt >= ptau)))
        res[name] = dict(auc=float(auc), tau5=float(tau5), tau1=float(tau1), power5=power5,
                         power1=power1, false5=false5, sep100=sep100, sep1000=sep1000,
                         tau80=tau80, alarm80=alarm80)
        lines.append(f"{name}\t{np.mean(hit_null):.4f}\t{tau5:.4f}\t{power5:.4f}\t{np.mean(null >= tau5):.4f}\t{false5:.4f}\t{tau1:.4f}\t{power1:.4f}\t{np.mean(null >= tau1):.4f}\t{auc:.4f}\t{sep100:.4g}\t{sep1000:.4g}\t{tau80}\t{alarm80}\t{power80}")
    (OUT / "operating_points.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "operating_points.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
