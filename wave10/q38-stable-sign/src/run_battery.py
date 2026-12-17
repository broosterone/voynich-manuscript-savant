"""Run the Q38 battery on Hebrew controls, Voynich transcriptions and variants.

Usage: python3 run_battery.py hebrew|voynich|variants
Writes data/results_<part>.json (incrementally, one record per corpus).
"""
import json
import sys

import corpora as C
import q38

BASE = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/"
N = 33976  # ZL P0 token count, used to size-match the Hebrew references


def hebrew_corpora():
    heb = []
    for b in ["Gen", "Exod", "Lev", "Num", "Deut"]:
        heb += C.hebrew_words_from_wlc("../data/" + b + ".xml")
    kuz = []
    for p in ["kuzari", "kuzari2", "kuzari3", "kuzari4", "kuzari5"]:
        kuz += C.hebrew_words_from_sefaria(["../data/" + p + ".json"])
    return heb, kuz


def run_part(part):
    recs = []
    if part == "hebrew":
        heb, kuz = hebrew_corpora()
        for name, src in [("hebrew-torah", heb), ("hebrew-kuzari", kuz)]:
            H = C.subsample(src, N, 1)
            recs.append(q38.summarize(H, name + "-plain"))
            for k in (2, 3):
                for seed in (10, 11, 12):
                    recs.append(q38.summarize(C.homophonic(H, k, seed), f"{name}-hom{k}-s{seed}"))
            for seed in (10, 11):
                recs.append(q38.summarize(C.homophonic(H, 2, seed, positional=True), f"{name}-poshom2-s{seed}"))
            for seed in (10, 11):
                recs.append(q38.summarize(C.polyphonic(H, seed), f"{name}-poly-s{seed}"))
            for seed in (10, 11, 12, 13, 14):
                recs.append(q38.summarize(C.per_word_permutation(H, seed), f"{name}-perm-s{seed}"))
            for seed in (10, 11):
                recs.append(q38.summarize(C.random_text(H, seed), f"{name}-random-s{seed}"))
            for order in (2, 3):
                for seed in (10, 11):
                    recs.append(q38.summarize(C.markov_text(H, order, seed), f"{name}-markov{order}-s{seed}"))
    elif part == "voynich":
        for name, f in [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"), ("GC", "GC2a-n.txt")]:
            V = C.voynich_words(BASE + f)
            recs.append(q38.summarize(V, f"{name}-P0"))
            for seed in (10, 11, 12, 13, 14):
                recs.append(q38.summarize(C.per_word_permutation(V, seed), f"{name}-perm-s{seed}"))
            for order in (2, 3):
                for seed in (10, 11):
                    recs.append(q38.summarize(C.markov_text(V, order, seed), f"{name}-markov{order}-s{seed}"))
    elif part == "variants":
        # secondary readings: all loci; finals kept; EVA units
        for name, f in [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"), ("GC", "GC2a-n.txt")]:
            V = C.voynich_words(BASE + f, prose_only=False)
            recs.append(q38.summarize(V, f"{name}-all"))
        for name, f in [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")]:
            V = C.voynich_words(BASE + f)
            U = C.eva_units(V)
            recs.append(q38.summarize(U, f"{name}-units"))
            for order in (2, 3):
                for seed in (10, 11):
                    recs.append(q38.summarize(C.markov_text(U, order, seed), f"{name}-units-markov{order}-s{seed}"))
        cur = C.voynich_words_by_currier(BASE + "ZL3b-n.txt")
        for lab in ("A", "B"):
            recs.append(q38.summarize(cur[lab], f"ZL-P0-Currier{lab}"))
        heb, kuz = hebrew_corpora()
        for name, src in [("hebrew-torah", heb), ("hebrew-kuzari", kuz)]:
            H = C.subsample(src, N, 1)
            recs.append(q38.summarize(C.position_template_text(H, 10), f"{name}-postemplate-s10"))
        for name, f in [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"), ("GC", "GC2a-n.txt")]:
            V = C.voynich_words(BASE + f)
            recs.append(q38.summarize(C.position_template_text(V, 10), f"{name}-postemplate-s10"))
        heb, kuz = hebrew_corpora()
        H = C.subsample(heb, N, 1)
        recs.append(q38.summarize(C.hebrew_words_from_wlc("../data/Gen.xml", merge_finals=False), "hebrew-torah-finals-kept-gen"))
    with open(f"../data/results_{part}.json", "w", encoding="utf-8") as fh:
        json.dump(recs, fh, ensure_ascii=False, indent=1)
    for r in recs:
        print(f"{r['corpus']:34s} tok={r['tokens']:6d} signs={r['signs']:3d} cases={r['cases']:5d} "
              f"acc={r['acc']:.3f} base={r['base']:.3f} skill={r['skill']:+.3f} nskill={r['nskill']:+.3f} "
              f"doublet={r['doublet']:.2f} top5={r['top5']:.2f}")


if __name__ == "__main__":
    run_part(sys.argv[1])
