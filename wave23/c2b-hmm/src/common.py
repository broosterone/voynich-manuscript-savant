"""Shared utilities: parsing, Latin n-gram LM, metrics."""
import json
import math
import unicodedata
from collections import Counter, defaultdict

DATA = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/data"

ALPHABET = list("abcdefghilmnopqrstuvxyz")  # 22 letters present in Latin corpus
# the Naibbe encoder normalizes to a-z - j,k,w = 23 letters; the LM corpus has 22.
ALPHABET23 = list("abcdefghilmnopqrstuvxyz")  # 23-letter plaintext alphabet (z has ~0 Latin mass)

def clean_line(text):
    normalized = unicodedata.normalize("NFD", text)
    no_diacritics = "".join(c for c in normalized if unicodedata.category(c) != "Mn")
    replacements = {"\u00e6": "ae", "\u00c6": "ae", "\u0153": "oe", "\u0152": "oe",
                    "\u00f0": "d", "\u00d0": "d", "\u00fe": "th", "\u00de": "th",
                    "\u0142": "l", "\u0141": "l", "\u00df": "ss", "\u00f8": "o", "\u00d8": "o"}
    replaced = "".join(replacements.get(c, c) for c in no_diacritics)
    cleaned = "".join(c for c in replaced if c.isalpha()).upper()
    cleaned = cleaned.replace("W", "UU").replace("J", "I").replace("K", "C")
    return cleaned.lower()

def read_cipher(path):
    lines = []
    for raw in open(path):
        toks = raw.split()
        if toks:
            lines.append(toks)
    return lines

def read_truth_tokens(path):
    return json.load(open(path))

def read_truth_lines(path):
    return [l.strip() for l in open(path) if l.strip()]

class NgramLM:
    """Witten-Bell interpolated character n-gram over the 22-letter Latin alphabet."""
    def __init__(self, text, order=3):
        self.order = order
        self.counts = [Counter() for _ in range(order + 1)]  # counts[n][context+char]
        self.context_tot = [Counter() for _ in range(order + 1)]
        self.context_types = [Counter() for _ in range(order + 1)]
        padded = "#" * (order - 1) + text + "#"
        for n in range(1, order + 1):
            for i in range(order - 1, len(padded)):
                ctx = padded[i - n + 1:i]
                ch = padded[i]
                self.counts[n][ctx + ch] += 1
                self.context_tot[n][ctx] += 1
            for k in self.counts[n]:
                self.context_types[n][k[:n-1]] += 1
        self.vocab = set(text)

    def logp(self, ch, ctx):
        """P(ch | ctx) with Witten-Bell interpolation, ctx is a string (may be empty)."""
        ctx = ctx[-(self.order - 1):] if self.order > 1 else ""
        p = 1.0 / (len(self.vocab) + 1)
        for n in range(1, self.order + 1):
            c = ctx[-(n - 1):] if n > 1 else ""
            tot = self.context_tot[n].get(c, 0)
            cnt = self.counts[n].get(c + ch, 0)
            if tot == 0:
                break
            lam = tot / (tot + self.context_types[n][c])
            p = lam * cnt / tot + (1 - lam) * p
        return math.log(p)

    def score(self, text):
        ctx = ""
        s = 0.0
        for ch in text:
            s += self.logp(ch, ctx)
            ctx = (ctx + ch)[-(self.order - 1):]
        return s

def bigram_matrix(lm_text, letters, alpha=0.5):
    """Smoothed P(b|a) matrix and unigram vector over the given letter list."""
    idx = {c: i for i, c in enumerate(letters)}
    n = len(letters)
    C = [[0.0] * n for _ in range(n)]
    uni = [0.0] * n
    for a, b in zip(lm_text, lm_text[1:]):
        if a in idx and b in idx:
            C[idx[a]][idx[b]] += 1
            uni[idx[a]] += 1
    T = [[0.0] * n for _ in range(n)]
    for a in range(n):
        tot = sum(C[a]) + alpha * n
        for b in range(n):
            T[a][b] = (C[a][b] + alpha) / tot
    tot = sum(uni) + alpha * n
    pi = [(u + alpha) / tot for u in uni]
    return T, pi

def edit_matches(pred, true):
    """Matched letters under optimal Levenshtein alignment."""
    m, n = len(pred), len(true)
    if m == 0 or n == 0:
        return 0
    # dp[i][j] = max matches for pred[:i], true[:j]
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            best = max(dp[i-1][j], dp[i][j-1])
            if pred[i-1] == true[j-1]:
                best = max(best, dp[i-1][j-1] + 1)
            else:
                best = max(best, dp[i-1][j-1])
            dp[i][j] = best
    return dp[m][n]

def token_accuracy(pred_tokens, true_tokens):
    hit = tot = 0
    for pl, tl in zip(pred_tokens, true_tokens):
        for p, t in zip(pl, tl):
            tot += 1
            if p == t:
                hit += 1
    return hit / max(1, tot)

def char_accuracy(pred_tokens, true_tokens):
    hit = tot = 0
    for pl, tl in zip(pred_tokens, true_tokens):
        p = "".join(pl); t = "".join(tl)
        tot += len(t)
        hit += edit_matches(p, t)
    return hit / max(1, tot)
