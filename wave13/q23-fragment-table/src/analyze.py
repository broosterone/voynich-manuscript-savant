#!/usr/bin/env python3
"""Q23 - Fragment table: what would restore a plaintext?

Formal identifiability analysis + simulations. Channels and hypotheses are
frozen in PRE-REGISTRATION.md. Reads corpora read-only; writes only data/.
"""
import os, re, math, random, csv, json, collections
from ivtff import parse_file

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
VOW = set("aeiou")

# ---------------------------------------------------------------- corpora
def clean_voynich(tok):
    t = re.sub(r"[^a-z]", "", tok.lower())
    return t

def load_voynich(prose_only=False):
    doc = parse_file(os.path.join(SHARED, "ZL3b-n.txt"), "ZL3b")
    toks = []
    lines = []
    for page in doc["page_order"]:
        for ln in sorted(doc["pages"][page]["lines"]):
            rec = doc["pages"][page]["lines"][ln]
            line = [clean_voynich(t) for t in rec["tokens"]]
            line = [t for t in line if t]
            if prose_only and len(line) < 3:
                continue
            lines.append(line)
            toks.extend(line)
    return toks, lines

def load_latin():
    txt = open(os.path.join(DATA, "nathist_book16.txt"), encoding="utf-8").read().lower()
    return re.findall(r"[a-z]+", txt)

# ---------------------------------------------------------------- channels
def phi1(w, vow=VOW):
    fv = next((c for c in w if c in vow), "-")
    return (fv, w.endswith("s"))

def phi1y(w):
    return phi1(w, VOW | {"y"})

def phi2(w):
    idx = [i for i, c in enumerate(w) if c in VOW]
    if not idx:
        return ("-", "-")
    j = idx[-1]
    cons = next((c for c in w[j + 1:] if c not in VOW), "-")
    return (w[j], cons)

def phi3(w):
    return (w[0], w[-1])

def phi4(w):
    L = len(w)
    b = "1-3" if L <= 3 else "4-5" if L <= 5 else "6-7" if L <= 7 else "8+"
    return (b, w[1] if L > 1 else "-")

CHANNELS = {"phi1": phi1, "phi1y": phi1y, "phi2": phi2, "phi3": phi3, "phi4": phi4,
            "phi0": lambda w: w}

def entropy(items):
    n = len(items)
    cnt = collections.Counter(items)
    return -sum((c / n) * math.log2(c / n) for c in cnt.values())

def class_stats(words, ch):
    calls = [ch(w) for w in words]
    types = collections.defaultdict(set)
    tok = collections.Counter()
    for w, c in zip(words, calls):
        types[c].add(w); tok[c] += 1
    n = len(words)
    mean_types = sum(tok[c] * len(types[c]) for c in tok) / n
    frac_multi = sum(tok[c] for c in tok if len(types[c]) >= 2) / n
    return {"H_call": entropy(calls), "n_calls": len(tok),
            "mean_types_per_token": mean_types, "frac_tokens_multi_type": frac_multi,
            "call_counts": dict(tok)}

# ---------------------------------------------------------------- recovery
def halved_recovery(words, ch, context=False):
    """Exact word recovery on held-out halves, both directions averaged.

    Also returns the same figure restricted to eval tokens whose type was
    seen in the training half (isolates channel ambiguity from OOV), and
    the previous-word-only baseline (no call)."""
    out = {"unigram": 0.0, "context": 0.0, "unigram_seen": 0.0,
           "context_seen": 0.0, "prev_only": 0.0}
    keys = list(out)
    accs = {k: [] for k in keys}
    for direction in (0, 1):
        n = len(words) // 2
        if direction == 0:
            train, ev = words[:n], words[n:]
        else:
            train, ev = words[n:], words[:n]
        prev_train = [words[n - 1]] if n > 0 else []
        uni = collections.defaultdict(collections.Counter)
        ctx = collections.defaultdict(collections.Counter)
        prevc = collections.defaultdict(collections.Counter)
        for i, w in enumerate(train):
            c = ch(w)
            uni[c][w] += 1
            if i > 0:
                ctx[(c, train[i - 1])][w] += 1
                prevc[train[i - 1]][w] += 1
        gt = collections.Counter(train).most_common(1)
        gt = gt[0][0] if gt else None
        best_uni = {c: cnt.most_common(1)[0][0] for c, cnt in uni.items()}
        best_ctx = {k: cnt.most_common(1)[0][0] for k, cnt in ctx.items()}
        best_prev = {k: cnt.most_common(1)[0][0] for k, cnt in prevc.items()}
        train_types = set(train)
        ok = {k: 0 for k in keys}
        seen_n = 0
        for i, w in enumerate(ev):
            c = ch(w)
            pv = ev[i - 1] if i > 0 else (prev_train[-1] if prev_train else None)
            pu = best_uni.get(c, gt)
            pc = best_ctx.get((c, pv), pu)
            pp = best_prev.get(pv, gt)
            ok["unigram"] += (pu == w)
            ok["context"] += (pc == w)
            ok["prev_only"] += (pp == w)
            if w in train_types:
                seen_n += 1
                ok["unigram_seen"] += (pu == w)
                ok["context_seen"] += (pc == w)
        L = len(ev)
        for k in keys:
            if k in ("unigram_seen", "context_seen"):
                accs[k].append(ok[k] / seen_n if seen_n else 0.0)
            else:
                accs[k].append(ok[k] / L)
        accs.setdefault("_seen_frac", []).append(seen_n / L)
    return {k: sum(v) / 2 for k, v in accs.items() if k != "_seen_frac"}

