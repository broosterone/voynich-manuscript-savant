#!/usr/bin/env python3
"""Corpus loading and matched-size sampling for workstream P (HMM gain).

Read-only inputs from the Voynich assault project; nothing is written here.
"""
import json
import random
import re
import unicodedata
from pathlib import Path

WS = Path("/home/one/.openclaw/workspace")
PROJ = WS / "projects" / "voynich-assault-2026-12-16"
SHARED = WS / "tmp" / "voynich-2026-12-16"
SEED = 20261216

TOKEN = re.compile(r"^[a-z]+$")
P_META = re.compile(r"^[@+=&*]P")

SOURCES = {
    "ZL": ("jsonl", PROJ / "wave1/b1-corpus/data/tokens_zl.jsonl"),
    "IT": ("jsonl", PROJ / "wave1/b1-corpus/data/tokens_it.jsonl"),
    "LATIN": ("prose", PROJ / "wave2/e1-bounds/data/latin_pg218.txt"),
    "ITALIAN": ("prose_marked", PROJ / "wave3/c4-battery/data/pg45334_raw.txt"),
    "NAIBBE": ("flat", PROJ / "wave2/e1-bounds/data/naibbe_ciphertext.txt"),
    "TIMM": ("flat", PROJ / "wave2/e1-bounds/data/timm_selfcitation.txt"),
}


def prose_words(line):
    s = unicodedata.normalize("NFD", line)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z]+", " ", s)
    return s.split()


def eva_token(tok):
    tok = tok.replace("'", "")
    return tok if TOKEN.match(tok) else None


def load_corpus(name):
    """Return list of (page_or_block_id, [word tokens]) for one corpus."""
    kind, path = SOURCES[name]
    out = []
    if kind == "jsonl":
        with open(path, encoding="utf-8") as fh:
            for raw in fh:
                rec = json.loads(raw)
                if not P_META.match(rec.get("meta", "")):
                    continue
                toks = [t for t in (eva_token(x) for x in rec["tokens"]) if t]
                if toks:
                    out.append((rec.get("page", "?"), toks))
    elif kind == "flat":
        with open(path, encoding="utf-8", errors="replace") as fh:
            for i, raw in enumerate(fh):
                toks = [t for t in (eva_token(x) for x in raw.split()) if t]
                if toks:
                    out.append((f"b{i}", toks))
    elif kind == "prose":
        with open(path, encoding="utf-8", errors="replace") as fh:
            for i, raw in enumerate(fh):
                if i < 5:  # Gutenberg header, same rule as g2lib.py
                    continue
                toks = prose_words(raw)
                if toks:
                    out.append((f"b{i}", toks))
    elif kind == "prose_marked":
        active = False
        with open(path, encoding="utf-8", errors="replace") as fh:
            for i, raw in enumerate(fh):
                if "START OF THE PROJECT GUTENBERG" in raw:
                    active = True
                    continue
                if "END OF THE PROJECT GUTENBERG" in raw:
                    break
                if active:
                    toks = prose_words(raw)
                    if toks:
                        out.append((f"b{i}", toks))
    else:
        raise ValueError(kind)
    return out


def take_sample(lines, target=20000, seed=SEED):
    """Shuffle lines with seed and take whole lines until cumulative >= target."""
    rng = random.Random(seed)
    order = list(range(len(lines)))
    rng.shuffle(order)
    out = []
    n = 0
    for i in order:
        out.append(lines[i])
        n += len(lines[i][1])
        if n >= target:
            break
    return out


def currier_labels(path=SHARED / "ZL3b-n.txt"):
    """Page -> Currier language (A/B), from the ZL page headers and comments."""
    labels = {}
    cur = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            m = re.match(r"^<([^>.,]+)>", raw)
            if m:
                cur = m.group(1)
                q = re.search(r"\$Q=([AB])", raw)
                if q:
                    labels[cur] = q.group(1)
            elif raw.startswith("#") and cur:
                c = re.search(r"[Ll]anguage\s+([AB])", raw)
                if c and "urrier" in raw:
                    labels[cur] = c.group(1)
    return labels


def word_sequences(lines):
    return [toks for _, toks in lines]


def glyph_sequences(lines, fold_fn=lambda c: c):
    """Each word becomes its own letter sequence (word lengths stay external)."""
    seqs = []
    for _, toks in lines:
        for w in toks:
            seqs.append([fold_fn(ch) for ch in w])
    return seqs


def letter_count(lines):
    return sum(len(w) for _, toks in lines for w in toks)
