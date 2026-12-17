"""Shared helpers for the B10 meter workstream."""
import re
import unicodedata

import numpy as np

VOY_VOWELS = set("aeiou")
VOY_VOWELS_Y = set("aeiouy")
LAT_VOWELS = set("aeiouy")
WORD_RE = re.compile(r"[A-Za-z]+")


def normalize_latin(text):
    """Lowercase, strip accents, unify j/i and the u/v spelling noise minimally."""
    text = text.lower()
    text = text.replace("æ", "ae").replace("œ", "oe")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.replace("j", "i")
    return text


def latin_tokens(text):
    return WORD_RE.findall(normalize_latin(text))


def vowel_groups(token, vowels):
    """Number of maximal vowel runs (syllable proxy)."""
    n = 0
    prev = False
    for c in token:
        v = c in vowels
        if v and not prev:
            n += 1
        prev = v
    return n


def latin_vowel_groups(token):
    t = normalize_latin(token)
    t = t.replace("qu", "q")  # u after q is consonantal
    return vowel_groups(t, LAT_VOWELS)


def voy_vowel_groups(token, y_vowel=False):
    return vowel_groups(token, VOY_VOWELS_Y if y_vowel else VOY_VOWELS)


def line_stats(lines, syl_fn):
    """lines: list of token lists. Returns arrays of words, chars, syllables."""
    words = np.array([len(t) for t in lines], dtype=float)
    chars = np.array([sum(len(w) for w in t) for t in lines], dtype=float)
    syll = np.array([sum(syl_fn(w) for w in t) for t in lines], dtype=float)
    return words, chars, syll


def cv(x):
    x = np.asarray(x, dtype=float)
    return float(x.std(ddof=1) / x.mean())


def entropy_neff(counts):
    """Shannon entropy (nats) and effective number of classes from integer counts."""
    c = np.asarray(counts, dtype=float)
    c = c[c > 0]
    p = c / c.sum()
    h = float(-(p * np.log(p)).sum())
    return h, float(np.exp(h))


def cramers_v(table):
    """table: 2D numpy array of counts."""
    t = np.asarray(table, dtype=float)
    n = t.sum()
    if n == 0:
        return float("nan")
    exp = t.sum(axis=1, keepdims=True) * t.sum(axis=0, keepdims=True) / n
    with np.errstate(divide="ignore", invalid="ignore"):
        chi2 = np.nansum((t - exp) ** 2 / exp)
    k = min(t.shape[0], t.shape[1]) - 1
    if k <= 0:
        return float("nan")
    return float(np.sqrt(chi2 / (n * k)))


def chi2_table(table):
    t = np.asarray(table, dtype=float)
    n = t.sum()
    exp = t.sum(axis=1, keepdims=True) * t.sum(axis=0, keepdims=True) / n
    with np.errstate(divide="ignore", invalid="ignore"):
        chi2 = np.nansum((t - exp) ** 2 / exp)
    return float(chi2), exp


def bootstrap_cv(x, n_boot=10000, seed=1):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, dtype=float)
    n = len(x)
    out = np.empty(n_boot)
    for b in range(n_boot):
        s = x[rng.integers(0, n, n)]
        out[b] = s.std(ddof=1) / s.mean()
    return np.percentile(out, [2.5, 97.5])


def bootstrap_v(lines, syl_fn, n_boot=2000, seed=2, max_syl=7):
    """Bootstrap Cramer's V of final-vs-middle syllable counts by resampling lines."""
    rng = np.random.default_rng(seed)
    n = len(lines)
    out = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n, n)
        tab = np.zeros((2, max_syl))
        for i in idx:
            toks = lines[i]
            if len(toks) < 4:
                continue
            for pos, tok in enumerate(toks):
                s = min(syl_fn(tok), max_syl) - 1
                if pos == len(toks) - 1:
                    tab[0, s] += 1
                elif 2 <= pos <= len(toks) - 3:
                    tab[1, s] += 1
        out[b] = cramers_v(tab)
    return np.nanpercentile(out, [2.5, 97.5])


def final_middle_table(lines, syl_fn, max_syl=7):
    tab = np.zeros((2, max_syl))
    for toks in lines:
        if len(toks) < 4:
            continue
        for pos, tok in enumerate(toks):
            s = min(syl_fn(tok), max_syl) - 1
            if pos == len(toks) - 1:
                tab[0, s] += 1
            elif 2 <= pos <= len(toks) - 3:
                tab[1, s] += 1
    return tab