def joint_channel(chs):
    return lambda w: tuple(ch(w) for ch in chs)

def random_channel(seed=42, k=10):
    rng = random.Random(seed)
    def f(w):
        return ("R", rng.randrange(k))
    return f

# ---------------------------------------------------------------- segmentation
TABLE = {
    ("a", False): "kain ch", ("a", True): "kain chckh",
    ("e", False): "ol lk", ("e", True): "ey d",
    ("i", False): "aiin o", ("i", True): "y ok",
    ("o", False): "edy qo", ("o", True): "eedy l",
    ("u", False): "kar sh", ("u", True): "tar s",
}

def make_prefix_free(table):
    out = {}
    for k, (call, m) in enumerate(sorted(table.items())):
        out[call] = m + chr(ord("A") + k)
    return out

def gen_line(words, start, L, table):
    calls = []
    i = start
    while len(calls) < L and i < len(words):
        c = phi1(words[i])
        if c[0] != "-":
            calls.append(c)
        i += 1
    return "".join(table[c] for c in calls), tuple(calls), i

def sardinas_patterson(models):
    """True iff the model set is uniquely decipherable (Sardinas-Patterson)."""
    M = set(models)
    S = set()
    for x in M:
        for y in M:
            if x != y and x.startswith(y):
                S.add(x[len(y):])
    seen = set()
    while S:
        if "" in S:
            return False
        key = frozenset(S)
        if key in seen:
            return True
        seen.add(key)
        nxt = set()
        for s in S:
            for x in M:
                if s.startswith(x):
                    nxt.add(s[len(x):])
                if x.startswith(s):
                    nxt.add(x[len(s):])
        S = nxt
    return True

def count_parses(s, models):
    n = len(s)
    ways = [0] * (n + 1)
    ways[0] = 1
    for i in range(n):
        if not ways[i]:
            continue
        for m in models:
            if s.startswith(m, i):
                ways[i + len(m)] += ways[i]
    return ways[n]

def count_callseqs(s, models, cap=5000):
    n = len(s)
    dp = [set() for _ in range(n + 1)]
    dp[0].add(())
    for i in range(n):
        if not dp[i]:
            continue
        for call, m in models:
            if s.startswith(m, i):
                for seq in dp[i]:
                    if len(dp[i + len(m)]) < cap:
                        dp[i + len(m)].add(seq + (call,))
    return len(dp[n])

