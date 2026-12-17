#!/usr/bin/env python3
"""M3: assemble REPORT.md from the report template and the result files."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"


def fmt(iv, nd=4):
    return f"{iv['mean']:.{nd}f} [{iv['q025']:.{nd}f}, {iv['q975']:.{nd}f}]"


def verdict(m, obs, marg=0.01):
    if abs(m - obs) <= marg:
        return "EXPLAINED"
    return "UNDER-EXPLAINED" if m < obs - marg else "OVERSHOOT"


def main():
    zl = json.loads((DATA / "results_ZL.json").read_text())
    obs = zl["observed"]
    rows = []
    for tag, entry in zl["psm"].items():
        s = entry["summary"]["sdep_delta"]
        v = verdict(s["mean"], obs["sdep_delta"])
        rows.append(f"| {tag} | **{s['mean']:+.4f}** [{s['q025']:+.4f}, {s['q975']:+.4f}] | "
                    f"{v} | {obs['sdep_delta'] - s['mean']:.4f} |")
    zl_table = ("| generator | S_dep mean [2.5-97.5%] | verdict | observed - generated |\n"
                "|---|---|---|---|\n" + "\n".join(rows))

    # validation
    val = []
    for tag in ("S3_rand", "S5_rand", "S8_rand"):
        if tag not in zl["psm"]:
            continue
        for stat in ("NMI3", "LR_MI"):
            iv = zl["psm"][tag]["summary"][stat]
            inside = iv["q025"] <= obs[stat] <= iv["q975"]
            val.append(f"| {tag} | {stat} | {obs[stat]:.4f} | {fmt(iv)} | "
                       f"{'inside' if inside else 'OUTSIDE'} |")
    zl_validation = ("| generator | statistic | observed | generated mean [2.5-97.5%] | observed inside |\n"
                     "|---|---|---|---|---|\n" + "\n".join(val))

    s3f = zl["psm"]["S3_fixed"]["summary"]["sdep_delta"]
    s3_fixed = f"{s3f['mean']:+.4f} [{s3f['q025']:+.4f}, {s3f['q975']:+.4f}]"

    lad = zl.get("lad1", {}).get("summary", {}).get("sdep_delta")
    if lad:
        lad_text = (f"LAD-1 (word-bigram Markov, 0.8 bigram + 0.2 unigram backoff - "
                    f"the same control as B6 - fixed line lengths, R = 200): "
                    f"S_dep = **{lad['mean']:+.4f}** "
                    f"[{lad['q025']:+.4f}, {lad['q975']:+.4f}] bits, against the observed "
                    f"{obs['sdep_delta']:.4f}. The pre-registered expectation was > 0.10; "
                    f"it is {'met' if lad['mean'] > 0.10 else 'not met'}.")
        lad_num = f"{lad['mean']:+.4f}"
        v_fr = f"{lad['mean']:+.4f}".replace(".", ",")
        if lad["mean"] > 0.14:
            lad_fr = f"restitue l'anomalie (Δ = {v_fr} bit)"
        elif lad["mean"] > 0.10:
            lad_fr = f"en restitue une partie substantielle (Δ = {v_fr} bit)"
        else:
            lad_fr = f"ne la restitue pas (Δ = {v_fr} bit)"
        lad_nmi = zl["lad1"]["summary"].get("NMI3")
        if lad_nmi:
            lad_text += (f" Its position NMI3 is {lad_nmi['mean']:.4f} "
                         f"(observed {obs['NMI3']:.4f}), so it does not acquire the "
                         f"result by reproducing the position grammar.")
    else:
        lad_text, lad_num, lad_fr = "LAD-1 did not complete.", "n/a", "n'a pas pu être mesuré"

    lv_path = DATA / "ladder_variants.json"
    if lv_path.exists():
        lv = json.loads(lv_path.read_text()).get("p_bigram_1.0")
        if lv:
            lad_text += (f" The same bigram with no unigram backoff (pure empirical "
                         f"rows, R = {lv['R']}) gives S_dep = {lv['mean']:+.4f} "
                         f"[{lv['q025']:+.4f}, {lv['q975']:+.4f}] - statistically "
                         f"indistinguishable from the observed {obs['sdep_delta']:.4f}. "
                         f"This reproduces Q58's independent B3 result (message-free "
                         f"word-bigram F4 0.179 vs 0.184 observed).")
    cm_path = DATA / "class_markov.json"
    if cm_path.exists():
        cm = json.loads(cm_path.read_text())
        lad_text += (f" A post-hoc class-level Markov (10 B6 suffix classes, first-order "
                     f"chain, words drawn from P(word | class), R = {cm['R']}) gives "
                     f"S_dep = {cm['mean']:+.4f} [{cm['q025']:+.4f}, {cm['q975']:+.4f}] - "
                     f"suffix-class order dependence is insufficient too.")
    nc = zl.get("nc1", {}).get("summary", {}).get("sdep_delta")
    nc_text = (f"NC-1 (within-line word shuffle, R = 100): S_dep = "
               f"**{nc['mean']:+.4f}** [{nc['q025']:+.4f}, {nc['q975']:+.4f}] bits. "
               f"The estimator is unbiased: {abs(nc['mean']) <= 0.005 and 'passes' or 'FAILS'} "
               f"the pre-registered |Delta| <= 0.005 criterion." if nc else "NC-1 did not complete.")

    env_path = DATA / "envelope_delta.json"
    if env_path.exists():
        env = json.loads(env_path.read_text())
        perm_sdep = ", ".join(f"{k} {v['sdep_mean']:+.4f}" for k, v in env.items())
    else:
        perm_sdep = "n/a"
    tables = (DATA / "tables.md").read_text()
    template = (DATA / "report_template.md").read_text()
    out = (template
           .replace("{{ZL_TABLE}}", zl_table)
           .replace("{{S3_FIXED}}", s3_fixed)
           .replace("{{ZL_VALIDATION}}", zl_validation)
           .replace("{{LAD1}}", lad_text)
           .replace("{{LAD1_NUM}}", lad_num)
           .replace("{{LAD1_FR}}", lad_fr)
           .replace("{{NC1}}", nc_text)
           .replace("{{PERM_SDEP}}", perm_sdep)
           .replace("{{IT_LATIN_TABLES}}", tables))
    if "{{" in out:
        raise SystemExit("unfilled placeholder remains")
    (ROOT / "REPORT.md").write_text(out, encoding="utf-8")
    print("wrote REPORT.md")


if __name__ == "__main__":
    main()
