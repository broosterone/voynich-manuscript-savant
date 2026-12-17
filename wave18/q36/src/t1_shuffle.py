#!/usr/bin/env python3
"""T1 (= C1): within-word exchangeability of the S127 hypothesis.

Statistics h2, F7b, F4raw on a corpus against its within-word shuffle ensemble
(200 shuffles, seed 20261217). Writes data/t1_results.json.
"""
import json
import os
import sys

import numpy as np

from q36lib import DATA, POSITIONS, entropy, load_corpora, to_units

N_SHUF = 200
SEED = 20261217


def flatten(unit_lines):
    k_vocab = {}
    ids, lens, wline = [], [], []
    for li, ln in enumerate(unit_lines):
        for w in ln:
            if not w:
                continue
            row = [k_vocab.setdefault(u, len(k_vocab)) for u in w]
            ids.extend(row)
            lens.append(len(row))
            wline.append(li)
    ids = np.asarray(ids, dtype=np.int64)
    lens = np.asarray(lens, dtype=np.int64)
    wline = np.asarray(wline, dtype=np.int64)
    starts = np.concatenate([[0], np.cumsum(lens)[:-1]])
    word_ids = np.repeat(np.arange(len(lens)), lens)
    pos_in_word = np.arange(len(ids)) - starts[word_ids]
    return {"ids": ids, "lens": lens, "wline": wline, "word_ids": word_ids,
            "pos_in_word": pos_in_word, "k": len(k_vocab),
            "n_units": int(len(ids)), "n_words": int(len(lens))}


def stats(seq, F):
    ids, word_ids, k = F["ids"], F["word_ids"], F["k"]
    n = len(seq)
    same = word_ids[:-1] == word_ids[1:]
    x, y = seq[:-1][same], seq[1:][same]
    bc = np.bincount(x * k + y, minlength=k * k)
    pc = np.bincount(x, minlength=k)
    h2 = entropy(bc) - entropy(pc)

    lens, pos = F["lens"], F["pos_in_word"]
    last = pos == lens[word_ids] - 1
    first = pos == 0
    last_of_word = seq[last]          # one per word
    first_of_word = seq[first]        # one per word
    wline = F["wline"]
    # word index inside its line
    line_start = np.searchsorted(wline, np.arange(wline.max() + 1))
    widx = np.arange(len(wline)) - line_start[wline]
    line_len = np.bincount(wline)
    ok = line_len[wline] >= 5
    pos_lab = np.where(widx == 0, 0, np.where(widx == 1, 1,
                 np.where(widx == line_len[wline] - 1, 4,
                 np.where(widx == line_len[wline] - 2, 3, 2))))
    cls = last_of_word
    joint = np.zeros((k, len(POSITIONS)))
    np.add.at(joint, (cls[ok], pos_lab[ok]), 1)
    npos = joint.sum()
    pa, pb, pj = joint.sum(1) / npos, joint.sum(0) / npos, joint / npos
    nz = pj > 0
    mi = float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())
    hs, hp = entropy(joint.sum(1)), entropy(joint.sum(0))
    f7b = mi / np.sqrt(hs * hp) if hs and hp else float("nan")

    # F4 raw: last unit of word i, first unit of word i+1, same line
    a, b = last_of_word[:-1], first_of_word[1:]
    same_line = wline[:-1] == wline[1:]
    a, b = a[same_line], b[same_line]
    joint2 = np.zeros((k, k))
    np.add.at(joint2, (a, b), 1)
    n2 = joint2.sum()
    pa2, pb2, pj2 = joint2.sum(1) / n2, joint2.sum(0) / n2, joint2 / n2
    nz2 = pj2 > 0
    f4 = float((pj2[nz2] * np.log2(pj2[nz2] / (pa2[:, None] * pb2[None, :])[nz2])).sum())
    return {"h2": h2, "f7b": f7b, "f4": f4}


def shuffle(F, rng):
    n = len(F["ids"])
    o1 = np.lexsort((rng.random(n), F["word_ids"]))
    o2 = np.lexsort((rng.random(n), F["word_ids"]))
    out = np.empty(n, dtype=np.int64)
    out[o1] = F["ids"][o2]
    return out


def run_corpus(name, unit_lines):
    F = flatten(unit_lines)
    rng = np.random.default_rng(SEED)
    obs = stats(F["ids"], F)
    ens = {m: [] for m in ("h2", "f7b", "f4")}
    for _ in range(N_SHUF):
        st = stats(shuffle(F, rng), F)
        for m in ens:
            ens[m].append(st[m])
    # extra H-output control: one more shuffle, judged against the ensemble
    syn = stats(shuffle(F, rng), F)
    res = {"n_units": F["n_units"], "n_words": F["n_words"], "alphabet": F["k"],
           "mean_len": F["n_units"] / F["n_words"], "obs": obs, "stats": {}}
    for m in ("h2", "f7b", "f4"):
        arr = np.asarray(ens[m])
        mu, sd = float(arr.mean()), float(arr.std(ddof=1))
        z = (obs[m] - mu) / sd
        p = (1 + int(np.sum(np.abs(arr - mu) >= abs(obs[m] - mu)))) / (N_SHUF + 1)
        zs = (syn[m] - mu) / sd
        ps = (1 + int(np.sum(np.abs(arr - mu) >= abs(syn[m] - mu)))) / (N_SHUF + 1)
        res["stats"][m] = {"obs": obs[m], "ens_mean": mu, "ens_sd": sd, "z": z,
                           "p": p, "syn": syn[m], "syn_z": zs, "syn_p": ps}
    n_rej = sum(1 for m in res["stats"] if res["stats"][m]["p"] <= 0.01)
    res["C1_rejected"] = n_rej >= 2
    res["n_rejected_stats"] = n_rej
    return res


def main():
    names = sys.argv[1:] or ["ZL", "IT", "GC", "LATIN", "ITALIAN", "HEBREW"]
    corp = load_corpora()
    out = {}
    for name in names:
        lines, kind = corp[name]
        ul = to_units(lines, kind)
        print(f"{name}: {sum(len(l) for l in ul)} words", flush=True)
        out[name] = run_corpus(name, ul)
        r = out[name]
        print(f"  C1 rejected={r['C1_rejected']} " +
              " ".join(f"{m}: p={r['stats'][m]['p']:.3f} z={r['stats'][m]['z']:.1f}"
                       for m in ("h2", "f7b", "f4")), flush=True)
        with open(os.path.join(DATA, "t1_results.json"), "w") as f:
            json.dump(out, f, indent=1)
    print("done")


if __name__ == "__main__":
    main()
