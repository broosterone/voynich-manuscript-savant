#!/usr/bin/env python3
"""G2: pre-registered 4-feature classification of ZL and IT."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
ORDER = ["ZL", "IT", "LATIN", "ITALIAN", "NAIBBE", "TIMM", "SHUF_V"]
NATURAL = ["LATIN", "ITALIAN"]
GENERATED = ["NAIBBE", "TIMM", "SHUF_V"]


def interval(entry, measure):
    if measure == "G2_cv":
        g = entry["G2_cv"]
        se = entry["se"] if entry["se"] == entry["se"] else 0.0
        return g - 1.96 * se, g + 1.96 * se
    lo, hi = entry["match_intervals"][measure][1], entry["match_intervals"][measure][2]
    return lo, hi


def main():
    core = json.loads((DATA / "results_core.json").read_text())
    gain = json.loads((DATA / "results_gain.json").read_text())
    feat = {}
    for name in ORDER:
        c, g = core[name], gain[name]
        feat[name] = {
            "S": interval(c, "S"),
            "F_norm": interval(c, "F_norm"),
            "D_sym": interval(c, "D_sym"),
            "G2_cv": interval(g["full"], "G2_cv"),
            "G2_cv_match": interval(g["match"], "G2_cv"),
        }
    # natural-language reference range per measure (union of LATIN and ITALIAN)
    ref = {}
    for m in ("S", "F_norm", "D_sym", "G2_cv"):
        lo = min(feat[n][m][0] for n in NATURAL)
        hi = max(feat[n][m][1] for n in NATURAL)
        ref[m] = (lo, hi)
    scale = {m: max((ref[m][1] - ref[m][0]) / 2, 1e-3) for m in ref}

    def overlaps(iv, rv):
        return not (iv[1] < rv[0] or iv[0] > rv[1])

    out = {"reference_natural": ref, "corpora": {}}
    for name in ORDER:
        inside = {m: overlaps(feat[name][m], ref[m]) for m in ref}
        nin = sum(inside.values())
        vec = {m: (feat[name][m][0] + feat[name][m][1]) / 2 for m in ref}
        dist = {}
        for ctrl in GENERATED:
            d = 0.0
            for m in ref:
                mid = (feat[ctrl][m][0] + feat[ctrl][m][1]) / 2
                d += ((vec[m] - mid) / scale[m]) ** 2
            dist[ctrl] = math.sqrt(d)
        nearest = min(dist, key=dist.get)
        if nin >= 3:
            verdict = "natural-like"
        elif nin <= 1 and nearest in GENERATED:
            verdict = "constrained/generated-like"
        else:
            verdict = "undetermined/mixed"
        out["corpora"][name] = {
            "features": {m: list(feat[name][m]) for m in ref},
            "inside_natural": inside,
            "n_inside": nin,
            "distance_to_generated": dist,
            "nearest_generated": nearest,
            "verdict": verdict,
        }
    (DATA / "results_classification.json").write_text(json.dumps(out, indent=1))
    print("natural reference range:")
    for m in ref:
        print(f"  {m:7s} [{ref[m][0]:.4f}, {ref[m][1]:.4f}]  scale {scale[m]:.4f}")
    for name in ORDER:
        o = out["corpora"][name]
        print(f"{name:8s} inside {sum(o['inside_natural'].values())}/4 "
              f"nearest {o['nearest_generated']:6s} -> {o['verdict']}")
    print("wrote results_classification.json")


if __name__ == "__main__":
    main()
