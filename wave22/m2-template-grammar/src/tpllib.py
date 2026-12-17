#!/usr/bin/env python3
"""Slot-template grammar: corpus loading, segmentation, fitting, generation."""
from __future__ import annotations
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import ivtff

SHARED = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
P_META = re.compile(r'^[@+=&*]P')
SUFFIXES = ('edy','dy','aiin','ey','ol','ar','al','or','in')

def eva_token(tok):
    tok = tok.replace("'", '')
    return tok if re.fullmatch(r'[a-z]+', tok) else None

def load_zl(path=None):
    path = path or SHARED / 'ZL3b-n.txt'
    parsed = ivtff.parse_file(str(path), path.name)
    lines = []
    for page in parsed['page_order']:
        rec = parsed['pages'][page]
        for lineno in sorted(rec['lines']):
            entry = rec['lines'][lineno]
            if not P_META.match(entry['meta']): continue
            toks = [t for t in (eva_token(x) for x in entry['tokens']) if t]
            if toks: lines.append(toks)
    return lines

def onset_of(word):
    if word.startswith('qo'): return 'qo'
    for m in ('cth','ckh','cph','cfh','ch','sh'):
        if word.startswith(m): return m
    return word[0]

def suffix_of(word):
    for s in SUFFIXES:
        if word.endswith(s) and len(word) > len(s): return s
    return word[-1]

def segment(word):
    o = onset_of(word); s = suffix_of(word)
    m = word[len(o):len(word)-len(s)] if len(word) > len(o)+len(s) else ''
    return o, m, s

def b6_suffix_class(w):
    for s in SUFFIXES:
        if w.endswith(s): return s
    return 'other'

def position_codes(lines):
    pos = []
    for ln in lines:
        n = len(ln)
        for i in range(n):
            pos.append(0 if i == 0 else (2 if i == n-1 else 1))
    return np.array(pos, np.int64)

def draw_idx(rng, p, size=1):
    c = np.cumsum(p); c[-1] = 1.0
    return np.searchsorted(c, rng.random(size), side='right')


def line_lengths_to(n_tokens, lengths):
    out, n = [], 0
    i = 0
    while n < n_tokens:
        L = min(lengths[i % len(lengths)], n_tokens - n)
        out.append(L); n += L; i += 1
    return out


