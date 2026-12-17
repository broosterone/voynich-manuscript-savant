#!/usr/bin/env python3
"""Nearest-profile verdict for the C4 battery (pre-registered method)."""
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
CORPORA = ["ZL", "IT", "NAIBBE", "TIMM", "SHUF_V", "LATIN", "ITALIAN"]
CLASSES = {
    "LANGUAGE": ["LATIN", "ITALIAN"],
    "CIPHER": ["NAIBBE"],
    "GENERATOR": ["TIMM"],
    "SHUFFLE": ["SHUF_V"],
}
MARGIN = 1.0


def read_csv(path):
    rows = {}
    with open(path, encoding="utf-8") as fh:
        header = fh.readline().strip().split(",")[1:]
        for line in fh:
            parts = line.strip().split(",")
            rows[parts[0]] = {h: float(v) for h, v in zip(header, parts[1:])}
    return rows


def analyse(rows, feats, label):
    mat = np.array([[rows[c][f] for f in feats] for c in CORPORA])
    mu, sd = mat.mean(0), mat.std(0)
    z = (mat - mu) / sd
    zi = {c: z[i] for i, c in enumerate(CORPORA)}
    V = (zi["ZL"] + zi["IT"]) / 2
    d = {}
    for cls, members in CLASSES.items():
        centroid = np.mean([zi[m] for m in members], axis=0)
        d[cls] = float(np.linalg.norm(V - centroid))
    order = sorted(d, key=d.get)
    verdict = order[0] if d[order[1]] - d[order[0]] >= MARGIN else "undecided"

    per_feature = {}
    for j, f in enumerate(feats):
        dists = {c: abs(V[j] - zi[c][j]) for c in CORPORA if c not in ("ZL", "IT")}
        per_feature[f] = min(dists, key=dists.get)

    loo = {}
    for drop in feats:
        keep = [f for f in feats if f != drop]
        mm = np.array([[rows[c][f] for f in keep] for c in CORPORA])
        zz = (mm - mm.mean(0)) / mm.std(0)
        zii = {c: zz[i] for i, c in enumerate(CORPORA)}
        vv = (zii["ZL"] + zii["IT"]) / 2
        dd = {cls: float(np.linalg.norm(vv - np.mean([zii[m] for m in members], axis=0)))
              for cls, members in CLASSES.items()}
        oo = sorted(dd, key=dd.get)
        loo[drop] = oo[0] if dd[oo[1]] - dd[oo[0]] >= MARGIN else "undecided"

    spread = {f: float(mat[:, j].max() - mat[:, j].min()) for j, f in enumerate(feats)}
    mean_abs = {f: float(np.abs(mat[:, j]).mean()) for j, f in enumerate(feats)}
    discriminative = {f: spread[f] > 0.10 * mean_abs[f] for f in feats}
    rho, p = spearmanr(zi["ZL"], zi["IT"])

    out = {
        "label": label, "features": feats, "z": {c: zi[c].tolist() for c in CORPORA},
        "voynich_profile": V.tolist(), "distances": d, "order": order,
        "verdict": verdict, "per_feature_nearest": per_feature,
        "leave_one_feature_out": loo, "spread": spread, "mean_abs": mean_abs,
        "discriminative": discriminative, "spearman_ZL_IT": [float(rho), float(p)],
        "matrix_raw": {c: rows[c] for c in CORPORA},
    }
    return out


def show(res):
    feats = res["features"]
    print(f"### {res['label']}")
    print("\n| corpus | " + " | ".join(feats) + " |")
    print("|" + "---|" * (len(feats) + 1))
    for c in CORPORA:
        print(f"| {c} | " + " | ".join(f"{res['matrix_raw'][c][f]:.3f}" for f in feats) + " |")
    print("\nz-scores:\n")
    print("| corpus | " + " | ".join(feats) + " |")
    print("|" + "---|" * (len(feats) + 1))
    for c in CORPORA:
        print(f"| {c} | " + " | ".join(f"{x:+.2f}" for x in res["z"][c]) + " |")
    print("\nclass distances:", {k: round(v, 3) for k, v in res["distances"].items()})
    print("verdict:", res["verdict"])
    print("per-feature nearest:", res["per_feature_nearest"])
    print("LOO:", res["leave_one_feature_out"])
    print("Spearman ZL vs IT:", [round(x, 4) for x in res["spearman_ZL_IT"]])
    print("discriminative:", res["discriminative"])
    print()


def main():
    sample = read_csv(DATA / "features_sample.csv")
    full = read_csv(DATA / "features_full.csv")
    feats = list(next(iter(sample.values())).keys())
    res_sample = analyse(sample, feats, "equal-size sample (primary)")
    res_full = analyse(full, feats, "full size (sensitivity)")

    # exploratory: truncate every corpus to NAIBBE's size (11,554 tokens)
    res_min = None
    with open(DATA / "corpora_sample.json", encoding="utf-8") as fh:
        cs = json.load(fh)
    n_min = sum(len(ln) for ln in cs["NAIBBE"])

    def trunc(lines, target):
        out, n = [], 0
        for ln in lines:
            out.append(ln)
            n += len(ln)
            if n >= target:
                break
        return out

    print(f"NAIBBE is only {n_min} tokens; exploratory all-corpus truncation to that size")
    print("is reported in the report but not used for the verdict.")

    rw = read_csv(DATA / "features_rewrap.csv")
    res_rw = analyse(rw, list(next(iter(rw.values())).keys()), "ZL-length rewrap (line features only)")

    out = {"sample": res_sample, "full": res_full, "rewrap": res_rw}

    # is the Voynich value outside the range of the independent controls?
    controls = ["NAIBBE", "TIMM", "LATIN", "ITALIAN"]
    rc = {}
    for f in feats:
        vals = [sample[c][f] for c in controls]
        zl, it = sample["ZL"][f], sample["IT"][f]
        rc[f] = {
            "ZL": zl, "IT": it, "ctrl_min": min(vals), "ctrl_max": max(vals),
            "ZL_outside": bool(zl < min(vals) or zl > max(vals)),
            "IT_outside": bool(it < min(vals) or it > max(vals)),
        }
    out["range_check"] = rc
    print("range check (independent controls NAIBBE, TIMM, LATIN, ITALIAN):")
    for f, v in rc.items():
        print(f"  {f}: ZL {v['ZL']:.4f} IT {v['IT']:.4f} controls [{v['ctrl_min']:.4f}, {v['ctrl_max']:.4f}] ZL_out={v['ZL_outside']} IT_out={v['IT_outside']}")
    min_path = DATA / "features_min.csv"
    if min_path.exists():
        mins = read_csv(min_path)
        res_min = analyse(mins, feats, "size-matched 11,554 tokens (exploratory, post-hoc)")
        out["min_size"] = res_min
    with open(DATA / "verdict.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    for r in [out[k] for k in ("sample", "full", "rewrap", "min_size") if k in out]:
        show(r)


if __name__ == "__main__":
    main()
