"""Corpus loading for Q38 (wave10).

Reads the three shared Voynich transcriptions and builds Hebrew reference
corpora from downloaded open sources, plus derived controls:

- homophones: each letter written with k distinct signs (chosen i.i.d.)
- positional homophones: each letter has a word-initial sign and an other sign
- polyphony: pairs of letters merged into one sign (many-to-one)
- per-word permutation: a fresh alphabet permutation for every word
- random text: words drawn i.i.d. from the sign unigram distribution

Only shared inputs are read; downloaded sources live under data/.
"""
import collections
import json
import os
import random
import re
import sys
import xml.etree.ElementTree as ET

from ivtff import tokenize_text

LOCUS_RE = re.compile(r"^<([^>]+)>[ \t]*(.*)$")
HEB = "\u05d0-\u05ea"
HEB_RE = re.compile("[" + HEB + "]")
NON_HEB_RE = re.compile("[^" + HEB + "]")
FINALS = {"\u05da": "\u05db", "\u05dd": "\u05de", "\u05df": "\u05e0",
          "\u05e3": "\u05e4", "\u05e5": "\u05e6"}


# ---------- Voynich ----------

def voynich_words(path, prose_only=True):
    """Word tokens of one IVTFF transcription (P0 prose by default)."""
    words = []
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = LOCUS_RE.match(raw)
            if not m:
                continue
            locid, text = m.group(1), m.group(2)
            if "." not in locid:
                continue
            head, meta = (locid.split(",", 1) + [""])[:2]
            ptype = meta[1:] if meta else ""
            if prose_only and ptype != "P0":
                continue
            tk = tokenize_text(text)
            words.extend(t.lower() for t in tk["tokens"])
    return words


# ---------- Hebrew ----------

def hebrew_words_from_wlc(path, merge_finals=True):
    """Extract words from one morphhb WLC OSIS file."""
    raw = open(path, "r", encoding="utf-8").read()
    # text content only: drop tags, then keep Hebrew letters, split on anything else
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = raw.replace("\u05be", " ")  # maqaf joins words -> space
    words = []
    for chunk in raw.split():
        letters = HEB_RE.findall(chunk)
        if not letters:
            continue
        word = "".join(letters)
        if merge_finals:
            word = "".join(FINALS.get(c, c) for c in word)
        words.append(word)
    return words


def hebrew_words_from_sefaria(paths, merge_finals=True):
    """Extract words from Sefaria API JSON files ('he' fields)."""
    def flat(x):
        if isinstance(x, str):
            return [x]
        out = []
        for y in x:
            out += flat(y)
        return out
    words = []
    for p in paths:
        d = json.load(open(p, encoding="utf-8"))
        for text in flat(d["he"]):
            text = re.sub(r"\([" + HEB + r"]{1,3}\)", " ", text)  # (א) markers
            for chunk in text.split():
                letters = HEB_RE.findall(chunk)
                if not letters:
                    continue
                word = "".join(letters)
                if merge_finals:
                    word = "".join(FINALS.get(c, c) for c in word)
                words.append(word)
    return words


def subsample(words, n, seed):
    """Keep a random subset of n words (order preserved)."""
    if len(words) <= n:
        return list(words)
    rng = random.Random(seed)
    idx = sorted(rng.sample(range(len(words)), n))
    return [words[i] for i in idx]


# ---------- controls ----------

def homophonic(words, k, seed, positional=False):
    """Re-encode: each letter gets k signs; occurrences choose one at random."""
    rng = random.Random(seed)
    letters = sorted({c for w in words for c in w})
    signs = {}
    # use private-use characters as signs
    nxt = 0xE000
    for c in letters:
        signs[c] = [chr(nxt + i) for i in range(k)]
        nxt += k
    out = []
    for w in words:
        new = []
        for i, c in enumerate(w):
            if positional and k >= 2:
                choice = 0 if i == 0 else rng.randrange(1, k) if k > 2 else 1
            else:
                choice = rng.randrange(k)
            new.append(signs[c][choice])
        out.append("".join(new))
    return out


def polyphonic(words, seed, group=2):
    """Merge letters: one sign stands for group letters, value chosen per occurrence
    according to which letter was meant (many-to-one encoding)."""
    rng = random.Random(seed)
    letters = sorted({c for w in words for c in w})
    rng.shuffle(letters)
    merged = {}
    nxt = 0xE000
    for i in range(0, len(letters), group):
        grp = letters[i:i + group]
        sign = chr(nxt)
        nxt += 1
        for c in grp:
            merged[c] = sign
    return ["".join(merged[c] for c in w) for w in words]


