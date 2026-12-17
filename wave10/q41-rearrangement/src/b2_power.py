import json, math, sys
from collections import Counter, defaultdict
sys.path.insert(0, "src")
from common import *

def contingency(pred, truth):
    c = defaultdict(int)
    for p, t in zip(pred, truth):
        c[(p, t)] += 1
    return c

def entropy(counts):
    n = sum(counts)
    return -sum((c / n) * math.log(c / n) for c in counts if c)

def v_measure(pred, truth):
    c = contingency(pred, truth)
    npred = Counter(pred); ntrue = Counter(truth)
    n = len(pred)
    h_pred = entropy(npred.values())
    h_true = entropy(ntrue.values())
    h_joint = entropy(c.values())
    h_pred_given_true = h_joint - h_true
    h_true_given_pred = h_joint - h_pred
    homo = 1 - h_true_given_pred / h_true if h_true else 1.0
    comp = 1 - h_pred_given_true / h_pred if h_pred else 1.0
    return 2 * homo * comp / (homo + comp) if (homo + comp) else 0.0

def pair_scores(pred, truth):
    c = contingency(pred, truth)
    npred = Counter(pred); ntrue = Counter(truth)
    tp = sum(v * (v - 1) / 2 for v in c.values())
    pp = sum(v * (v - 1) / 2 for v in npred.values())
    tt = sum(v * (v - 1) / 2 for v in ntrue.values())
    return {"precision": tp / pp if pp else None, "recall": tp / tt if tt else None,
            "pred_pairs": int(pp), "true_pairs": int(tt), "correct_pairs": int(tp)}

def evaluate(tokens, truth):
    out = {}
    for label, pred in [
        ("M_multiset", [multiset_key(t) for t in tokens]),
        ("T_exact_type", tokens),
        ("D_type_up_to_reversal", [min(t, t[::-1]) for t in tokens]),
    ]:
        r = pair_scores(pred, truth)
        r["v_measure"] = round(v_measure(pred, truth), 4)
        r["precision"] = round(r["precision"], 4) if r["precision"] is not None else None
        r["recall"] = round(r["recall"], 4) if r["recall"] is not None else None
        out[label] = r
    return out

N = 20000
res = {}
for lang, loader in [("Latin", load_latin), ("Italian", load_italian)]:
    toks = clean_alpha(loader(N))
    for mode in ["ana1", "ana2", "ana3"]:
        ciph = anagram_cipher(toks, mode)
        res["%s_%s" % (mode, lang)] = evaluate(ciph, toks)
    # plaintext reference
    res["plain_" + lang] = evaluate(toks, toks)
    # random multiset null: truth labels stay at positions
    rnd = random_multiset(anagram_cipher(toks, "ana1"))
    res["rand_" + lang] = evaluate(rnd, toks)
json.dump(res, open("data/b2_power.json", "w"), indent=1)
for k, v in res.items():
    print(k, {m: (v[m]["v_measure"], v[m]["precision"], v[m]["recall"]) for m in v})
