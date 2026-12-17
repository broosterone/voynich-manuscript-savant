"""Core measures for Q57: repetition ratio R, pages, edit-1 pairs, context profiles."""
import os, re, sys, math, random, hashlib
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpora

# ---------- repetition ratio R (Codex protocol) ----------
def R_blocks(blocks):
    obs = 0
    exp = 0.0
    for ws in blocks:
        n = len(ws)
        if n < 2:
            continue
        obs += sum(a == b for a, b in zip(ws, ws[1:]))
        c = Counter(ws)
        exp += sum(v * (v - 1) for v in c.values()) / n
    return (obs / exp if exp else float('nan')), obs, exp

def paginate(tokens, size=150):
    return [tokens[i:i + size] for i in range(0, len(tokens), size)]

# ---------- Voynich pages by Currier language ----------
def voynich_pages(path, lang):
    """List of pages (lists of clean tokens) whose header $L == lang, file order."""
    import ivtff
    doc = ivtff.parse_file(path, os.path.basename(path))
    pages = []
    for page in doc['page_order']:
        info = doc['pages'][page]
        if info['header'].get('L') != lang:
            continue
        toks = []
        for lineno, rec in sorted(info['lines'].items()):
            if 'P' not in rec['meta']:
                continue
            for t in rec['tokens']:
                if corpora.CLEAN_RE.match(t):
                    toks.append(t)
        if toks:
            pages.append(toks)
    return pages

def truncate_pages(pages, n):
    out, kept = [], 0
    for p in pages:
        if kept >= n:
            break
        take = p[:n - kept]
        out.append(take)
        kept += len(take)
    return out

# ---------- edit-1 pair finding via deletion keys ----------
def del_keys(w):
    return {w[:i] + w[i + 1:] for i in range(len(w))}

def edit1_pairs(types):
    """All unordered type pairs at Levenshtein distance exactly 1."""
    types = list(types)
    typeset = set(types)
    buckets = defaultdict(list)
    for w in types:
        for d in del_keys(w):
            buckets[d].append(w)
    pairs = set()
    for d, ws in buckets.items():
        # substitution pairs: same length, share a deletion key
        for i in range(len(ws)):
            for j in range(i + 1, len(ws)):
                a, b = ws[i], ws[j]
                if len(a) == len(b):
                    pairs.add((a, b) if a < b else (b, a))
        # insertion/deletion pairs: the deletion key is itself a type
        if d in typeset:
            for w in ws:
                if w != d:
                    pairs.add((w, d) if w < d else (d, w))
    return sorted(pairs)

# ---------- context profiles ----------
def context_profiles(blocks):
    prof = defaultdict(Counter)
    for ws in blocks:
        for i, w in enumerate(ws):
            if i > 0:
                prof[w][ws[i - 1]] += 1
            if i + 1 < len(ws):
                prof[w][ws[i + 1]] += 1
    return prof

def cosine(ca, cb):
    if not ca or not cb:
        return 0.0
    common = set(ca) & set(cb)
    dot = sum(ca[k] * cb[k] for k in common)
    na = math.sqrt(sum(v * v for v in ca.values()))
    nb = math.sqrt(sum(v * v for v in cb.values()))
    return dot / (na * nb) if na and nb else 0.0

def median(xs):
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return float('nan')
    return xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2])

def bootstrap_ci(values, reps=2000, seed=1):
    rng = random.Random(seed)
    n = len(values)
    meds = []
    for _ in range(reps):
        meds.append(median([values[rng.randrange(n)] for _ in range(n)]))
    meds.sort()
    return meds[int(0.025 * reps)], meds[int(0.975 * reps)]
