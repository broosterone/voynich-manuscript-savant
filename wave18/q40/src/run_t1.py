"""T1 runner: manuscript scans (ZL, IT), both directions, T1a/T1b."""
import json
import sys
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus
import t1

ROOT = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
OUT = os.path.join(HERE, "..", "data")


def scan_corpus(segs, label, results):
    vocab = {}
    enc = t1.encode_segments(segs, vocab)
    inv = {v: k for k, v in vocab.items()}
    for direction in ("ltr", "rtl"):
        for mode in ("T1a", "T1b"):
            for free_cover in (True, False):
                res = t1.t1_scan(enc, direction, mode, free_cover)
                b = t1.best_sign(res)
                key = f"{label}|{direction}|{mode}|free={free_cover}"
                results[key] = {
                    "best": inv[b],
                    "best_E": res[b]["E"],
                    "best_cov": res[b]["cov"],
                    "best_windows": res[b]["windows"],
                    "best_freq": res[b]["freq"],
                    "signs": {inv[c]: {k: (round(v, 6) if isinstance(v, float)
                                           else v) for k, v in r.items()}
                              for c, r in res.items()},
                }
                print(f"{key:38s} best={inv[b]:4s} E={res[b]['E']:6d} "
                      f"cov={res[b]['cov']:.4f} windows={res[b]['windows']}")


def main():
    os.makedirs(OUT, exist_ok=True)
    results = {}
    zl = corpus.load_zl(ROOT)
    it = corpus.load_it(ROOT)
    scan_corpus(zl, "ZL", results)
    scan_corpus(it, "IT", results)
    # per Currier language
    for lang in ("A", "B"):
        scan_corpus([s for s in zl if s.get("lang") == lang], f"ZL-{lang}",
                    results)
        scan_corpus([s for s in it if s.get("lang") == lang], f"IT-{lang}",
                    results)
    with open(os.path.join(OUT, "t1_manuscript.json"), "w") as fh:
        json.dump(results, fh, indent=1)


if __name__ == "__main__":
    main()