def per_word_permutation(words, seed):
    """Fresh alphabet permutation for every word (the repo's deceptive control)."""
    rng = random.Random(seed)
    letters = sorted({c for w in words for c in w})
    out = []
    for w in words:
        perm = letters[:]
        rng.shuffle(perm)
        mp = dict(zip(letters, perm))
        out.append("".join(mp[c] for c in w))
    return out


def random_text(words, seed):
    """Words with the same lengths, drawn i.i.d. from the sign unigram distribution."""
    rng = random.Random(seed)
    chars = [c for w in words for c in w]
    out = []
    for w in words:
        out.append("".join(rng.choice(chars) for _ in w))
    return out


def save_words(words, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(words) + "\n")


def markov_text(words, order, seed):
    """Sample text from an n-gram sign model fitted on the same words, lengths kept."""
    rng = random.Random(seed)
    ctx = collections.defaultdict(collections.Counter)
    uni = collections.Counter()
    for w in words:
        hist = ["^"] * order
        for c in w:
            ctx[tuple(hist)][c] += 1
            uni[c] += 1
            hist = (hist + [c])[1:]
        ctx[tuple(hist)]["$"] += 1
    out = []
    for w in words:
        s = []
        hist = ["^"] * order
        for _ in w:
            dist = ctx[tuple(hist)]
            tot = sum(dist.values())
            x = rng.random() * tot
            acc = 0
            pick = None
            for c, k in dist.items():
                acc += k
                if x <= acc:
                    pick = c
                    break
            if pick is None or pick == "$":
                pick = rng.choice(list(uni))
            s.append(pick)
            hist = (hist + [pick])[1:]
        out.append("".join(s))
    return out


UNITS = re.compile("cth|ckh|cph|cfh|ch|sh|eee|iii|ii|ee")


def eva_units(words):
    """Greedy grouping of the EVA digraphs/trigraphs used by the depot convention."""
    def repl(m):
        return chr(0xF000 + ["cth", "ckh", "cph", "cfh", "ch", "sh", "eee", "iii", "ii", "ee"].index(m.group(0)))
    return [UNITS.sub(repl, w) for w in words]


def position_template_text(words, seed):
    """Position-dependent unigram generator: per-length, per-position sign
    distributions with independent positions (word-shape/template structure only)."""
    rng = random.Random(seed)
    pos = collections.defaultdict(collections.Counter)
    len_cnt = collections.Counter()
    uni = collections.Counter()
    for w in words:
        L = len(w)
        len_cnt[L] += 1
        for i, c in enumerate(w):
            pos[(L, i)][c] += 1
            uni[c] += 1
    lengths = sorted(len_cnt)
    weights = [len_cnt[x] for x in lengths]
    uni_items = list(uni.items())
    out = []
    for _ in range(len(words)):
        L = rng.choices(lengths, weights=weights)[0]
        w = []
        for i in range(L):
            cnt = pos.get((L, i))
            items = list(cnt.items()) if cnt and sum(cnt.values()) >= 20 else uni_items
            tot = sum(k for _, k in items)
            x = rng.random() * tot
            acc = 0
            for c, k in items:
                acc += k
                if x <= acc:
                    w.append(c)
                    break
            else:
                w.append(items[-1][0])
        out.append("".join(w))
    return out


CURRIER_RE = re.compile(r"currier'?s?[ \t]+language[ \t]+([AB])", re.IGNORECASE)


def voynich_words_by_currier(path):
    """P0 prose words split by Currier language label (from the file comments)."""
    out = {"A": [], "B": [], "?": []}
    cur = "?"
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw:
                continue
            if raw.startswith("#"):
                m = CURRIER_RE.search(raw)
                if m:
                    cur = m.group(1).upper()
                continue
            m = LOCUS_RE.match(raw)
            if not m:
                continue
            locid, text = m.group(1), m.group(2)
            if "." not in locid:
                continue
            head, meta = (locid.split(",", 1) + [""])[:2]
            if (meta[1:] if meta else "") != "P0":
                continue
            tk = tokenize_text(text)
            out[cur].extend(t.lower() for t in tk["tokens"])
    return out
