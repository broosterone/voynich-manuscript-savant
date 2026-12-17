#!/usr/bin/env python3
"""Q62 Part I: whole-set re-read of the Codex fabrication version sequence.

Reads the published evaluation JSONs (data/) and writes data/reread_results.json
plus a text summary. No value is invented: every draw is the published one.
"""
import json, os, statistics
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

MEASURES = [
    "repetition_immediate_rapport", "ressemblance_voisins_ecart",
    "debut_de_ligne_bits", "fin_de_ligne_bits", "alignement_vertical_rapport",
    "suites_repetees_rapport", "sens_ordre_des_mots_ecart",
    "types_par_mot", "part_mots_uniques", "longueur_moyenne",
    "entropie_signe_suivant_bits", "mots_existants", "formes_existantes",
]
ORDER_FAMILY = MEASURES[:7]
VOCAB_FAMILY = MEASURES[7:]
SHORT = {
    "repetition_immediate_rapport": "repet",
    "ressemblance_voisins_ecart": "voisins",
    "debut_de_ligne_bits": "debut",
    "fin_de_ligne_bits": "fin",
    "alignement_vertical_rapport": "vertical",
    "suites_repetees_rapport": "suites",
    "sens_ordre_des_mots_ecart": "sens",
    "types_par_mot": "types/mot",
    "part_mots_uniques": "uniques",
    "longueur_moyenne": "longueur",
    "entropie_signe_suivant_bits": "entropie",
    "mots_existants": "mots-ex",
    "formes_existantes": "formes-ex",
}

# 30-draw files: (key, filename, group)
FILES_30 = [
    ("v3_B", "BRUIT.json", "B"), ("v3_A", "BRUIT.json", "A"),
    ("v3t_B", "EVALUATION3_bruit.json", "B"),
    ("v4_B", "EVALUATION4.json", "B"),
    ("v4b_B", "EVALUATION4b.json", "B"),
    ("v4_A_untouched", "EVALUATION4_A_sans_retouche.json", "A"),
    ("v4_A_tuned", "EVALUATION4_A_reglee.json", "A"),
    ("v5_A", "EVALUATION5_A.json", "A"),
    ("v5_B", "EVALUATION5_B_sans_retouche.json", "B"),
    ("v6_A", "EVALUATION6_A.json", "A"),
    ("v6_B", "EVALUATION6_B_sans_retouche.json", "B"),
    ("v7_A", "EVALUATION7_A.json", "A"),
    ("v7_B", "EVALUATION7_B_sans_retouche.json", "B"),
]

# 3-seed files: (key, filename)
FILES_3 = [
    ("v1_B", "EVALUATION.json", "B"), ("v1_A", "EVALUATION.json", "A"),
    ("v2_B", "EVALUATION2.json", "B"), ("v2_A_no", "EVALUATION2.json", "A_sans_retouche"),
    ("v2_A_3r", "EVALUATION2.json", "A_trois_reglages"),
    ("v3_B_3", "EVALUATION3.json", "B"), ("v3_A_3", "EVALUATION3.json", "A_sans_retouche"),
]

PRINTED_COUNTS = {  # reproduced from the Codex RAPPORT
    "v3_B": 9, "v3t_B": 8, "v4_B": 10, "v4b_B": 7,
    "v4_A_untouched": 10, "v4_A_tuned": 9, "v3_A": 7,
    "v7_A": 8, "v7_B": 11,
}


def load_refs():
    ref = json.load(open(os.path.join(DATA, "REFERENCES.json")))
    out = {g: dict(ref[f"voynich_ZL_{g}"]) for g in ("A", "B")}
    # the two form measures are not in REFERENCES.json: take the manuscript
    # reference recorded in the published bilan (identical to FORMES.json).
    for g, f in (("B", "EVALUATION4b.json"), ("A", "EVALUATION4_A_reglee.json")):
        bil = json.load(open(os.path.join(DATA, f)))["bilan"]
        for m, cell in bil.items():
            if m in out[g] and cell.get("voynich_ZL") is not None:
                assert abs(out[g][m] - cell["voynich_ZL"]) < 1e-9, (g, m)
            if m not in out[g] and cell.get("voynich_ZL") is not None:
                out[g][m] = cell["voynich_ZL"]
    return out


def draws_30(key, fname, group):
    d = json.load(open(os.path.join(DATA, fname)))
    if group in d and "tirages" in d[group]:
        block = d[group]
    else:
        block = d
    return block["tirages"]


def gapflag(value, lo, hi):
    return not (lo <= value <= hi)


