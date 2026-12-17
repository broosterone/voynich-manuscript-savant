"""Alignment helpers for Q65: EVA glyph segmentation, token and glyph
Needleman-Wunsch. Pre-registered parameters are constants here.
"""
COMPOSITES = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']


def eva_glyphs(tok):
    """Greedy longest-match EVA segmentation."""
    out, i = [], 0
    while i < len(tok):
        for c in COMPOSITES:
            if tok.startswith(c, i):
                out.append(c)
                i += len(c)
                break
        else:
            out.append(tok[i])
            i += 1
    return out


def lev(a, b):
    """Levenshtein distance between strings (or lists)."""
    n, m = len(a), len(b)
    if n == 0:
        return m
    if m == 0:
        return n
    prev = list(range(m + 1))
    for i in range(1, n + 1):
        cur = [i] + [0] * m
        for j in range(1, m + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1,
                         prev[j - 1] + (0 if a[i - 1] == b[j - 1] else 1))
        prev = cur
    return prev[m]


def token_sim(a, b):
    if a == b:
        return 1.0
    m = max(len(a), len(b))
    return max(0.0, 1.0 - lev(a, b) / m)


def nw_tokens(a, b, gap=-0.4):
    """Align two token lists. Returns list of ('M'|'D'|'I', ia, ib).

    M = aligned pair (possibly unequal), D = a-only gap, I = b-only gap.
    """
    n, m = len(a), len(b)
    S = [[0.0] * (m + 1) for _ in range(n + 1)]
    P = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = i * gap
        P[i][0] = 'D'
    for j in range(1, m + 1):
        S[0][j] = j * gap
        P[0][j] = 'I'
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sc = 1.0 if a[i - 1] == b[j - 1] else 0.5 * token_sim(a[i - 1], b[j - 1])
            diag = S[i - 1][j - 1] + sc
            up = S[i - 1][j] + gap
            left = S[i][j - 1] + gap
            best = max(diag, up, left)
            if diag == best:
                S[i][j], P[i][j] = diag, 'M'
            elif up == best:
                S[i][j], P[i][j] = up, 'D'
            else:
                S[i][j], P[i][j] = left, 'I'
    ops, i, j = [], n, m
    while i > 0 or j > 0:
        p = P[i][j]
        if p == 'M':
            ops.append(('M', i - 1, j - 1)); i -= 1; j -= 1
        elif p == 'D':
            ops.append(('D', i - 1, None)); i -= 1
        else:
            ops.append(('I', None, j - 1)); j -= 1
    ops.reverse()
    return ops


def nw_glyphs(a, b, match=1, mismatch=-1, gap=-1):
    """Align two glyph lists. Returns list of ('M', g1, g2) (M includes
    substitutions), ('D', g1, None), ('I', None, g2)."""
    n, m = len(a), len(b)
    S = [[0] * (m + 1) for _ in range(n + 1)]
    P = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = i * gap
        P[i][0] = 'D'
    for j in range(1, m + 1):
        S[0][j] = j * gap
        P[0][j] = 'I'
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sc = match if a[i - 1] == b[j - 1] else mismatch
            diag = S[i - 1][j - 1] + sc
            up = S[i - 1][j] + gap
            left = S[i][j - 1] + gap
            best = max(diag, up, left)
            if diag == best:
                S[i][j], P[i][j] = diag, 'M'
            elif up == best:
                S[i][j], P[i][j] = up, 'D'
            else:
                S[i][j], P[i][j] = left, 'I'
    ops, i, j = [], n, m
    while i > 0 or j > 0:
        p = P[i][j]
        if p == 'M':
            ops.append(('M', a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif p == 'D':
            ops.append(('D', a[i - 1], None)); i -= 1
        else:
            ops.append(('I', None, b[j - 1])); j -= 1
    ops.reverse()
    return ops
