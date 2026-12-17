"""Direction / order invariance checks and the 'direction after the fact' hazard."""
import json, random, sys
sys.path.insert(0, "src")
from common import *

def lcp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n

res = {}
for name in ["ZL", "IT", "GC"]:
    toks = load_manuscript(name)
    # 1. exact reversal invariance of the multiset representation
    same = all(multiset_key(w) == multiset_key(w[::-1]) for w in toks)
    s1 = class_stats(toks)
    s2 = class_stats([w[::-1] for w in toks])
    # 2. prefix agreement: fixed direction vs direction chosen per word
    rng = random.Random(41)
    pairs = [(rng.choice(toks), rng.choice(toks)) for _ in range(200000)]
    fixed = sum(lcp(a, b) for a, b in pairs) / len(pairs)
    one = sum(max(lcp(a, b), lcp(a, b[::-1])) for a, b in pairs) / len(pairs)
    both = sum(max(lcp(a, b), lcp(a, b[::-1]), lcp(a[::-1], b), lcp(a[::-1], b[::-1])) for a, b in pairs) / len(pairs)
    # 3. adjacent-pair exact matches, real vs shuffled order
    def adj(t):
        eq = sum(1 for i in range(len(t) - 1) if t[i] == t[i + 1])
        rev = sum(1 for i in range(len(t) - 1) if t[i] == t[i + 1][::-1] or t[i] == t[i + 1])
        return eq, rev
    eq, rev = adj(toks)
    sh = list(toks); rng.shuffle(sh)
    eqs, revs = adj(sh)
    res[name] = {
        "reversal_multiset_identical": same,
        "class_stats_equal_under_reversal": s1 == s2,
        "mean_lcp_fixed": round(fixed, 4),
        "mean_lcp_one_word_direction": round(one, 4),
        "mean_lcp_both_directions": round(both, 4),
        "lcp_inflation_both": round(both / fixed, 3),
        "adjacent_exact_matches": eq,
        "adjacent_matches_up_to_reversal": rev,
        "shuffled_adjacent_exact": eqs,
        "shuffled_adjacent_up_to_reversal": revs,
        "n_tokens": len(toks),
    }
json.dump(res, open("data/b4_direction.json", "w"), indent=1)
for k, v in res.items():
    print(k, v)
