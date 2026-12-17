"""E5 - Boundary signature: within-word vs across-space character transition entropy."""
import json, random, statistics
from collections import Counter
from math import log2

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

def events(tokens):
    within = []
    across = []
    for w in tokens:
        within.extend(zip(w, w[1:]))
    for w1, w2 in zip(tokens, tokens[1:]):
        if w1 and w2:
            across.append((w1[-1], w2[0]))
    return within, across

def cond_entropy(pairs):
    joint = Counter(pairs)
    prev = Counter()
    for (a, b), n in joint.items():
        prev[a] += n
    tot = sum(joint.values())
    H = 0.0
    for (a, b), n in joint.items():
        p = n / tot
        H -= p * log2(n / prev[a])
    return H

def diff_ci(tokens, n_ev=10000, boot=200, seed=3):
    within, across = events(tokens)
    rng = random.Random(seed)
    w = [rng.choice(within) for _ in range(n_ev)]
    a = [rng.choice(across) for _ in range(n_ev)]
    base = cond_entropy(a) - cond_entropy(w)
    ds = []
    for _ in range(boot):
        wb = [rng.choice(w) for _ in range(n_ev)]
        ab = [rng.choice(a) for _ in range(n_ev)]
        ds.append(cond_entropy(ab) - cond_entropy(wb))
    ds.sort()
    return {"H_within": round(cond_entropy(w), 4), "H_across": round(cond_entropy(a), 4),
            "diff": round(base, 4), "ci95": [round(ds[int(0.025 * boot)], 4), round(ds[int(0.975 * boot)], 4)],
            "n_within_events": len(within), "n_across_events": len(across)}

res = {}
for name in ["ZL", "IT", "LATIN", "ITALIAN", "SHUF_V"]:
    res[name] = diff_ci(CORPORA[name])
# fully shuffled token order control for ZL
rng = random.Random(11)
zl = CORPORA["ZL"]
sh = zl[:]
rng.shuffle(sh)
res["ZL_token_shuffle"] = diff_ci(sh)
print(json.dumps(res, indent=1))
json.dump(res, open("data/e5_boundary_entropy.json", "w"), indent=1)
