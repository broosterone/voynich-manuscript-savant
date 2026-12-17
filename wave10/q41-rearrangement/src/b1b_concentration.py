"""How evenly are tokens spread inside a multiset class?

Under a genuinely free rearrangement the same plaintext word should appear
under many different sign orders, so multi-type classes should be fairly
balanced. Accidental multiset collisions of distinct words, by contrast, put
almost all tokens on one dominant spelling.
"""
import json, sys
from collections import Counter, defaultdict
sys.path.insert(0, "src")
from common import *

def concentration(tokens):
    tc = Counter(tokens)
    classes = defaultdict(Counter)
    for t, n in tc.items():
        classes[multiset_key(t)][t] = n
    shares = []
    for c in classes.values():
        if len(c) < 2:
            continue
        tot = sum(c.values())
        shares.append(max(c.values()) / tot)
    w = sum(shares) / len(shares) if shares else float("nan")
    return {"multi_classes": len(shares), "mean_top_share": round(w, 4),
            "median_top_share": round(sorted(shares)[len(shares)//2], 4) if shares else None}

N = 20000
res = {}
for name in ["ZL", "IT", "GC"]:
    res["manuscript_" + name] = concentration(load_manuscript(name))
for lang, loader in [("Latin", load_latin), ("Italian", load_italian)]:
    toks = clean_alpha(loader(N))
    res["plain_" + lang] = concentration(toks)
    for mode in ["ana1", "ana2", "ana3"]:
        res["%s_%s" % (mode, lang)] = concentration(anagram_cipher(toks, mode))
    res["rand_" + lang] = concentration(random_multiset(anagram_cipher(toks, "ana1")))
json.dump(res, open("data/b1b_concentration.json", "w"), indent=1)
for k, v in res.items():
    print(k, v)
