"""E3 - BPE on the space-free character stream: does it recover spaces or signs?"""
import json, random
from collections import Counter

RAW = json.load(open("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave3/c4-battery/data/corpora_full.json"))

def flatten(v):
    out = []
    for x in v:
        if isinstance(x, list):
            out.extend(flatten(x))
        else:
            out.append(x)
    return out

CORPORA = {k: flatten(v) for k, v in RAW.items()}

def bpe(seq, merges):
    """seq: list of str symbols; train merges; returns (merge_list, snapshots)."""
    seq = list(seq)
    out = []
    for m in range(merges):
        counts = Counter(zip(seq, seq[1:]))
        if not counts:
            break
        (a, b), n = counts.most_common(1)[0]
        new = a + b
        merged = []
        i = 0
        while i < len(seq):
            if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
                merged.append(new)
                i += 2
            else:
                merged.append(seq[i])
                i += 1
        seq = merged
        out.append((a, b, n))
    return out, seq

def tokenize_with(merges, word, max_merges=None):
    seq = list(word)
    for k, (a, b, n) in enumerate(merges):
        if max_merges is not None and k >= max_merges:
            break
        merged = []
        i = 0
        while i < len(seq):
            if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
                merged.append(a + b)
                i += 2
            else:
                merged.append(seq[i])
                i += 1
        seq = merged
    return seq

def boundary_sets(tokens):
    bounds = set()
    pos = 0
    tok_bounds = []
    for t in tokens[:-1]:
        pos += len(t)
        bounds.add(pos)
    return bounds

def f1(pred, true):
    tp = len(pred & true)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(true) if true else 0.0
    return (2 * p * r / (p + r)) if p + r else 0.0

GRID = [25, 50, 100, 200, 400, 800]
N = 10000
results = {}
for name in ["ZL", "IT", "LATIN", "ITALIAN"]:
    toks = CORPORA[name][:N]
    text = "".join(toks)
    true = boundary_sets(toks)
    full_merges, _ = bpe(text, max(GRID))
    entry = {"n_chars": len(text), "n_true_bounds": len(true), "curve": {}}
    for V in GRID:
        # retokenize the whole stream with first V merges
        seq = list(text)
        for k in range(min(V, len(full_merges))):
            a, b, n = full_merges[k]
            merged = []
            i = 0
            while i < len(seq):
                if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
                    merged.append(a + b)
                    i += 2
                else:
                    merged.append(seq[i])
                    i += 1
            seq = merged
        pred = set()
        pos = 0
        for t in seq[:-1]:
            pos += len(t)
            pred.add(pos)
        entry["curve"][V] = {"token_types": len(set(seq)), "F1": round(f1(pred, true), 4),
                            "precision": round(len(pred & true) / len(pred) if pred else 0, 4),
                            "recall": round(len(pred & true) / len(true), 4)}
    # first V reaching F1 >= 0.8
    entry["first_V_F1_ge_0.8"] = next((V for V in GRID if entry["curve"][V]["F1"] >= 0.8), None)
    results[name] = entry

# EVA sign alignment for ZL at V where token inventory ~ EVA char inventory
zl = results["ZL"]
eva_chars = set("".join(CORPORA["ZL"][:N]))
V_star = min(GRID, key=lambda V: abs(zl["curve"][V]["token_types"] - (len(eva_chars) + 3)))
# retokenize ZL with V_star merges and measure how many token occurrences equal a standard glyph
toks = CORPORA["ZL"][:N]
text = "".join(toks)
seq = list(text)
full_merges, _ = bpe(text, V_star)
for k in range(V_star):
    a, b, n = full_merges[k]
    merged = []
    i = 0
    while i < len(seq):
        if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
            merged.append(a + b)
            i += 2
        else:
            merged.append(seq[i])
            i += 1
    seq = merged
glyphs = set("abcdefghijklmnopqrstuvwxyz") | {"ch", "sh", "ee", "cth", "ckh", "cph", "cfh"}
occ = Counter(seq)
aligned = sum(n for t, n in occ.items() if t in glyphs)
results["ZL"]["sign_alignment"] = {
    "eva_char_types": len(eva_chars), "V_star": V_star,
    "token_types_at_Vstar": len(occ),
    "fraction_occurrences_equal_standard_glyph": round(aligned / sum(occ.values()), 4),
    "top_tokens": occ.most_common(15),
}

# witness stability: BPE learned on ZL word types, applied to types shared with ZL/IT
zl_types = Counter(CORPORA["ZL"][:N])
it_vocab = set(CORPORA["IT"])
shared = [w for w in zl_types if w in it_vocab]
merges_for_types, _ = bpe("".join(zl_types.elements()), 200)
agree = 0
for w in shared:
    # ZL segmentation of the type
    zl_seg = tokenize_with(merges_for_types, w, max_merges=200)
    # IT has the same type string; apply the same merge list - identical input => identical output.
    it_seg = tokenize_with(merges_for_types, w, max_merges=200)
    if zl_seg == it_seg:
        agree += 1
results["witness_stability_note"] = {
    "shared_types": len(shared),
    "note": "same underlying string in both witnesses: BPE segmentation of a type is deterministic, so type-level agreement is 100% by construction; witness differences can only come from different type inventories, not from BPE.",
}

print(json.dumps(results, indent=1, default=str))
json.dump(results, open("data/e3_bpe.json", "w"), indent=1, default=str)
