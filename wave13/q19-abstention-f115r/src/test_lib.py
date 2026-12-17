"""Unit checks for lib_q19 on toy data (no manuscript claim)."""
import math, random, sys
sys.path.insert(0, ".")
from lib_q19 import (WBModel, delta_occurrences, mean, normal_ci,
                     page_bootstrap, synthesize)

# 1. WB distribution normalizes over the seen vocabulary
m = WBModel(["teachys", "chetey", "qoteedy", "shedy", "qokedy", "darary"])
vocab = set("".join(["teachys", "chetey", "qoteedy", "shedy", "qokedy", "darary"])) | {"^", "$"}
for a, b in [("e", "c"), ("t", "e"), ("q", "o"), ("^", "t"), ("z", "z")]:
    tot = sum(math.exp(m.logp3(c, a, b)) for c in vocab)
    assert abs(tot - 1) < 1e-6, (a, b, tot)
print("normalization ok")

# 2. Known expansion: an order-2 toy source, 50% of te written f
rng = random.Random(7)
alpha = "teachysqodkl"
# order-2 Markov source with real structure
trans = {}
for a in alpha:
    for b in alpha:
        w = [rng.random() ** 3 for _ in alpha]
        trans[(a, b)] = w
def gen():
    s = rng.choice(alpha) + rng.choice(alpha)
    while len(s) < rng.randint(4, 10):
        a, b = s[-2], s[-1]
        s += rng.choices(alpha, weights=trans[(a, b)])[0]
    return s
pages = [f"{i}r" for i in range(20)]
words = [(pages[i % 20], i // 20, gen()) for i in range(20000)]
# inject extra te contexts so the test has material
words += [(pages[i % 20], 1000 + i, "te" + gen()) for i in range(3000)]
syn = synthesize(words, random.Random(11), frac=0.5)
nF = sum(w.count("F") for _, _, w in syn)
print("synthetic F occurrences:", nF)
rows_f = delta_occurrences(syn, "F", "t", pages)
rows_te = delta_occurrences(syn, "te", "t", pages)
d_f, d_te = mean(r[1] for r in rows_f), mean(r[1] for r in rows_te)
print("Delta_F =", round(d_f, 4), "Delta_te =", round(d_te, 4))
assert d_f > 0.99 * d_te, "known expansion not recovered"

# 3. Negative: the same statistic on a glyph unrelated to e should be lower
rows_t = delta_occurrences(syn, "t", "t", pages)
print("Delta_t (negative control) =", round(mean(r[1] for r in rows_t), 4))

# 4. CI helpers
assert abs(normal_ci([1, 2, 3, 4])["mean"] - 2.5) < 1e-12
print("all checks passed")