class TplModel:
    """Template model fitted on ZL: P(onset,suffix), P(stem).

    variant:
      'marg'  - P(o) P(s) P(m)          (fully independent slots)
      'cond'  - P(o,s) P(m)             (template joint, global stem)
      'pos'   - P(o,s | position) P(m)
      'chain' - P(t_i | t_{i-1}) P(m)    (template Markov chain)
    """
    def __init__(self, lines):
        self.lines = lines
        toks = [w for ln in lines for w in ln]
        seg = [segment(w) for w in toks]
        self.onset_c = Counter(o for o,_,_ in seg)
        self.suff_c = Counter(s for _,_,s in seg)
        self.stem_c = Counter(m for _,m,_ in seg)
        self.tpl_c = Counter((o,s) for o,m,s in seg)
        self.tpl_pos_c = defaultdict(Counter)
        pos = position_codes(lines)
        for (o,m,s), p in zip(seg, pos):
            self.tpl_pos_c[int(p)][(o,s)] += 1
        self.tpl_chain_c = defaultdict(Counter)
        for ln in lines:
            for w1, w2 in zip(ln, ln[1:]):
                o1,m1,s1 = segment(w1); o2,m2,s2 = segment(w2)
                self.tpl_chain_c[(o1,s1)][(o2,s2)] += 1
        self.onsets = sorted(self.onset_c)
        self.suffixes = sorted(self.suff_c)
        self.templates = sorted(self.tpl_c)
        self.stems = sorted(self.stem_c)
        self.line_lengths = [len(ln) for ln in lines]

    def stem_dist(self, a=1.5, b=0.0, k=None, eps=0.0):
        """Mixture over stems ranked by observed frequency:
        (1-eps) * offset-Zipf (i+b)^-a + eps * uniform, i = 1..k."""
        counts = np.array([self.stem_c[m] for m in self.stems], float)
        order = np.argsort(-counts)
        k = k or len(self.stems)
        keep = order[:k]
        arr = [self.stems[i] for i in keep]
        i = np.arange(1, k + 1, dtype=float)
        w = (i + b) ** (-a)
        w = w / w.sum()
        p = (1 - eps) * w + eps / k
        return arr, p / p.sum()

    def generate(self, variant, rng, stem_a=1.5, stem_b=0.0, stem_k=None, stem_eps=0.0, n_tokens=38718):
        stem_arr, p_stem = self.stem_dist(stem_a, stem_b, stem_k, stem_eps)
        lens = line_lengths_to(n_tokens, self.line_lengths)
        pos = np.concatenate([[0] if L == 1 else [0] + [1]*(L-2) + [2] for L in lens]) if lens else np.array([], np.int64)
        stem_idx = draw_idx(rng, p_stem, n_tokens)
        stems = [stem_arr[i] for i in stem_idx]

        if variant == 'marg':
            p_on = np.array([self.onset_c[o] for o in self.onsets], float); p_on /= p_on.sum()
            p_su = np.array([self.suff_c[s] for s in self.suffixes], float); p_su /= p_su.sum()
            oi = draw_idx(rng, p_on, n_tokens); si = draw_idx(rng, p_su, n_tokens)
            words = [self.onsets[a] + m + self.suffixes[b] for a, m, b in zip(oi, stems, si)]
        else:
            p_tpl = np.array([self.tpl_c[t] for t in self.templates], float); p_tpl /= p_tpl.sum()
            if variant == 'cond':
                ti = draw_idx(rng, p_tpl, n_tokens)
            elif variant == 'pos':
                ti = np.empty(n_tokens, np.int64)
                for pc in (0, 1, 2):
                    mask = pos == pc
                    if mask.any():
                        arr = np.array([self.tpl_pos_c[pc][t] for t in self.templates], float)
                        ti[mask] = draw_idx(rng, arr/arr.sum(), int(mask.sum()))
            else:  # chain
                ti = np.empty(n_tokens, np.int64)
                chain = {}
                for t, c in self.tpl_chain_c.items():
                    arr = np.array([c[u] for u in self.templates], float)
                    chain[t] = arr / arr.sum()
                prev = None
                # sequential draws but cheap: one searchsorted per token
                for i in range(n_tokens):
                    p = chain.get(prev) if prev is not None else None
                    if p is None: p = p_tpl
                    ti[i] = draw_idx(rng, p)[0]
                    prev = self.templates[ti[i]]
            words = [self.templates[t][0] + m + self.templates[t][1] for t, m in zip(ti, stems)]

        out, k = [], 0
        for L in lens:
            out.append(words[k:k+L]); k += L
        return out


def generate_unigram(lines, rng, n_tokens=38718):
    toks = [w for ln in lines for w in ln]
    c = Counter(toks)
    words = sorted(c)
    p = np.array([c[w] for w in words], float); p /= p.sum()
    lens = line_lengths_to(n_tokens, [len(ln) for ln in lines])
    idx = draw_idx(rng, p, n_tokens)
    seq = [words[i] for i in idx]
    out, k = [], 0
    for L in lens:
        out.append(seq[k:k+L]); k += L
    return out


def generate_copy(lines, rng, p_copy=0.1, n_tokens=38718):
    uni = generate_unigram(lines, rng, n_tokens)
    out = []
    prev = None
    for ln in uni:
        new = []
        for w in ln:
            if prev is not None and rng.random() < p_copy:
                new.append(prev)
            else:
                new.append(w)
            prev = new[-1]
        out.append(new)
    return out