def version_stats(tirages, ref):
    out = {}
    for m in MEASURES:
        vals = [t[m] for t in tirages if m in t]
        if not vals:
            continue
        lo, hi = min(vals), max(vals)
        med = statistics.median(vals)
        sd = statistics.pstdev(vals) if len(vals) > 1 else 0.0
        out[m] = {
            "n": len(vals), "min": lo, "max": hi, "median": med, "sd": sd,
            "zl": ref[m], "gap": gapflag(ref[m], lo, hi),
            "d": (med - ref[m]) / max(sd, 0.05 * abs(ref[m])),
        }
    return out


def main():
    refs = load_refs()
    res = {"versions30": {}, "versions3": {}, "printed_counts": PRINTED_COUNTS}
    for key, fname, group in FILES_30:
        st = version_stats(draws_30(key, fname, group), refs[group])
        gaps = [m for m in MEASURES if st.get(m, {}).get("gap")]
        res["versions30"][key] = {"group": group, "file": fname, "stats": st,
                                  "n_gaps": len(gaps), "gaps": gaps}
        res.setdefault("versions30_raw", {})[key] = draws_30(key, fname, group)

    # 3-seed versions: weak range rule
    for key, fname, group in FILES_3:
        d = json.load(open(os.path.join(DATA, fname)))
        entries = {k: v for k, v in d.items() if k.startswith(group + "_graine")}
        grp = "B" if group.startswith("B") else "A"
        ref = refs[grp]
        per_measure = {}
        for m in MEASURES:
            vals = [v["mesures"][m] for v in entries.values() if m in v["mesures"]]
            if not vals:
                continue
            per_measure[m] = {"n": len(vals), "min": min(vals), "max": max(vals),
                              "zl": ref[m], "gap": gapflag(ref[m], min(vals), max(vals))}
        gaps = [m for m, v in per_measure.items() if v["gap"]]
        res["versions3"][key] = {"group": grp, "file": fname, "n_seeds": len(entries),
                                 "stats": per_measure, "n_gaps": len(gaps), "gaps": gaps}

    # reproduction check
    repro = {}
    for k, printed in PRINTED_COUNTS.items():
        got = res["versions30"].get(k, res["versions3"].get(k))["n_gaps"]
        repro[k] = {"printed": printed, "ours": got, "match": printed == got}
    res["reproduction"] = repro

    # flip accounting, 30-draw chains
    chains = {
        "B": ["v3_B", "v3t_B", "v4_B", "v4b_B", "v5_B", "v6_B", "v7_B"],
        "A": ["v3_A", "v4_A_untouched", "v4_A_tuned", "v5_A", "v6_A", "v7_A"],
    }
    res["flips"] = {}
    for g, chain in chains.items():
        rows = []
        for a, b in zip(chain, chain[1:]):
            ga = set(res["versions30"][a]["gaps"])
            gb = set(res["versions30"][b]["gaps"])
            closes = sorted(ga - gb)
            opens = sorted(gb - ga)
            jac = len(ga & gb) / len(ga | gb) if (ga | gb) else 1.0
            rows.append({"from": a, "to": b, "n_from": len(ga), "n_to": len(gb),
                         "closed": closes, "opened": opens,
                         "n_closed": len(closes), "n_opened": len(opens),
                         "jaccard": jac,
                         "admissible_a": len(gb) < len(ga),
                         "admissible_b": len(opens) == 0})
        res["flips"][g] = rows

    # admissibility (a)+(b)+(c): c uses the other-group counterpart of the successor
    counterpart = {"v3t_B": None, "v4_B": "v4_A_untouched", "v4b_B": "v4_A_tuned",
                   "v5_B": "v5_A", "v6_B": "v6_A", "v7_B": "v7_A"}
    a_prev = {"v4_A_untouched": "v3_A", "v4_A_tuned": "v3_A", "v5_A": "v4_A_tuned",
              "v6_A": "v5_A", "v7_A": "v6_A"}
    for row in res["flips"]["B"]:
        other = counterpart.get(row["to"])
        if other and other in a_prev:
            g_other = res["versions30"][other]["n_gaps"]
            g_other_prev = res["versions30"][a_prev[other]]["n_gaps"]
            row["other_group"] = {"version": other, "gaps": g_other,
                                  "predecessor": a_prev[other], "gaps_prev": g_other_prev}
            row["admissible_c"] = g_other <= g_other_prev + 1
        else:
            row["other_group"] = None
            row["admissible_c"] = True  # n/a counts as pass (conservative)
        row["admissible_all"] = row["admissible_a"] and row["admissible_b"] and row["admissible_c"]

    # residual geometry
    geom = {}
    for key in chains["B"]:
        st = res["versions30"][key]["stats"]
        d = [st[m]["d"] for m in MEASURES]
        sq = [x * x for x in d]
        tot = sum(sq)
        vocab_share = sum(sq[i] for i, m in enumerate(MEASURES) if m in VOCAB_FAMILY) / tot if tot else 0.0
        geom[key] = {"d": dict(zip(MEASURES, d)), "norm2": tot, "vocab_share": vocab_share}
    def cos(u, v):
        nu = sum(x * x for x in u) ** 0.5; nv = sum(x * x for x in v) ** 0.5
        return sum(x * y for x, y in zip(u, v)) / (nu * nv) if nu and nv else 0.0
    pairs = [("v3_B", "v4_B"), ("v4_B", "v4b_B"), ("v4b_B", "v6_B"), ("v6_B", "v7_B"), ("v3_B", "v7_B")]
    geom_cos = {f"{a}|{b}": cos([geom[a]["d"][m] for m in MEASURES], [geom[b]["d"][m] for m in MEASURES]) for a, b in pairs}
    res["geometry"] = {"versions": geom, "cosine": geom_cos}

    # common gaps across page groups at the same stage
    stage_pairs = [("v4_B", "v4_A_untouched"), ("v4b_B", "v4_A_tuned"),
                   ("v5_B", "v5_A"), ("v6_B", "v6_A"), ("v7_B", "v7_A")]
    common = {}
    for b, a in stage_pairs:
        gb, ga = set(res["versions30"][b]["gaps"]), set(res["versions30"][a]["gaps"])
        common[f"{b}|{a}"] = {"gaps_B": len(gb), "gaps_A": len(ga), "common": sorted(gb & ga),
                              "n_common": len(gb & ga)}
    res["common_gaps"] = common

    # effective dimensionality of the 30-draw noise (exploratory)
    def eff_dim(key):
        tirages = res["versions30_raw"][key]
        X = []
        for m in MEASURES:
            vals = [t[m] for t in tirages if m in t]
            mu, sd = statistics.mean(vals), statistics.pstdev(vals)
            X.append([(v - mu) / sd if sd else 0.0 for v in vals])
        X = np.array(X)
        C = np.corrcoef(X)
        lam = np.linalg.eigvalsh(C)
        lam = lam[lam > 1e-9]
        return float(lam.sum() ** 2 / (lam ** 2).sum())
    res["eff_dim"] = {k: eff_dim(k) for k in ("v3_B", "v4b_B", "v7_B")}

    json.dump(res, open(os.path.join(DATA, "reread_results.json"), "w"), indent=1)

    # ---- text summary ----
    print("REPRODUCTION")
    for k, v in repro.items():
        print(f"  {k:18s} printed {v['printed']:2d}  ours {v['ours']:2d}  {'OK' if v['match'] else 'MISMATCH'}")
    print("\nGAP COUNTS (30 draws)")
    for k, v in res["versions30"].items():
        print(f"  {k:18s} {v['group']}  {v['n_gaps']:2d}  {[SHORT[m] for m in v['gaps']]}")
    print("\n3-SEED VERSIONS (weak range rule, reported separately)")
    for k, v in res["versions3"].items():
        print(f"  {k:12s} {v['group']} seeds {v['n_seeds']}  {v['n_gaps']:2d}  {[SHORT[m] for m in v['gaps']]}")
    print("\nFLIPS")
    for g, rows in res["flips"].items():
        print(f" {g} chain")
        for r in rows:
            print(f"  {r['from']:16s}->{r['to']:16s} {r['n_from']:2d}->{r['n_to']:2d}  closed {[SHORT[m] for m in r['closed']]}  opened {[SHORT[m] for m in r['opened']]}  adm(a,b)={r['admissible_a']},{r['admissible_b']}")
    print("\nGEOMETRY")
    for k, v in geom.items():
        print(f"  {k:10s} |d|^2 {v['norm2']:8.2f}  vocab share {v['vocab_share']:.2f}")
    print("  cosines:", {k: round(v, 2) for k, v in geom_cos.items()})
    for r in res["flips"]["B"]:
        print(f"  admissible {r['from']}->{r['to']}: a={r['admissible_a']} b={r['admissible_b']} c={r['admissible_c']} all={r['admissible_all']}")


if __name__ == "__main__":
    main()
