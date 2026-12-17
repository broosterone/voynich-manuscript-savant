#!/usr/bin/env python3
"""M3 position Markov: shared library.

State spaces over line positions, Markov transition estimation, generation,
and the statistics of the M3 pre-registration. Reuses G3/E1 definitions:
greedy EVA glyph split, plug-in MI, within-line permutation, boundary pairs.

No word meaning is used anywhere. Read-only inputs; all outputs stay in this
workstream folder.
"""
from __future__ import annotations

import numpy as np

import vstats

SEED = 20261216

# B6 suffix classes, longest match first (aiin before in, edy before dy).
SUFFIXES = ("edy", "aiin", "dy", "ey", "ol", "ar", "al", "or", "in")


def suffix_class(w: str) -> str:
    for s in SUFFIXES:
        if w.endswith(s):
            return s
    return "other"


# ---------------------------------------------------------------------------
# State spaces
# ---------------------------------------------------------------------------
class StateSpace:
    """Monotone position-state space.

    order: state names from line start to line end (monotone).
    assign(i, n): state name of the word at 0-based index i of a line of n.
    loop: the interior state allowed to repeat (self-loop).
    """

    def __init__(self, name, order, assign, start="F", terminal="L", loop="M"):
        self.name = name
        self.order = list(order)
        self.index = {s: k for k, s in enumerate(self.order)}
        self.K = len(self.order)
        self.assign = assign
        self.start = self.index[start]
        self.terminal = self.index[terminal]
        self.loop = self.index[loop]

    def state_of(self, i, n):
        return self.index[self.assign(i, n)]

    def line_states(self, n):
        return np.array([self.state_of(i, n) for i in range(n)], dtype=np.int64)


def _s3(i, n):
    return "F" if i == 0 else ("L" if i == n - 1 else "M")


def _s5(i, n):
    if i == 0:
        return "F"
    if i == n - 1:
        return "L"
    if i == n - 2:
        return "P"
    if i == 1:
        return "D2"
    return "M"


def _s8(i, n):
    fe = n - 1 - i
    if fe == 0:
        return "L"
    if fe == 1:
        return "P"
    if fe == 2:
        return "Q2"
    fs = min(i, 3)
    return "M" if fs == 3 else str(fs)


SPACES = {
    "S3": StateSpace("S3", ["F", "M", "L"], _s3),
    "S5": StateSpace("S5", ["F", "D2", "M", "P", "L"], _s5),
    "S8": StateSpace("S8", ["0", "1", "2", "M", "Q2", "P", "L"], _s8, start="0"),
}


# ---------------------------------------------------------------------------
# Transition matrices and emissions
# ---------------------------------------------------------------------------
def state_sequences(space: StateSpace, lines_idx):
    """State index per token and per line (list of arrays)."""
    return [space.line_states(len(ln)) for ln in lines_idx]


def transition_counts(space: StateSpace, seqs) -> np.ndarray:
    """Within-line transitions plus L -> F across consecutive lines."""
    K = space.K
    C = np.zeros((K, K), dtype=np.float64)
    for s in seqs:
        for a, b in zip(s[:-1], s[1:]):
            C[a, b] += 1
    for s0 in seqs[:-1]:
        C[space.terminal, space.start] += 1
    return C


def transition_matrix(space: StateSpace, lines_idx, sticky: bool = False) -> np.ndarray:
    C = transition_counts(space, state_sequences(space, lines_idx))
    T = np.zeros_like(C)
    for s in range(space.K):
        row = C[s]
        if row.sum() == 0:
            # only possible for a state never visited; leave as is
            continue
        T[s] = row / row.sum()
    if sticky:
        m, p, l = space.loop, space.index.get("P"), space.terminal
        rest = T[m].copy()
        rest[m] = 0.0
        rs = rest.sum()
        T[m] = 0.0
        T[m, m] = 0.98
        if rs > 0:
            T[m] += (1.0 - 0.98) * rest / rs
        else:  # no escape mass observed: fall back to terminal
            T[m, l] = 0.02
    return T


def emission_matrices(space: StateSpace, lines_idx, V: int) -> np.ndarray:
    """P(word | state), rows states, columns word types (dense, V x K)."""
    E = np.zeros((space.K, V), dtype=np.float64)
    for ln, st in zip(lines_idx, state_sequences(space, lines_idx)):
        np.add.at(E, (st, ln), 1.0)
    for s in range(space.K):
        if E[s].sum() > 0:
            E[s] /= E[s].sum()
    return E


def cdf_rows(P: np.ndarray) -> np.ndarray:
    C = np.cumsum(P, axis=1)
    C[:, -1] = 1.0
    return C


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------
def generate_state_lines(space: StateSpace, T: np.ndarray, n_lines: int, rng):
    """Run the monotone chain from the start state until the terminal state."""
    cdf = np.cumsum(T, axis=1)
    cdf[:, -1] = 1.0
    seqs = [[] for _ in range(n_lines)]
    state = np.full(n_lines, space.start, dtype=np.int64)
    active = np.ones(n_lines, dtype=bool)
    while active.any():
        idx = np.nonzero(active)[0]
        st = state[idx]
        for j, li in enumerate(idx):
            seqs[li].append(int(st[j]))
        done = st == space.terminal
        active[idx[done]] = False
        idx2 = idx[~done]
        if idx2.size == 0:
            continue
        st2 = state[idx2]
        u = rng.random(idx2.size)
        nxt = np.empty(idx2.size, dtype=np.int64)
        for s in np.unique(st2):
            m = st2 == s
            nxt[m] = np.searchsorted(cdf[s], u[m])
        state[idx2] = nxt
    return [np.array(s, dtype=np.int64) for s in seqs]


