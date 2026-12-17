#!/usr/bin/env python3
"""EXPLORATORY (post-hoc, not pre-registered): why does VIG show F4 ~ 0.15,
and what copy strength would a self-citation generator need to reach ZL's F4?

Not part of the pre-registered verdict. Writes data/exploratory.json.
"""
import json
import random
import string
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "wave2" / "e1-bounds" / "src"))
import corpus
import ciphers
import metrics
import timm_schinner

SEED = 20261216
OUT = HERE.parent / "data" / "exploratory.json"


def main():
    ref = corpus.load_reference_lines()
    lengths = corpus.zl_line_lengths(ref["ZL"])
    latin_words = corpus.load_latin_words()
    latin_lines = corpus.rewrap(latin_words, lengths)
    res = {}

    # 1. Vigenere key-length dependence
    rng = random.Random(SEED)
    randkey = "".join(rng.choice(string.ascii_lowercase) for _ in range(200))
    for name, key in [("key3", "voz"), ("key7", "voynich"), ("key12", "voynichsubq"),
                      ("key200_random", randkey)]:
        out, _ = ciphers.vigenere(latin_lines, key)
        r = metrics.compute(out, "letters", nperm=199)
        res[f"VIG_{name}"] = {"h2": r["h2"], "F4": r["mi_within"]["Delta"],
                              "F5": r["mi_break"]["Delta"],
                              "F7b": r["pos_lastglyph"]["NMI"]}

    # 2. self-citation copy-strength sweep (Timm grammar, p_copy varied)
    def selfcite(n_words, p_copy, seed):
        rng = random.Random(seed)
        words, recent, out_lines, cur, target, li = [], [], [], [], None, 0
        while len(words) < n_words:
            if target is None:
                target = max(1, lengths[li % len(lengths)])
                li += 1
            r = rng.random()
            if words and r < p_copy:
                src = rng.choice(recent) if (recent and rng.random() < 0.7) else rng.choice(words)
                w = list(src)
                if rng.random() < 0.25:
                    w = timm_schinner.mutate(rng, w)
            elif words and r < p_copy + (1 - p_copy) / 2:
                w = timm_schinner.mutate(rng, words[-1])
            else:
                w = timm_schinner.new_word(rng)
            if not w:
                w = timm_schinner.new_word(rng)
            words.append(w)
            recent.append(w)
            if len(recent) > 300:
                recent.pop(0)
            cur.append("".join(w))
            if len(cur) >= target:
                out_lines.append(cur)
                cur, target = [], None
        if cur:
            out_lines.append(cur)
        return out_lines

    for pc in (0.55, 0.80, 0.95):
        lines = selfcite(len(latin_words), pc, SEED)
        r = metrics.compute(lines, "eva", nperm=199)
        res[f"selfcite_p{int(pc*100):02d}"] = {"h2": r["h2"], "F4": r["mi_within"]["Delta"],
                                              "F5": r["mi_break"]["Delta"],
                                              "F7b": r["pos_lastglyph"]["NMI"],
                                              "F7a": r["pos_suffix"]["NMI"]}

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    for k, v in res.items():
        print(k, {kk: round(vv, 4) for kk, vv in v.items()})


if __name__ == "__main__":
    main()
