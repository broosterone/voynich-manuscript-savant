#!/usr/bin/env python3
"""Descriptive metrics (pre-registered) for a captured solver run."""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import chi2

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LM_TEXT = ROOT / "data" / "latin_lm.txt"
GELLIUS = Path("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave2/c2-solver/data/latin_plain.txt")

sys.path.insert(0, str(HERE))
from solver import ALPHABET, CharLM

LM = CharLM(order=5)
LM.train(LM_TEXT.read_text(encoding="utf-8").splitlines())
LATIN_STREAM = "".join(c for line in LM_TEXT.read_text(encoding="utf-8").splitlines()
                       for c in line.lower() if "a" <= c <= "z")
LATIN_UNI = Counter(LATIN_STREAM)
LATIN_N = sum(LATIN_UNI.values())
LATIN_BIGRAMS = {LATIN_STREAM[i:i+2] for i in range(len(LATIN_STREAM) - 1)}

def metrics(lines, token_letters=None):
    text = "".join(lines)
    n = len(text)
    out = {}
    # M1 chi-square vs Latin unigram. Letters with zero mass in the Latin
    # corpus have zero expected count and cannot enter the sum; they are
    # reported separately and the df is adjusted (#present - 1).
    obs = Counter(text)
    present = [c for c in ALPHABET if LATIN_UNI.get(c, 0) > 0]
    exp = {c: n * LATIN_UNI[c] / LATIN_N for c in present}
    stat = sum((obs.get(c, 0) - exp[c]) ** 2 / exp[c] for c in present)
    out["M1_chi2"] = stat
    out["M1_df"] = len(present) - 1
    out["M1_p"] = float(chi2.sf(stat, len(present) - 1))
    out["M1_letters_excluded"] = [c for c in ALPHABET if LATIN_UNI.get(c, 0) == 0]
    out["M1_counts_excluded_letters"] = {c: obs.get(c, 0) for c in out["M1_letters_excluded"]}
    # M3 mean 5-gram log-prob per letter
    out["M3_lm_logp_per_letter"] = LM.score(text) / max(1, n)
    # M5 bigram coverage
    bigrams = [text[i:i+2] for i in range(n - 1)]
    out["M5_bigram_coverage"] = float(np.mean([b in LATIN_BIGRAMS for b in bigrams])) if bigrams else None
    out["letters"] = n
    if token_letters is not None:
        out["M2_attested_token_fraction"] = float(np.mean([t in LATIN_STREAM for t in token_letters]))
        lens = [len(t) for t in token_letters]
        out["M4_mean_token_length"] = float(np.mean(lens))
        dist = Counter(lens)
        out["M4_length_distribution"] = {str(k): dist[k] / len(lens) for k in sorted(dist)}
        out["tokens"] = len(token_letters)
    return out

def stability(restarts):
    tops = [r["top_letter"] for r in restarts]
    atoms = sorted(tops[0])
    agree_all = np.mean([len({t[a] for t in tops}) == 1 for a in atoms])
    pairs = [(0, 1), (0, 2), (1, 2)]
    pair_agree = [np.mean([tops[i][a] == tops[j][a] for a in atoms]) for i, j in pairs]
    return {"atoms": len(atoms), "agreement_all3": float(agree_all),
            "pairwise": {f"{i}-{j}": float(v) for (i, j), v in zip(pairs, pair_agree)},
            "mean_pairwise": float(np.mean(pair_agree))}

def mapping_summary(restarts, best):
    top = restarts[best]["top_letter"]
    by_letter = Counter(top.values())
    return {"per_letter_atom_counts": {c: by_letter.get(c, 0) for c in ALPHABET},
            "letters_used": len(by_letter),
            "atoms": len(top)}

def main():
    out = {}
    for name in ("manuscript", "null"):
        d = ROOT / "results" / name
        lines = [l for l in (d / "decoded.txt").read_text().splitlines() if l]
        tl = json.loads((d / "token_letters.json").read_text())
        restarts = json.loads((d / "restarts.json").read_text())
        metrics_d = json.loads((d / "metrics.json").read_text())
        out[name] = {
            "metrics": metrics(lines, tl),
            "stability": stability(restarts),
            "mapping": mapping_summary(restarts, metrics_d["restart"]),
            "lm_score": metrics_d["lm_score"],
            "restart_scores": metrics_d["restart_scores"],
            "best_restart": metrics_d["restart"],
            "atoms": metrics_d["atoms"],
        }
    import re
    g_lines = [l for l in GELLIUS.read_text(encoding="utf-8").splitlines() if l.strip()]
    g_text = ["".join(c for c in l.lower() if "a" <= c <= "z") for l in g_lines]
    g_tokens = [w for l in g_lines for w in re.findall(r"[a-z]+", l.lower())]
    out["latin_reference"] = {"metrics": metrics(g_text, g_tokens)}
    (ROOT / "results" / "stats.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