def sample_words(state_seq: np.ndarray, E_cdf: np.ndarray, rng) -> np.ndarray:
    """Draw one word type per state, from that state's emission distribution."""
    u = rng.random(len(state_seq))
    out = np.empty(len(state_seq), dtype=np.int64)
    for s in np.unique(state_seq):
        m = state_seq == s
        out[m] = np.searchsorted(E_cdf[s], u[m])
    return out


def fixed_state_lines(space: StateSpace, lines_idx):
    """Deterministic position states for the corpus' own line lengths."""
    return [space.line_states(len(ln)) for ln in lines_idx]


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------
def nmi(a: np.ndarray, b: np.ndarray, ka: int, kb: int) -> float:
    """I(a;b)/H(a), plug-in, bits."""
    n = len(a)
    if n == 0:
        return float("nan")
    joint = np.bincount(a * kb + b, minlength=ka * kb).reshape(ka, kb).astype(np.float64)
    joint /= n
    pa = joint.sum(axis=1)
    pb = joint.sum(axis=0)
    outer = np.outer(pa, pb)
    mask = joint > 0
    mi = float(np.sum(joint[mask] * np.log2(joint[mask] / outer[mask])))
    ha = vstats.entropy(pa * n)
    return mi / ha if ha > 0 else float("nan")


def jsd_bits(p: np.ndarray, q: np.ndarray) -> float:
    m = 0.5 * (p + q)
    def kl(x, y):
        mask = x > 0
        return float(np.sum(x[mask] * np.log2(x[mask] / y[mask])))
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


class Stats:
    """Statistics of a token stream with line structure, over a fixed vocabulary."""

    def __init__(self, types, lines_idx, vocab_words, glyphs):
        self.types = types
        self.lines_idx = [np.asarray(ln, dtype=np.int64) for ln in lines_idx]
        self.flat = np.concatenate(self.lines_idx) if self.lines_idx else np.zeros(0, np.int64)
        self.V = len(vocab_words)

        # glyph codes for word types (shared vocabulary for first/last)
        gv = {}
        self.first = np.empty(self.V, dtype=np.int64)
        self.last = np.empty(self.V, dtype=np.int64)
        for t, gs in enumerate(glyphs):
            self.first[t] = gv.setdefault(gs[0], len(gv))
            self.last[t] = gv.setdefault(gs[-1], len(gv))
        self.k = len(gv)

        # suffix classes
        self.suf_index = {s: j for j, s in enumerate(SUFFIXES + ("other",))}
        self.suf_of_type = np.array([self.suf_index[suffix_class(w)] for w in vocab_words],
                                    dtype=np.int64)

        # position classes
        pos3, pos5 = [], []
        for ln in self.lines_idx:
            n = len(ln)
            for i in range(n):
                pos3.append(0 if i == 0 else (2 if i == n - 1 else 1))
                pos5.append(SPACES["S5"].index[_s5(i, n)])
        self.pos3 = np.array(pos3, dtype=np.int64)
        self.pos5 = np.array(pos5, dtype=np.int64)

        self.pi, self.pj, self.groups = vstats.boundary_pairs(self.lines_idx)
        self.bpi, self.bpj = vstats.break_pairs(self.lines_idx)

    # -- boundary dependency ------------------------------------------------
    def sdep(self, n_perm, rng):
        a = self.last[self.types[self.pi]]
        b = self.first[self.types[self.pj]]
        return vstats.delta_mi(a, b, self.k, n_perm, rng, groups=self.groups)

    def break_mi(self, n_perm, rng):
        a = self.last[self.types[self.bpi]]
        b = self.first[self.types[self.bpj]]
        return vstats.delta_mi(a, b, self.k, n_perm, rng)

    # -- position grammar ---------------------------------------------------
    def suffix_tokens(self):
        return self.suf_of_type[self.types]

    def position_nmi(self):
        s = self.suffix_tokens()
        return {"NMI3": nmi(s, self.pos3, len(self.suf_index), 3),
                "NMI5": nmi(s, self.pos5, len(self.suf_index), 5)}

    def line_final_register(self):
        s = self.suffix_tokens()
        m = (self.pos3 == 1) | (self.pos3 == 2)  # middle or last
        sel = m
        pos = (self.pos3[sel] == 2).astype(np.int64)  # 1 = last, 0 = middle
        ss = s[sel]
        # suffix MI, 10 x 2
        n = len(ss)
        joint = np.bincount(ss * 2 + pos, minlength=20).reshape(10, 2).astype(np.float64) / n
        pa = joint.sum(axis=1)
        pb = joint.sum(axis=0)
        mask = joint > 0
        lr_mi = float(np.sum(joint[mask] * np.log2(joint[mask] / np.outer(pa, pb)[mask])))
        # word JSD last vs middle
        t = self.types
        cl = np.bincount(t[self.pos3 == 2], minlength=self.V).astype(np.float64)
        cm = np.bincount(t[self.pos3 == 1], minlength=self.V).astype(np.float64)
        p = cl / cl.sum() if cl.sum() else cl
        q = cm / cm.sum() if cm.sum() else cm
        return {"LR_MI": lr_mi, "LR_JSD": jsd_bits(p, q)}
