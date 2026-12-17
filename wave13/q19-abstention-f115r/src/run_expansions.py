"""Q19 Part B: out-of-neighbourhood test of the Davis expansions f=te, p=ke.

Reads ZL3b (primary) and IT2a (replication). Writes data/expansions_<corpus>.json.
Pre-registration: ../PRE-REGISTRATION.md
"""
import json
import math
import random
import sys
from collections import Counter

sys.path.insert(0, ".")
from lib_q19 import (SHARED, WBModel, build_models, delta_occurrences,
                     delta_with_models, fold_of, load_words, mean, normal_ci,
                     occurrences, page_bootstrap, page_order, power_from,
                     shuffle_c1, synthesize)

# glyph, alternative context x
SPECS = [("f", "t"), ("p", "k"), ("te", "t"), ("ke", "k"), ("t", "t"),
         ("k", "k"), ("c", "c"), ("d", "d"), ("o", "o"), ("a", "a"),
         ("h", "h"), ("l", "l"), ("r", "r"), ("s", "s"), ("y", "y"),
         ("q", "q")]


def profile(words, glyph):
    occ = occurrences(words, glyph, min_after=0)
    L = len(glyph)
    start = sum(1 for (_, _, i, _, _) in occ if i == 0)
    end = sum(1 for (page, wi, i, _, _) in occ
              if i + L == len(words[wi][2]))
    total = len(occ)
    return {"total": total, "start": start, "end": end,
            "start_share": start / total if total else None,
            "end_share": end / total if total else None}


def next_char_table(words, glyph):
    occ = occurrences(words, glyph, min_after=1)
    cnt = Counter(o[3] for o in occ)
    tot = sum(cnt.values())
    return {"n": tot, "dist": {c: v / tot for c, v in cnt.most_common()}}


def run_corpus(name, path, out):
    words, kept, dropped = load_words(path)
    pages = page_order(words)
    models = build_models(words, pages)
    res = {"corpus": name, "tokens": kept, "dropped_non_eva": dropped,
           "pages": len(pages)}

    refs = {}
    for glyph, x in SPECS:
        level = 0.975 if glyph in ("f", "p") else 0.95
        rows = delta_with_models(words, glyph, x, models, pages)
        refs[glyph] = page_bootstrap(rows, level=level)
        refs[glyph]["x"] = x
        refs[glyph]["next_char"] = next_char_table(words, glyph)
        refs[glyph]["profile"] = profile(words, glyph)
    res["references"] = refs

    # power to detect the natural te / ke effect at the f / p sample sizes
    te_vals = [d for _, d, _ in delta_with_models(words, "te", "t", models, pages)]
    ke_vals = [d for _, d, _ in delta_with_models(words, "ke", "k", models, pages)]
    res["power_f"] = power_from(te_vals, refs["f"]["n"])
    res["power_p"] = power_from(ke_vals, refs["p"]["n"])

    # permutation of the immediate neighbour
    def model_for_page(page):
        return models[fold_of(pages, page)]
    res["shuffle_f"] = shuffle_c1(words, "f", "t", model_for_page, None, pages)
    res["shuffle_p"] = shuffle_c1(words, "p", "k", model_for_page, None, pages)

    # synthetic Davis world: 50% of te -> F, ke -> P
    rng = random.Random(20261216)
    syn = synthesize(words, rng)
    syn_pages = page_order(syn)
    syn_models = build_models(syn, syn_pages)
    syn_res = {}
    for glyph, x, label in [("F", "t", "f_from_te"), ("P", "k", "p_from_ke"),
                            ("te", "t", "te_left"), ("ke", "k", "ke_left")]:
        rows = delta_with_models(syn, glyph, x, syn_models, syn_pages)
        syn_res[label] = page_bootstrap(rows, level=0.95)
    res["synthetic_world"] = syn_res

    out[name] = res


def main():
    out = {}
    run_corpus("ZL", SHARED + "/ZL3b-n.txt", out)
    run_corpus("IT", SHARED + "/IT2a-n.txt", out)
    with open("data/expansions.json", "w") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    for corpus, res in out.items():
        print("====", corpus, "tokens", res["tokens"], "pages", res["pages"])
        for g in ["f", "p", "t", "k", "te", "ke"]:
            r = res["references"][g]
            print(f"  Delta_{g}(x={r['x']}): {r['mean']:+.4f} "
                  f"[{r['ci_lo']:+.4f},{r['ci_hi']:+.4f}] n={r['n']} level={r['level']}")
        print("  power_f", round(res["power_f"], 3), "power_p", round(res["power_p"], 3))
        print("  shuffle_f", {k: round(v, 4) for k, v in res["shuffle_f"].items()})
        print("  shuffle_p", {k: round(v, 4) for k, v in res["shuffle_p"].items()})
        for k, v in res["synthetic_world"].items():
            print(f"  synth {k}: {v['mean']:+.4f} [{v['ci_lo']:+.4f},{v['ci_hi']:+.4f}] n={v['n']}")


if __name__ == "__main__":
    main()
