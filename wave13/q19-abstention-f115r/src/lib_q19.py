"""Q19 library: Voynich text parsing, Witten-Bell n-gram model, Delta test.

Workstream Q19, wave 13. No word is assigned a meaning anywhere here.
"""
import math
import random
import re
from collections import Counter, defaultdict

SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"


# ---------------------------------------------------------------- parsing
def load_words(path):
    """Return [(page, line_no, word)] for P0 text lines, words cleaned.

    Tags, {..} and [..] alternatives are removed; ',' is a word separator;
    only words matching ^[a-z]+$ are kept.
    """
    out = []
    kept = dropped = 0
    for ln in open(path, encoding="utf-8"):
        m = re.match(r"<f([^.]+)\.(\d+),([^>]*)>", ln)
        if not m:
            continue
        page, lineno, meta = m.group(1), int(m.group(2)), m.group(3)
        if not meta.split(",")[0].endswith("P0"):
            continue
        body = ln.split(">", 1)[1]
        body = re.sub(r"<[^>]*>", "", body)
        body = re.sub(r"\{[^}]*\}", "", body)
        body = re.sub(r"\[[^\]]*\]", "", body)
        body = body.replace(",", ".")
        for w in re.split(r"[.\s]+", body):
            if not w:
                continue
            if re.fullmatch(r"[a-z]+", w):
                out.append((page, lineno, w))
                kept += 1
            else:
                dropped += 1
    return out, kept, dropped


def page_order(words):
    seen = []
    for p, _, _ in words:
        if p not in seen:
            seen.append(p)
    return seen


def fold_of(pages, page):
    return pages.index(page) % 2


# ---------------------------------------------------------------- WB model
class WBModel:
    """Interpolated trigram over characters, Witten-Bell smoothing."""

    def __init__(self, words):
        self.c1 = Counter()
        self.c2 = Counter()
        self.c3 = Counter()
        for w in words:
            s = "^" + w + "$"
            self.c1.update(s)
            for a, b in zip(s, s[1:]):
                self.c2[(a, b)] += 1
            for a, b, c in zip(s, s[1:], s[2:]):
                self.c3[(a, b, c)] += 1
        self.h2 = Counter()
        for (b, c), v in self.c2.items():
            self.h2[b] += v
        self.h3 = Counter()
        for (a, b, c), v in self.c3.items():
            self.h3[(a, b)] += v
        self.T2 = Counter()
        for b, c in self.c2:
            self.T2[b] += 1
        self.T3 = Counter()
        for a, b, c in self.c3:
            self.T3[(a, b)] += 1
        self.N = sum(self.c1.values())

    def logp1(self, c):
        p = self.c1[c] / self.N if self.N else 0.0
        return math.log(p if p > 0 else 1e-12)

    def logp2(self, c, b):
        t = self.T2[b]
        h = self.h2[b]
        if h + t == 0:
            return self.logp1(c)
        return math.log((self.c2[(b, c)] + t * math.exp(self.logp1(c))) / (h + t))

    def logp3(self, c, a, b):
        t = self.T3[(a, b)]
        h = self.h3[(a, b)]
        if h + t == 0:
            return self.logp2(c, b)
        return math.log((self.c3[(a, b, c)] + t * math.exp(self.logp2(c, b))) / (h + t))


# ---------------------------------------------------------------- Delta
def occurrences(words, glyph, min_after=2):
    """[(page, word_index, pos, c1, c2)] for glyph with >= min_after chars after."""
    L = len(glyph)
    out = []
    for wi, (page, _, w) in enumerate(words):
        start = 0
        while True:
            i = w.find(glyph, start)
            if i < 0:
                break
            if len(w) - i - L >= min_after:
                c1 = w[i + L] if len(w) - i - L >= 1 else None
                c2 = w[i + L + 1] if len(w) - i - L >= 2 else None
                out.append((page, wi, i, c1, c2))
            start = i + 1
    return out


