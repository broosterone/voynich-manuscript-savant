"""Q39: per-transcription Hauer-Kondrak profile distance to Hebrew and its
length / within-length decomposition. Pre-registered in PRE-REGISTRATION.md."""
import json
import os
import sys

import q39lib as L

D = os.path.join(os.path.dirname(__file__), "..", "data")


def readings():
    rk = os.path.join(D, "voy.b.paged.wds")
    zl = os.path.join(D, "ZL3b-n.txt")
    it = os.path.join(D, "IT2a-n.txt")
    gc = os.path.join(D, "GC2a-n.txt")
    return [
        ("RK-raw", L.reddy_tokens(rk)),
        ("RK-clear", L.reddy_tokens(rk, drop_uncertain=True)),
        ("ZL-char", L.ivtff_tokens(zl, L.EVA_ALPHABET)),
        ("ZL-unit", [L.merge_units(t) for t in L.ivtff_tokens(zl, L.EVA_ALPHABET)]),
        ("IT-char", L.ivtff_tokens(it, L.EVA_ALPHABET)),
        ("IT-unit", [L.merge_units(t) for t in L.ivtff_tokens(it, L.EVA_ALPHABET)]),
        ("GC-v101", L.ivtff_tokens(gc, L.GC_ALPHABET, lowercase=False)),
    ]


def main(refdir, suffix, heb, ctrls, outname):
    refs = L.load_references(os.path.join(D, refdir), suffix=suffix)
    assert heb in refs, "Hebrew reference missing"
    ref_prof = {k: L.profile_distribution(v) for k, v in refs.items()}
    ref_len = {k: L.length_counts(v) for k, v in refs.items()}

    results = {"reference_dir": refdir, "reference_count": len(refs), "readings": {}}
    token_counts = {}
    for name, toks in readings():
        p = L.profile_distribution(toks)
        cp = L.length_counts(toks)
        dist = {}
        for ref in refs:
            dec = L.decompose(p, ref_prof[ref])
            eq = L.equal_length_distance(p, ref_prof[ref], cp, ref_len[ref])
            dist[ref] = {"total": dec["total"], "length": dec["length"],
                         "within": dec["within"], "equal": eq}
        h = dist[heb]
        totals = {k: v["total"] for k, v in dist.items()}
        equals = {k: v["equal"] for k, v in dist.items() if v["equal"] is not None}
        by_equal = sorted(equals.items(), key=lambda kv: kv[1])
        by_within = sorted(((k, v["within"]) for k, v in dist.items()),
                           key=lambda kv: kv[1])
        token_counts[name] = len(toks)
        results["readings"][name] = {
            "tokens": len(toks),
            "hebrew": {"total": h["total"], "length": h["length"],
                       "within": h["within"], "equal": h["equal"],
                       "rank_total": L.rank_of(heb, totals),
                       "rank_equal": L.rank_of(heb, equals) if h["equal"] is not None else None,
                       "eligible_equal": len(equals)},
            "controls": {c: dist.get(c) for c in ctrls},
            "top5_equal": by_equal[:5],
            "top5_within": by_within[:5],
            "distances": dist,
        }
        rd = results["readings"][name]
        print(name, "tokens", len(toks),
              "| heb total %.6f length %.6f within %.6f equal %s rank_eq %s/%d"
              % (h["total"], h["length"], h["within"],
                 "%.6f" % h["equal"] if h["equal"] is not None else "NA",
                 rd["hebrew"]["rank_equal"], len(equals)))
    with open(os.path.join(D, outname), "w") as fh:
        json.dump(results, fh, indent=1)
    with open(os.path.join(D, "token_counts_%s.json" % refdir), "w") as fh:
        json.dump(token_counts, fh, indent=1)
    print("wrote", outname)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "2021"
    if which == "2021":
        main("refs2021", ".txt.tra", "udhr-heb.txt.tra",
             ["udhr-eng.txt.tra", "udhr-lat.txt.tra"], "results.json")
    else:
        main("udhr", ".txt", "udhr-heb.txt",
             ["udhr-eng.txt", "udhr-lat.txt"], "results_seedling.json")
