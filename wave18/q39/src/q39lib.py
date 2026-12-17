"""Q39 shared library: Hauer-Kondrak repetition-profile distance and its
length / within-length decomposition, plus IVTFF token loading.

All definitions are fixed in PRE-REGISTRATION.md. No word is assigned a meaning.
"""
import os
import math
from collections import Counter

import ivtff

# Composite EVA units (greedy longest match), as in study 125's "unit" variant.
EVA_UNITS = ["cth", "ckh", "cph", "cfh", "ch", "sh", "iii", "ii", "eee", "ee"]
# Each composite unit is replaced by one distinct single symbol so that the
# profile sees it as one sign (EVA itself uses only a-z, so digits are free).
UNIT_SYMBOL = {"cth": "1", "ckh": "2", "cph": "3", "cfh": "4", "ch": "5",
               "sh": "6", "iii": "7", "ii": "8", "eee": "9", "ee": "0"}

EVA_ALPHABET = set("abcdefghijklmnopqrstuvwxyz")
# GC v101 strict alphabet: letters (both cases) and digits, nothing else.
GC_ALPHABET = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")

# Characters removed from plaintext by the published Perl driver (no -r flag).
REMOVE_PTEXT = set("^,.'\";:-()![]<>?&#\u2010" + "0123456789" + "*\\")


def ivtff_tokens(path, alphabet, drop_flags=True, lowercase=True):
    """Strict token list from P-type lines of an IVTFF file.

    A token is kept iff every character is in *alphabet*, it has no parser
    flag (when drop_flags), and neither adjacent separator is the uncertain
    comma. Primary expansions of [a:b] are used.
    """
    doc = ivtff.parse_file(path, os.path.basename(path), lowercase=lowercase)
    out = []
    for page in doc["page_order"]:
        lines = doc["pages"][page]["lines"]
        for lineno in sorted(lines):
            rec = lines[lineno]
            if "P" not in rec["meta"]:
                continue
            toks = rec["tokens"]
            flags = rec["flags"]
            seps = rec["seps"]
            for i, t in enumerate(toks):
                if not t or any(c not in alphabet for c in t):
                    continue
                if drop_flags and flags[i]:
                    continue
                prev_sep = seps[i - 1] if i > 0 else "."
                next_sep = seps[i] if i < len(seps) else "."
                if prev_sep == "," or next_sep == ",":
                    continue
                out.append(t)
    return out


def merge_units(token, units=EVA_UNITS):
    """Greedy merge of composite EVA units into one distinct symbol each."""
    out = []
    i = 0
    n = len(token)
    while i < n:
        for u in units:
            if token.startswith(u, i):
                out.append(UNIT_SYMBOL[u])
                i += len(u)
                break
        else:
            out.append(token[i])
            i += 1
    return "".join(out)


def reddy_tokens(path, drop_uncertain=False):
    toks = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            for w in line.split():
                if drop_uncertain and "*" in w:
                    continue
                toks.append(w)
    return toks


def clean_reference_words(text):
    """Words of one reference file, cleaned as the published Perl run does.

    Lowercase, remove REMOVE_PTEXT characters, then split on whitespace. A
    leading whitespace run yields a leading empty field, as in Perl's split.
    """
    words = []
    for line in text.splitlines():
        line = line.lower()
        line = "".join(c for c in line if c not in REMOVE_PTEXT)
        if line and line[0].isspace():
            words.append("")
        words.extend(line.split())
    return words


def pattern(word):
    """Hauer-Kondrak word pattern: character multiplicities, descending."""
    counts = sorted(Counter(word).values(), reverse=True)
    return ",".join(str(c) for c in counts)


def length_of(pattern_key):
    return sum(int(x) for x in pattern_key.split(",")) if pattern_key else 0


def profile_distribution(tokens):
    """Normalised pattern distribution; words longer than 50 are skipped."""
    dist = Counter()
    for w in tokens:
        if len(w) > 50:
            continue
        dist[pattern(w)] += 1
    total = sum(dist.values())
    return {k: v / total for k, v in dist.items()}


def length_distribution(profile):
    dist = Counter()
    for k, v in profile.items():
        dist[length_of(k)] += v
    return dict(dist)


def bhattacharyya(p, q):
    """Bhattacharyya coefficient over the union of keys."""
    return sum(math.sqrt(p.get(k, 0.0) * q.get(k, 0.0)) for k in set(p) | set(q))


def decompose(p, q):
    """Return B_P, B_L, total, length and within-length distances."""
    bp = bhattacharyya(p, q)
    bl = bhattacharyya(length_distribution(p), length_distribution(q))
    inf = math.inf
    return {"B_P": bp, "B_L": bl,
            "total": -math.log(bp) if bp > 0 else inf,
            "length": -math.log(bl) if bl > 0 else inf,
            "within": (-math.log(bp / bl) if bp > 0 and bl > 0 else inf)}


def _conditional_by_length(profile):
    by_len = {}
    for k, v in profile.items():
        by_len.setdefault(length_of(k), Counter())[k] += v
    return {L: {k: v / sum(c.values()) for k, v in c.items()}
            for L, c in by_len.items()}


def length_counts(tokens):
    """Raw observation counts per word length (for equal-length eligibility)."""
    c = Counter()
    for w in tokens:
        if len(w) <= 50:
            c[len(w)] += 1
    return c


def within_length_coefficient(p, q, c_p, c_q, lengths=(3, 4, 5, 6),
                              min_ref=20, min_query=10):
    """Mean per-length Bhattacharyya coefficient, or None if ineligible.

    p, q are normalised profile distributions; c_p, c_q are raw length counts.
    """
    cp = _conditional_by_length(p)
    cq = _conditional_by_length(q)
    coefs = []
    for L in lengths:
        if c_q[L] < min_ref or c_p[L] < min_query:
            return None
        coefs.append(bhattacharyya(cp.get(L, {}), cq.get(L, {})))
    return sum(coefs) / len(coefs)


def equal_length_distance(p, q, c_p, c_q, lengths=(3, 4, 5, 6),
                          min_ref=20, min_query=10):
    b = within_length_coefficient(p, q, c_p, c_q, lengths, min_ref, min_query)
    if b is None:
        return None
    return -math.log(b) if b > 0 else math.inf


def rank_of(target, distances):
    """1 + number of entries strictly closer than target (ties share rank)."""
    d = distances[target]
    return 1 + sum(1 for v in distances.values() if v < d - 1e-12)


def load_references(udhr_dir, suffix=".txt"):
    """Load every udhr-* file ending with suffix as cleaned token lists."""
    refs = {}
    for name in sorted(os.listdir(udhr_dir)):
        if not name.startswith("udhr-") or not name.endswith(suffix):
            continue
        with open(os.path.join(udhr_dir, name), encoding="utf-8",
                  errors="replace") as fh:
            words = clean_reference_words(fh.read())
        if words:
            refs[name] = words
    return refs
