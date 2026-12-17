"""Evaluation metrics (same definitions as C2) and oracle-key ceiling."""
from __future__ import annotations

import numpy as np


def levenshtein_counts(a, b):
    n, m = len(a), len(b)
    INF = 10 ** 9
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    op = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            d = dp[i][j]
            if d >= INF:
                continue
            if i < n and j < m:
                cost = 0 if a[i] == b[j] else 1
                if d + cost < dp[i + 1][j + 1]:
                    dp[i + 1][j + 1] = d + cost
                    op[i + 1][j + 1] = ("match" if cost == 0 else "sub", i, j)
            if i < n and d + 1 < dp[i + 1][j]:
                dp[i + 1][j] = d + 1
                op[i + 1][j] = ("del", i, j)
            if j < m and d + 1 < dp[i][j + 1]:
                dp[i][j + 1] = d + 1
                op[i][j + 1] = ("ins", i, j)
    matches = subs = ins = dels = 0
    i, j = n, m
    while (i, j) != (0, 0):
        o, pi, pj = op[i][j]
        if o == "match":
            matches += 1
        elif o == "sub":
            subs += 1
        elif o == "del":
            dels += 1
        else:
            ins += 1
        i, j = pi, pj
    return matches, subs, ins, dels


ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def evaluate(decoded_lines, truth_lines):
    """decoded_lines: list of letter strings; truth_lines: list of strings."""
    total_truth = total_match = 0
    for dec, truth in zip(decoded_lines, truth_lines):
        m, s, i, d = levenshtein_counts(dec, truth)
        total_match += m
        total_truth += len(truth)
    return total_match / max(1, total_truth)


def token_accuracy(token_letters, truth_tokens):
    ok = n = 0
    for dec, truth in zip(token_letters, truth_tokens):
        ok += int(dec == truth)
        n += 1
    return ok / max(1, n)


def token_letters_from_stream(corpus, letters):
    """Slice the decoded letter stream back into per-token strings."""
    out = []
    i = 0
    for seq in corpus.seg:
        k = len(seq)
        out.append("".join(ALPHABET[l] for l in letters[i:i + k]))
        i += k
    return out


def decoded_lines(corpus, letters):
    """Per-line decoded strings (for the Levenshtein character accuracy)."""
    lines = []
    tok_i = 0
    pos = 0
    for line in corpus.tokens_by_line:
        n = sum(len(seq) for seq in corpus.seg[tok_i:tok_i + len(line)])
        lines.append("".join(ALPHABET[l] for l in letters[pos:pos + n]))
        tok_i += len(line)
        pos += n
    return lines


def oracle_key(corpus, truth_tokens, n_letters=26):
    """Ceiling diagnostic: best hard key given truth, via proportional grouping.

    For a token with k atoms and L true letters, atom j is assigned the letter
    of group floor(j * L / k); per atom the majority vote over occurrences wins.
    Uses truth - development-only control.
    """
    votes = [np.zeros(n_letters) for _ in range(len(corpus.vocab))]
    for seq, truth in zip(corpus.seg, truth_tokens):
        k, L = len(seq), len(truth)
        if L == 0:
            continue
        for j, a in enumerate(seq):
            g = min(L - 1, (j * L) // k)
            votes[corpus.vocab[a]][ord(truth[g]) - 97] += 1
    key = np.zeros(len(corpus.vocab), dtype=np.int8)
    for a, v in enumerate(votes):
        key[a] = int(np.argmax(v)) if v.sum() > 0 else 0
    return key