def build_models(words, pages):
    """Two fold models; each trained on words of the other fold's pages.

    Words containing f, p or the synthetic markers F, P are excluded: the
    evaluated abbreviations never appear in training.
    """
    return {f: WBModel([w for (p, _, w) in words
                        if fold_of(pages, p) != f and not (set(w) & set("fpFP"))])
            for f in (0, 1)}


def delta_with_models(words, glyph, x, models, pages):
    """Per-occurrence delta = logP(c2|e,c1) - logP(c2|x,c1).

    words: [(page, line, word)]; a page is never split between folds.
    Returns [(page, delta, pos)].
    """
    out = []
    for page, wi, pos, c1, c2 in occurrences(words, glyph):
        m = models[fold_of(pages, page)]
        out.append((page, m.logp3(c2, "e", c1) - m.logp3(c2, x, c1), pos))
    return out


def delta_occurrences(words, glyph, x, pages):
    return delta_with_models(words, glyph, x, build_models(words, pages), pages)


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def page_bootstrap(rows, reps=2000, level=0.95, seed=19):
    """Percentile CI resampling pages; rows = [(page, value, ...)]."""
    rng = random.Random(seed)
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r[1])
    pages = sorted(by)
    means = []
    for _ in range(reps):
        acc = []
        for _ in pages:
            acc.extend(by[pages[rng.randrange(len(pages))]])
        means.append(sum(acc) / len(acc))
    means.sort()
    lo = means[int((1 - level) / 2 * reps)]
    hi = means[int((1 + level) / 2 * reps) - 1]
    return {
        "mean": mean(r[1] for r in rows),
        "ci_lo": lo,
        "ci_hi": hi,
        "n": len(rows),
        "pages": len(by),
        "level": level,
    }


def normal_ci(values, level=0.95):
    vals = list(values)
    n = len(vals)
    mu = mean(vals)
    sd = (sum((v - mu) ** 2 for v in vals) / (n - 1)) ** 0.5
    z = 1.959963984540054 if level == 0.95 else 2.2414027276049473
    half = z * sd / math.sqrt(n)
    return {"mean": mu, "ci_lo": mu - half, "ci_hi": mu + half, "n": n}


def shuffle_c1(words, glyph, x, model_for_page, folds, pages, reps=1000, seed=19):
    """Permutation test: shuffle c1 among occurrences of the same glyph."""
    occ = occurrences(words, glyph)
    rng = random.Random(seed)
    c1s = [o[3] for o in occ]
    obs = mean(model_for_page(o[0]).logp3(o[4], "e", o[3]) - model_for_page(o[0]).logp3(o[4], x, o[3]) for o in occ)
    null = []
    for _ in range(reps):
        perm = c1s[:]
        rng.shuffle(perm)
        vals = []
        for o, c1 in zip(occ, perm):
            m = model_for_page(o[0])
            vals.append(m.logp3(o[4], "e", c1) - m.logp3(o[4], x, c1))
        null.append(sum(vals) / len(vals))
    ge = sum(1 for v in null if v >= obs)
    return {"observed": obs, "p_perm": (ge + 1) / (reps + 1), "null_mean": mean(null)}


def synthesize(words, rng, frac=0.5, a="te", b="ke", A="F", B="P"):
    """Replace a random fraction of a->A and b->B (non-overlapping, left to right)."""
    out = []
    for page, line, w in words:
        res = []
        i = 0
        while i < len(w):
            if w.startswith(a, i) and rng.random() < frac:
                res.append(A)
                i += len(a)
            elif w.startswith(b, i) and rng.random() < frac:
                res.append(B)
                i += len(b)
            else:
                res.append(w[i])
                i += 1
        out.append((page, line, "".join(res)))
    return out


def power_from(values, n, reps=1000, seed=19):
    """Fraction of reps whose 95% normal CI excludes 0, drawing n values."""
    rng = random.Random(seed)
    vals = list(values)
    mu = mean(vals)
    sd = (sum((v - mu) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    hits = 0
    for _ in range(reps):
        s = [vals[rng.randrange(len(vals))] for _ in range(n)]
        m = sum(s) / n
        half = 1.959963984540054 * sd / math.sqrt(n)
        if m - half > 0 or m + half < 0:
            hits += 1
    return hits / reps
