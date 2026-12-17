#!/usr/bin/env python3
"""Q37 - V1: the study-126 repeated-letter invariant on the Voynich transcriptions.

Under the study's hypotheses (one fixed letter per sign, one word per written
group), any fixed key satisfies "a word with a repeated sign has a repeated
letter" automatically. We verify this numerically and measure what a
context-dependent (non-fixed) reading would violate.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
OUT = Path(__file__).resolve().parent.parent / "data" / "results"
OUT.mkdir(parents=True, exist_ok=True)

# EVA multi-character glyphs (one sign written with several characters)
EVA_MULTI = ["cth", "ckh", "cph", "cfh", "ch", "sh"]
CLEAN = re.compile(r"^[a-z]{1,20}$")
GC_SIGN = re.compile(r"@\d{3}|.")


def eva_signs(tok):
    out, i = [], 0
    while i < len(tok):
        for m in EVA_MULTI:
            if tok.startswith(m, i):
                out.append(m)
                i += len(m)
                break
        else:
            out.append(tok[i])
            i += 1
    return out


def gc_signs(tok):
    return GC_SIGN.findall(tok)


def paragraph_words(path, name, sign_fn, clean_fn):
    parsed = parse_file(path, name)
    words = []
    for page in parsed["page_order"]:
        for lineno, rec in parsed["pages"][page]["lines"].items():
            meta = rec["meta"]
            if not (len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"):
                continue
            for tok in rec["tokens"]:
                if clean_fn(tok):
                    words.append(tok)
    return words


def repeat_stats(words, sign_fn):
    signs_per_word = [sign_fn(w) for w in words]
    n = len(signs_per_word)
    any_rep = sum(1 for s in signs_per_word if len(s) != len(set(s)))
    counter = Counter()
    for s in signs_per_word:
        for sign, c in Counter(s).items():
            if c >= 2:
                counter[sign] += 1
    top, top_n = counter.most_common(1)[0]
    # fixed key = identity on the sign inventory: violations must be zero
    fixed_viol = 0
    # context-dependent decoy: letter = (sign, position parity)
    decoy_viol = 0
    for s in signs_per_word:
        if len(s) == len(set(s)):
            continue
        identity = list(s)  # fixed key f = identity on the sign inventory
        if len(identity) == len(set(identity)):  # impossible: same multiset
            fixed_viol += 1
        mapped = [x + ("0" if i % 2 == 0 else "1") for i, x in enumerate(s)]
        if len(mapped) == len(set(mapped)):
            decoy_viol += 1
    return {
        "words": n,
        "distinct_signs": len({x for s in signs_per_word for x in s}),
        "top_sign": top,
        "top_sign_words": top_n,
        "top_sign_share": top_n / n,
        "any_repeat_words": any_rep,
        "any_repeat_share": any_rep / n,
        "fixed_key_violations": fixed_viol,
        "parity_decoy_violations": decoy_viol,
        "parity_decoy_violation_share": decoy_viol / n,
    }


def main():
    out = {}
    zl = paragraph_words(SHARED / "ZL3b-n.txt", "ZL", eva_signs, lambda t: bool(CLEAN.match(t)))
    it = paragraph_words(SHARED / "IT2a-n.txt", "IT", eva_signs, lambda t: bool(CLEAN.match(t)))
    gc = paragraph_words(SHARED / "GC2a-n.txt", "GC", gc_signs, lambda t: "?" not in t and t)
    out["ZL"] = repeat_stats(zl, eva_signs)
    out["IT"] = repeat_stats(it, eva_signs)
    out["GC"] = repeat_stats(gc, gc_signs)
    out["note"] = ("fixed key f: a word with a repeated sign always maps to a word with a "
                   "repeated letter (violations 0 by definition); the parity decoy is not a "
                   "fixed key and violates the invariant.")
    (OUT / "invariant.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
