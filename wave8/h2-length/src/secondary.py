"""H2 length control - secondary measures.

Per corpus (slots of lines with n >= min_n):
  I(L; S)   L = exact length capped at 10, S = suffix class (last two chars;
            for ZL/IT also the B6 EVA suffix classes), 499 label permutations.
  I(L; first glyph), I(L; last glyph) of the word.
  H(word | L) / H(word) over the pooled vocabulary (count >= 5).
Also the joint length x suffix table for ZL and LATIN.

Usage: python3 secondary.py [min_n] [out.json]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from h2lib import (LEN_CAP, cond_entropy, entropy, eva_suffix_class, mi,  # noqa: E402
                   pvalue, suffix2)
from analyze import build_corpora  # noqa: E402

DATA = HERE.parent / "data"
SEED = 20261216
DRAWS = 499


def main(min_n=5, out=None):
    rng = np.random.default_rng(SEED)
    corpora = build_corpora()
    results = {}
    for name, corp in corpora.items():
        slots = corp.clean_slots(min_n)
        wid = corp.slot_w[slots]
        L = np.minimum(corp.wlen[wid], LEN_CAP)
        first = corp.first_glyph[wid]
        last = corp.last_glyph[wid]
        S2 = np.array([suffix2(corp.vocab[w]) for w in wid], dtype=object)
        s2_ids = {s: i for i, s in enumerate(sorted(set(S2)))}
        S2i = np.array([s2_ids[s] for s in S2], dtype=np.int64)
        res = {"n_slots": int(len(wid)), "H_L": entropy(L), "mean_L": float(L.mean())}
        for label, S in (("suffix2", S2i), ("first_glyph", first), ("last_glyph", last)):
            obs = mi(L, S)
            draws = []
            for _ in range(DRAWS):
                Sp = rng.permutation(S)
                draws.append(mi(L, Sp))
            d = np.array(draws)
            res[label] = {"MI": float(obs), "null_mean": float(d.mean()),
                          "Delta": float(obs - d.mean()), "p": pvalue(obs, d),
                          "H_S": entropy(S),
                          "NMI_H_S": float(obs / entropy(S)) if entropy(S) > 0 else None,
                          "NMI_H_L": float(obs / entropy(L)) if entropy(L) > 0 else None}
        if name in ("ZL", "IT"):
            SB = np.array([eva_suffix_class(corp.vocab[w]) for w in wid], dtype=object)
            sb_ids = {s: i for i, s in enumerate(sorted(set(SB)))}
            SBi = np.array([sb_ids[s] for s in SB], dtype=np.int64)
            obs = mi(L, SBi)
            draws = np.array([mi(L, rng.permutation(SBi)) for _ in range(DRAWS)])
            res["suffix_B6"] = {"MI": float(obs), "null_mean": float(draws.mean()),
                                "Delta": float(obs - draws.mean()), "p": pvalue(obs, draws),
                                "H_S": entropy(SBi),
                                "NMI_H_S": float(obs / entropy(SBi))}
        # pair-level bound: I(A; Lx) and I(B; Ly).
        # Since I(A;B) - I(A;B|L) = I(A;L) - I(A;L|B) <= I(A;L), no length
        # conditioning can remove more than I(A;L) of the boundary dependence.
        x, y, lx, ly, a, b, pslot = corp.pair_arrays(min_n)
        for label, U, Lv in (("pair_last_vs_Lx", a, lx), ("pair_first_vs_Ly", b, ly)):
            obs = mi(U, Lv)
            draws = np.array([mi(U, rng.permutation(Lv)) for _ in range(DRAWS)])
            res[label] = {"MI": float(obs), "null_mean": float(draws.mean()),
                          "Delta": float(obs - draws.mean()), "p": pvalue(obs, draws)}
        # vocabulary constraint by length
        P = corp.pool[wid]
        res["vocab"] = {"H_word": entropy(P), "H_word_given_L": cond_entropy(P, L),
                        "V_pooled": int(corp.V)}
        res["vocab"]["ratio"] = res["vocab"]["H_word_given_L"] / res["vocab"]["H_word"]
        # joint table L x suffix (top suffixes) for description
        top = sorted(set(S2), key=lambda s: -sum(1 for t in S2 if t == s))[:8]
        tab = {}
        for s in top:
            sel = S2 == s
            row = np.bincount(L[sel], minlength=LEN_CAP)
            tab[s] = {"n": int(sel.sum()), "mean_L": float(L[sel].mean()),
                      "len_counts": row.tolist()}
        res["LxS_table"] = tab
        results[name] = res
        print(name, "done", flush=True)
    if out is None:
        out = DATA / ("secondary_%d.json" % min_n)
    with open(out, "w") as fh:
        json.dump(results, fh, indent=1)
    print("written", out)


if __name__ == "__main__":
    min_n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    out = sys.argv[2] if len(sys.argv) > 2 else None
    main(min_n, out)
