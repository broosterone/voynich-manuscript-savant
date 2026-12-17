#!/usr/bin/env python3
"""Apply the pre-registered decision rules to the battery outputs."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from vmetrics import SIGNATURE_KEYS  # noqa: E402

DATA = HERE.parent / "data"
CORPORA = ["ZL", "IT", "LATIN", "ITALIAN", "NAIBBE", "TIMM"]
CONTROLS = ["LATIN", "ITALIAN", "NAIBBE", "TIMM"]
VOY = ["ZL", "IT"]


def ci(boot: dict, corpus: str, layout: str, sig: str):
    entry = boot.get(f"{corpus}|{layout}")
    if entry is None:
        return None
    return entry[sig]


def overlap(a, b) -> bool:
    return not (a["hi"] < b["lo"] or b["hi"] < a["lo"])


def analyze_layout(points: dict, boot: dict | None, shuf: dict | None, layout: str) -> dict:
    out = {}
    for sig in SIGNATURE_KEYS:
        vals = {c: points[c][layout]["values"][sig] for c in CORPORA}
        ctrl = [vals[c] for c in CONTROLS]
        lo, hi = min(ctrl), max(ctrl)
        zl, it = vals["ZL"], vals["IT"]
        zl_out = zl < lo or zl > hi
        it_out = it < lo or it > hi
        same_side = zl_out and it_out and ((zl > hi and it > hi) or (zl < lo and it < lo))
        entry = {
            "values": vals,
            "control_range": [lo, hi],
            "range_rule": bool(same_side),
            "side": ("above" if (same_side and zl > hi) else "below" if same_side else None),
            "pass_ZL": bool(lo <= zl <= hi),
            "pass_IT": bool(lo <= it <= hi),
            "rank_ZL": None,
            "rank_IT": None,
            "ctrl_between_ZL_IT": None,
            "discriminative": None,
            "ci_overlap_controls": [],
        }
        ordered = sorted(vals.values())
        entry["rank_ZL"] = sum(1 for v in ordered if v < zl) + 0.5 * (sum(1 for v in ordered if v == zl) - 1) + 1
        entry["rank_IT"] = sum(1 for v in ordered if v < it) + 0.5 * (sum(1 for v in ordered if v == it) - 1) + 1
        entry["ctrl_between_ZL_IT"] = sum(1 for c in CONTROLS if min(zl, it) < vals[c] < max(zl, it))
        if boot:
            zl_ci = ci(boot, "ZL", layout, sig)
            it_ci = ci(boot, "IT", layout, sig)
            ov = []
            for c in CONTROLS:
                c_ci = ci(boot, c, layout, sig)
                if c_ci is None:
                    continue
                if overlap(zl_ci, c_ci) or overlap(it_ci, c_ci):
                    ov.append(c)
            entry["ci_overlap_controls"] = ov
            entry["discriminative"] = bool(same_side and not ov)
        out[sig] = entry

    # pass counts
    out["_summary"] = {
        "pass_ZL": sum(1 for s in SIGNATURE_KEYS if out[s]["pass_ZL"]),
        "pass_IT": sum(1 for s in SIGNATURE_KEYS if out[s]["pass_IT"]),
        "range_rule": [s for s in SIGNATURE_KEYS if out[s]["range_rule"]],
        "discriminative": [s for s in SIGNATURE_KEYS if out[s]["discriminative"]],
    }
    return out


def profile_distances(points: dict, layout: str) -> dict:
    import math
    vals = {c: [points[c][layout]["values"][s] for s in SIGNATURE_KEYS] for c in CORPORA}
    z = {}
    for j, s in enumerate(SIGNATURE_KEYS):
        col = [vals[c][j] for c in CORPORA]
        m = sum(col) / len(col)
        sd = math.sqrt(sum((x - m) ** 2 for x in col) / (len(col) - 1)) or 1e-12
        for c in CORPORA:
            z.setdefault(c, []).append((vals[c][j] - m) / sd)
    def dist(a, b):
        va, vb = z[a], z[b]
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(va, vb)))
    mid = [0.5 * (x + y) for x, y in zip(z["ZL"], z["IT"])]
    def dist_mid(a):
        va = z[a]
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(va, mid)))
    return {c: {"to_ZL": round(dist(c, "ZL"), 3), "to_IT": round(dist(c, "IT"), 3),
                "to_mid": round(dist_mid(c), 3)} for c in CORPORA}


def main() -> None:
    res = json.loads((DATA / "results.json").read_text())
    points = res["results"]
    boot = json.loads((DATA / "bootstrap.json").read_text()) if (DATA / "bootstrap.json").exists() else None
    shuf = json.loads((DATA / "shuffled.json").read_text()) if (DATA / "shuffled.json").exists() else None
    out = {}
    for layout in res["meta"]["layouts"]:
        out[layout] = {
            "signatures": analyze_layout(points, boot, shuf, layout),
            "profile_distance": profile_distances(points, layout),
        }
        if shuf:
            deltas = {}
            for sig in SIGNATURE_KEYS:
                d = {}
                for c in CORPORA:
                    v = points[c][layout]["values"][sig]
                    v2 = shuf[f"{c}|{layout}"][sig]
                    d[c] = round(v2 - v, 4)
                deltas[sig] = d
            out[layout]["shuffle_delta"] = deltas
    (DATA / "analysis.json").write_text(json.dumps(out, indent=2))

    for layout in out:
        s = out[layout]["signatures"]["_summary"]
        print(f"== layout {layout}")
        print("pass ZL", s["pass_ZL"], "/17  pass IT", s["pass_IT"], "/17")
        print("range rule:", s["range_rule"])
        print("discriminative:", s["discriminative"])
        print("profile distance:")
        for c, d in out[layout]["profile_distance"].items():
            print(f"  {c:<8} {d}")
        print("shuffle delta (order-sensitive if large):")
        for sig in ["1_immed_rep_ratio", "2_adj_edit12_excess_pp", "3_intra_line_seam_bits", "7_peeled_core_lag1_bits"]:
            print("  ", sig, out[layout]["shuffle_delta"][sig])


if __name__ == "__main__":
    main()
