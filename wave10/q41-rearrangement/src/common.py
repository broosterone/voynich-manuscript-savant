"""Shared helpers for the Q41 study: loading, multiset classes, anagram ciphers."""
import json, os, random
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

def load_manuscript(name, main=True):
    toks = []
    with open(os.path.join(DATA, "tokens_%s.jsonl" % name.lower()), encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if r["clean"] and (r["p0"] or not main):
                toks.append(r["word"])
    return toks

def load_italian(max_tokens=None):
    d = json.load(open(os.path.join("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16", "wave3/c4-battery/data/corpora_full.json")))
    lines = d["ITALIAN"]
    toks = [w for line in lines for w in line]
    return toks[:max_tokens] if max_tokens else toks

def load_latin(max_tokens=None):
    path = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave2/e1-bounds/data/latin_pg218.txt"
    toks = open(path, encoding="utf-8").read().split()
    return toks[:max_tokens] if max_tokens else toks

def clean_alpha(toks):
    out = []
    for w in toks:
        w = w.lower()
        if w.isalpha():
            out.append(w)
    return out

def multiset_key(word):
    return tuple(sorted(word))

def class_stats(tokens):
    types = Counter(tokens)
    classes = defaultdict(set)
    for t in types:
        classes[multiset_key(t)].add(t)
    N = len(tokens)
    tw = 0
    multi = 0
    for t in tokens:
        c = classes[multiset_key(t)]
        tw += len(c)
        if len(c) >= 2:
            multi += 1
    sizes = sorted((len(v) for v in classes.values()), reverse=True)
    return {
        "tokens": N,
        "types": len(types),
        "classes": len(classes),
        "compression": round(len(classes) / len(types), 4),
        "token_weighted_class_size": round(tw / N, 4),
        "share_tokens_multi_type_class": round(multi / N, 4),
        "max_class_types": sizes[0] if sizes else 0,
        "class_size_hist": dict(sorted(Counter(sizes).items())),
    }

def anagram_cipher(tokens, mode="ana1", seed=41, alphabet_extra=6, null_p=0.15, noise=0.01):
    rng = random.Random(seed)
    letters = sorted(set("".join(tokens)))
    freq = Counter("".join(tokens))
    common = [c for c, _ in freq.most_common(alphabet_extra)]
    sign = {}
    pool = []
    for L in letters:
        sign[L] = [L]
        pool.append(L)
    if mode in ("ana2", "ana3"):
        for L in common:
            h = L + "~"
            sign[L].append(h)
            pool.append(h)
        nulls = ["#", "!"]
        pool += nulls
    out = []
    for w in tokens:
        signs = []
        for L in w:
            signs.append(rng.choice(sign[L]))
        if mode in ("ana2", "ana3") and rng.random() < null_p:
            signs.append(rng.choice(nulls))
        rng.shuffle(signs)
        if mode == "ana3":
            signs = [rng.choice(pool) if rng.random() < noise else s for s in signs]
        out.append("".join(signs))
    return out

def random_multiset(tokens, seed=41):
    """Resample signs without replacement from the global sign pool, keep lengths."""
    rng = random.Random(seed)
    pool = list("".join(tokens))
    rng.shuffle(pool)
    out = []
    i = 0
    for w in tokens:
        out.append("".join(pool[i:i + len(w)]))
        i += len(w)
    return out