# ---------------------------------------------------------------- main
def main():
    os.makedirs(DATA, exist_ok=True)
    lat = load_latin()
    voy, voy_lines = load_voynich()
    voy_prose, _ = load_voynich(prose_only=True)
    summary = {"n_latin": len(lat), "n_voynich": len(voy), "n_voynich_prose": len(voy_prose),
               "n_voynich_types": len(set(voy)), "n_latin_types": len(set(lat))}

    # E1: entropies and class stats
    rows = []
    for name, words in (("latin", lat), ("voynich", voy), ("voynich_prose", voy_prose)):
        for cname, ch in [("phi1", phi1), ("phi1y", phi1y), ("phi2", phi2), ("phi3", phi3),
                          ("phi4", phi4), ("phi0", lambda w: w),
                          ("phi1+phi2", joint_channel([phi1, phi2])),
                          ("phi1+phi2+phi3", joint_channel([phi1, phi2, phi3])),
                          ("phirand", random_channel())]:
            st = class_stats(words, ch)
            rows.append({"corpus": name, "channel": cname, "H_call": st["H_call"],
                         "n_calls": st["n_calls"],
                         "mean_types_per_token": st["mean_types_per_token"],
                         "frac_tokens_multi_type": st["frac_tokens_multi_type"]})
    with open(os.path.join(DATA, "channels.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)

    # recovery on Latin
    rec = []
    combos = [("phi1", [phi1]), ("phi1+phi2", [phi1, phi2]),
              ("phi1+phi2+phi3", [phi1, phi2, phi3]),
              ("phi1+phi2+phi3+phi4", [phi1, phi2, phi3, phi4]),
              ("phi0", [lambda w: w]), ("phirand", [random_channel()])]
    for name, chs in combos:
        ch = joint_channel(chs) if len(chs) > 1 else chs[0]
        d = halved_recovery(lat, ch, False)
        rec.append(dict(channel=name, H_call=entropy([ch(w) for w in lat]), **d))
    with open(os.path.join(DATA, "recovery_latin.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rec[0])); wr.writeheader(); wr.writerows(rec)

    # E4: residual uncertainty in bits/word
    w_ent = entropy(lat); c_ent = entropy([phi1(w) for w in lat])
    summary["latin_H_word"] = w_ent
    summary["latin_H_call"] = c_ent
    summary["latin_residual_bits_per_word"] = max(0.0, w_ent - c_ent)
    wv_ent = entropy(voy); cv_ent = entropy([phi1(w) for w in voy])
    summary["voynich_H_word"] = wv_ent
    summary["voynich_H_call"] = cv_ent
    summary["voynich_residual_bits_per_word"] = max(0.0, wv_ent - cv_ent)

    # controls: shuffled word order
    rng = random.Random(7)
    shuf = lat[:]
    rng.shuffle(shuf)
    rec2 = []
    for cname, words, ch in (("latin_original", lat, phi1),
                             ("latin_shuffled", shuf, phi1),
                             ("phirand", lat, random_channel()),
                             ("phi0", lat, lambda w: w)):
        d = halved_recovery(words, ch, False)
        rec2.append(dict(control=cname, **d))
    with open(os.path.join(DATA, "controls.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rec2[0])); wr.writeheader(); wr.writerows(rec2)

    # E3: segmentation
    pf = make_prefix_free(TABLE)
    ud = sardinas_patterson(list(TABLE.values()))
    ud_pf = sardinas_patterson(list(pf.values()))
    summary["codex_table_unique_decipherable"] = ud
    summary["prefix_free_unique_decipherable"] = ud_pf
    seg_rows = []
    for L in (10, 14):
        for tname, table in (("codex_table", TABLE), ("prefix_free", pf)):
            n_lines = 300
            amb = 0; parses = []; callseq_counts = []
            i = 0
            for k in range(n_lines):
                s, true_calls, i = gen_line(lat, i, L, table)
                if i >= len(lat):
                    break
                p = count_parses(s, list(table.values()))
                parses.append(p)
                if p > 1:
                    amb += 1
                if L <= 10 and k < 50:
                    models = sorted(table.items(), key=lambda kv: kv[1])
                    callseq_counts.append(count_callseqs(s, [(c, m) for c, m in models]))
            seg_rows.append({"unique_decipherable": ud if tname == "codex_table" else ud_pf,
                             "table": tname, "L_calls": L, "lines": len(parses),
                             "frac_lines_ambiguous": amb / len(parses),
                             "median_parses": sorted(parses)[len(parses) // 2],
                             "max_parses": max(parses),
                             "median_distinct_callseqs_small": (sorted(callseq_counts)[len(callseq_counts) // 2] if callseq_counts else "")})
    with open(os.path.join(DATA, "segmentation.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(seg_rows[0])); wr.writeheader(); wr.writerows(seg_rows)

    # E4b: crib experiment (exploratory)
    crib_rows = []
    for K in (100, 500, 1000, 2000, 4000, 6000):
        crib, rest = lat[:K], lat[K:]
        lex = collections.defaultdict(collections.Counter)
        bi = collections.defaultdict(collections.Counter)
        uni = collections.Counter(crib)
        for i, w in enumerate(crib):
            lex[phi1(w)][w] += 1
            if i > 0:
                bi[crib[i - 1]][w] += 1
        glob = uni.most_common(1)[0][0]
        best = {c: cnt.most_common(1)[0][0] for c, cnt in lex.items()}
        ok_lex = ok_bi = 0
        prev = crib[-1]
        for w in rest:
            c = phi1(w)
            cands = lex.get(c, {})
            pred = best.get(c, glob) if len(cands) != 1 else next(iter(cands))
            ok_lex += (pred == w)
            if cands:
                pred2 = max(cands, key=lambda x: (bi[prev][x], uni[x], x))
            else:
                pred2 = glob
            ok_bi += (pred2 == w)
            prev = w
        crib_rows.append({"crib_tokens": K, "eval_tokens": len(rest),
                          "lexicon_only": ok_lex / len(rest),
                          "aligned_bigram_oracle_ctx": ok_bi / len(rest)})
    with open(os.path.join(DATA, "crib.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(crib_rows[0])); wr.writeheader(); wr.writerows(crib_rows)

    # E6: Voynich top call classes
    call_types = collections.defaultdict(collections.Counter)
    for w in voy:
        call_types[phi1(w)][w] += 1
    top = []
    for c, cnt in sorted(call_types.items(), key=lambda kv: -sum(kv[1].values()))[:10]:
        top.append({"call": str(c), "tokens": sum(cnt.values()), "types": len(cnt),
                    "top_words": "; ".join(w for w, _ in cnt.most_common(5))})
    with open(os.path.join(DATA, "voynich_calls.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(top[0])); wr.writeheader(); wr.writerows(top)
    summary["voynich_top_calls"] = top

    with open(os.path.join(DATA, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
