"""E4 - Abbreviation atomicity: multi-character units that never split across spaces."""
import json, math, random, sys
from collections import Counter

sys.path.insert(0, "src")
from ivtff import parse_file

SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"

def lines(path, name):
    parsed = parse_file(path, name, lowercase=True)
    out = []
    for page, pdata in parsed["pages"].items():
        for lineno, rec in pdata["lines"].items():
            out.append(rec["tokens"])
    return out

def counts(tokens_lines):
    inside = Counter()
    split = Counter()
    last_char = Counter()
    first_char = Counter()
    for toks in tokens_lines:
        for w in toks:
            for a, b in zip(w, w[1:]):
                inside[a + b] += 1
        for w1, w2 in zip(toks, toks[1:]):
            if w1 and w2:
                split[w1[-1] + w2[0]] += 1
                last_char[w1[-1]] += 1
                first_char[w2[0]] += 1
    return inside, split, last_char, first_char

zl = counts(lines(SHARED + "/ZL3b-n.txt", "ZL"))
it = counts(lines(SHARED + "/IT2a-n.txt", "IT"))

inside, split, lastc, firstc = zl
# candidates: bigrams with inside count >= 50 in ZL
cands = sorted([bg for bg, n in inside.items() if n >= 50], key=lambda bg: -inside[bg])
rows = []
for bg in cands:
    x, y = bg[0], bg[1]
    rows.append({
        "bigram": bg, "n_in_ZL": inside[bg], "n_split_ZL": split[bg],
        "n_in_IT": it[0][bg], "n_split_IT": it[1][bg],
        "atomic_both": split[bg] == 0 and it[1][bg] == 0,
    })

# control: bigram-frequency-matched random pairs from the observed inside-bigram marginal
rng = random.Random(20261217)
freqs = list(inside.items())
matched_zero = []
for row in rows:
    n = row["n_in_ZL"]
    pool = [bg for bg, k in freqs if abs(k - n) <= max(5, 0.2 * n) and bg != row["bigram"]]
    if not pool:
        continue
    draws = [rng.choice(pool) for _ in range(200)]
    matched_zero.append(sum(1 for bg in draws if split[bg] == 0) / len(draws))
control_rate = sum(matched_zero) / len(matched_zero) if matched_zero else None

# PMI inside words vs across boundaries
tot_in = sum(inside.values())
px = Counter()
for bg, n in inside.items():
    px[bg[0]] += n
    px[bg[1]] += n
def pmi_inside(bg):
    n = inside[bg]
    if n == 0:
        return None
    return math.log2((n / tot_in) / ((px[bg[0]] / (2 * tot_in)) * (px[bg[1]] / (2 * tot_in))))
tot_sp = sum(split.values())
sx = Counter()
for bg, n in split.items():
    sx[bg[0]] += n
    sx[bg[1]] += n
def pmi_across(bg):
    n = split[bg]
    if n == 0:
        # smoothed
        n = 0.5
    return math.log2((n / (tot_sp + 0.5 * len(split))) /
                     ((sx[bg[0]] + 0.5) / (tot_sp + 0.5 * len(sx))) * 1.0 /
                     ((sx[bg[1]] + 0.5) / (tot_sp + 0.5 * len(sx))))

for row in rows:
    row["pmi_inside"] = round(pmi_inside(row["bigram"]), 3) if pmi_inside(row["bigram"]) is not None else None
    row["pmi_across"] = round(pmi_across(row["bigram"]), 3)

atomic = [r["bigram"] for r in rows if r["atomic_both"]]
zl_chars = set(c for w in ["".join(t) for toks in lines(SHARED + "/ZL3b-n.txt", "ZL") for t in toks] for c in w)
out = {
    "candidates_ge50": len(rows),
    "atomic_both_count": len(atomic),
    "atomic_units": atomic,
    "control_zero_split_rate_of_matched_random_pairs": round(control_rate, 4),
    "observed_zero_split_rate": round(sum(1 for r in rows if r["atomic_both"]) / len(rows), 4),
    "char_types_ZL": len(zl_chars),
    "implied_sign_inventory": len(zl_chars) + len(atomic),
    "rows": rows,
}
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
json.dump(out, open("data/e4_abbrev_atomicity.json", "w"), indent=1)
