"""M4 run: abbreviation simulation and S_dep measurement.

Writes data/results.json and data/v4_seeds.csv.  Deterministic (seeds fixed in
PRE-REGISTRATION.md).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import abbrev  # noqa: E402
import alphabet  # noqa: E402
import corpora  # noqa: E402
import sdep  # noqa: E402

DATA = HERE.parent / "data"
SEED = sdep.SEED
N_PERM = sdep.N_PERM

MARK_GLYPH = {"~": "c", "3": "'", "9": "cfh", "4": "x", "5": "b",
              "6": "j", "7": "v", "8": "z", ".": "u", "&": "u"}


def round_rec(d):
    return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in d.items()}


def main():
    DATA.mkdir(exist_ok=True)
    results = {"meta": {"seed": SEED, "n_perm": N_PERM,
                        "prereg_sha256": open(DATA / "pre_registration.sha256").read().split()[0]}}

    # ---------------- ZL glyph inventory and known answers -----------------
    zl = corpora.load_zl()
    zl_counts = alphabet.symbol_counts([g for line in zl for w in line for g in w])
    glyph_order = [g for g, _ in sorted(zl_counts.items(), key=lambda kv: (-kv[1], kv[0]))]
    alpha_b = glyph_order[:23]
    alpha_20 = glyph_order[:20]

    ka = {}
    ka["ZL"] = round_rec(sdep.sdep(zl))
    caesar = corpora.load_caesar()
    ka["LATIN_RAW"] = round_rec(sdep.sdep(corpora.to_units(caesar)))
    timm = corpora.load_timm()
    ka["TIMM"] = round_rec(sdep.sdep(timm))
    ka["pass_ZL"] = 0.175 <= ka["ZL"]["Delta"] <= 0.185
    ka["pass_LATIN"] = 0.027 <= ka["LATIN_RAW"]["Delta"] <= 0.037
    results["known_answers"] = ka
    results["glyph_order"] = glyph_order
    print("known answers", json.dumps(ka), flush=True)
    if not (ka["pass_ZL"] and ka["pass_LATIN"]):
        results["calibration_failure"] = True
        (DATA / "results.json").write_text(json.dumps(results, indent=1))
        print("CALIBRATION FAILURE")
        return 1

    # ---------------- corpora ---------------------------------------------
    only = sys.argv[1:]
    corpora_in = {"CAESAR": caesar}
    if not only or "AUGUSTINE" in only:
        corpora_in["AUGUSTINE"] = corpora.load_augustine()
    if only:
        corpora_in = {k: v for k, v in corpora_in.items() if k in only}
    all_res = {}
    v4_rows = []
    for cname, lines in corpora_in.items():
        print(f"== {cname}: {sum(map(len, lines))} words, {len(lines)} lines", flush=True)
        letters = alphabet.symbol_counts([w for line in lines for w in line])
        maps = {
            "ALPHA-B": alphabet.letter_glyph_map(letters, alpha_b, 23),
            "ALPHA-20": alphabet.letter_glyph_map(letters, alpha_20, 19),
        }
        streams = {
            "V0": lines,
            "V1": abbrev.apply_to_lines(lines, "mech"),
            "V2": abbrev.apply_to_lines(lines, "oracle"),
            "V3": abbrev.apply_to_lines(lines, "stream"),
        }
        v1_lengths = [len(t) for line in streams["V1"] for t in line]
        assert len(v1_lengths) == sum(map(len, lines)), "V1 must keep one token per word"
        rng_shuffle = np.random.default_rng(SEED)
        v5 = [[w for w in rng_shuffle.permutation(line)] for line in streams["V1"]]

        prev = {}
        ppath = DATA / f"results_{cname}.json"
        if ppath.exists():
            try:
                prev = json.loads(ppath.read_text())["corpora"][cname]
            except Exception:
                prev = {}
        cond = prev.get("conditions", {})
        boot = prev.get("bootstrap", {})

        def save():
            partial = {"known_answers": ka, "glyph_order": glyph_order,
                       "corpora": {cname: {"conditions": cond, "bootstrap": boot,
                                           "n_words": sum(map(len, lines)),
                                           "n_lines": len(lines)}}}
            tmp = ppath.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(partial, indent=1))
            tmp.replace(ppath)
            print(f"saved results_{cname}.json", flush=True)

        def run(name, token_lines, mapping=None):
            if name in cond:
                print(f"  {name}: cached Delta={cond[name]['Delta']:.4f}", flush=True)
                return cond[name]
            if mapping is None:
                units = [[[c for c in t] for t in line] for line in token_lines]
            else:
                fallback = alpha_b[-1] if mapping is maps["ALPHA-B"] else alpha_20[-1]
                units = alphabet.map_tokens(token_lines, mapping, fallback)
            r = round_rec(sdep.sdep(units))
            cond[name] = r
            save()
            print(f"  {name}: Delta={r['Delta']:.4f} norm={r['normalised']:.4f} "
                  f"I={r['I_obs']:.4f} null={r['I_perm_mean']:.4f} "
                  f"HA={r['H_A']:.2f} HB={r['H_B']:.2f} VA={r['units_A']} VB={r['units_B']}", flush=True)
            return r

        run("V0_raw", streams["V0"])
        for aname in ("ALPHA-B", "ALPHA-20"):
            m = maps[aname]
            run(f"V0_{aname}", streams["V0"], m)
            run(f"V1_{aname}", streams["V1"], m)
            run(f"V2_{aname}", streams["V2"], m)
        v3_map = dict(maps["ALPHA-B"])
        v3_map.update(MARK_GLYPH)
        run("V3_ALPHA-B", streams["V3"], v3_map)
        run("V5_shuffle_ALPHA-B", v5, maps["ALPHA-B"])
        for s in range(10):
            rng = np.random.default_rng(SEED + s)
            lengths = list(v1_lengths)
            rng.shuffle(lengths)
            v4 = abbrev.truncate_random(lines, lengths)
            run(f"V4_seed{s}_ALPHA-B", v4, maps["ALPHA-B"])
            run(f"V4_seed{s}_ALPHA-20", v4, maps["ALPHA-20"])

        # ------------- paired bootstrap contrasts (ALPHA-B) ----------------
        contrasts = [("V1-V0", "V0", "V1"), ("V2-V0", "V0", "V2"), ("V3-V1", "V1", "V3")]
        maps_for_stream = {"V0": maps["ALPHA-B"], "V1": maps["ALPHA-B"],
                           "V2": maps["ALPHA-B"], "V3": v3_map}
        for label, base, treat in contrasts:
            if label in boot:
                print(f"  boot {label}: cached", flush=True)
                continue
            fixed = (cond[f"{base}_ALPHA-B"]["I_perm_mean"], cond[f"{treat}_ALPHA-B"]["I_perm_mean"])
            b = sdep.paired_bootstrap(
                alphabet.map_tokens(streams[base], maps_for_stream[base], alpha_b[-1]),
                alphabet.map_tokens(streams[treat], maps_for_stream[treat], alpha_b[-1]),
                n_boot=499, seed=SEED, fixed_null=fixed)
            boot[label] = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in b.items()}
            print(f"  boot {label}: {boot[label]}", flush=True)
            save()
        all_res[cname] = {"conditions": cond, "bootstrap": boot,
                          "n_words": sum(map(len, lines)), "n_lines": len(lines)}
    results["corpora"] = all_res
    merged = {}
    mpath = DATA / "results.json"
    if mpath.exists():
        try:
            merged = json.loads(mpath.read_text()).get("corpora", {})
        except Exception:
            merged = {}
    merged.update(all_res)
    results["corpora"] = merged
    mpath.write_text(json.dumps(results, indent=1))
    v4_rows = []
    for cn, rec in merged.items():
        for s in range(10):
            for an in ("ALPHA-B", "ALPHA-20"):
                k = f"V4_seed{s}_{an}"
                if k in rec["conditions"]:
                    v4_rows.append([cn, s, an, rec["conditions"][k]["Delta"],
                                    rec["conditions"][k]["normalised"]])
    with open(DATA / "v4_seeds.csv", "w") as fh:
        fh.write("corpus,seed,alphabet,Delta,normalised\n")
        for row in v4_rows:
            fh.write(",".join(str(x) for x in row) + "\n")
    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
