#!/usr/bin/env python3
"""Minimal super-unicity check for finite cipher models.

A *cipher model* is a finite-state transducer over (plaintext, ciphertext):
each transition consumes at most one plaintext symbol and emits a finite
ciphertext string (possibly empty).  The model induces a relation
R subseteq P* x C*.

Definitions
-----------
L-super-unic: the model is L-super-unic iff no two *distinct* plaintexts
p1 != p2 with |p1|, |p2| <= L share a ciphertext, i.e. R(p1) cap R(p2) = {}.
This is unique decipherability restricted to plaintext length <= L
(the transducer/uniqueness criterion).  If a witness exists at length L it
extends to every larger L by appending a common plaintext suffix to both
sides, so the property is monotone decreasing in L: a check at L_max can
certify L_max-super-unicity but never global unique decipherability.

Ciphertext-level variant: for a given ciphertext c, count the distinct
plaintexts p with |p| <= L and (p, c) in R.  The ciphertext is uniquely
decodable (up to L) iff that count is 1.

Algorithm
---------
witness(): BFS over the product of the transducer with itself,
synchronised on the emitted ciphertext.  A product state is
(q1, q2, pending, side, s1, s2):
  - q1, q2: current states of the two paths,
  - pending: ciphertext symbols emitted by the *ahead* side but not yet
    matched by the other side,
  - side: which side is ahead (0 = synchronised),
  - s1, s2: the plaintext strings consumed so far (kept exactly, because
    two strings that differ now can become equal after further appends).
Acceptance: both paths in final states, pending empty, s1 != s2.
While pending is non-empty only the behind side moves (a complete normal
form for string matching); in sync, a side may move alone only when its
transition emits nothing.

decodings(): BFS over (state, ciphertext position, buffer, plaintext) in
the decryption direction, collecting distinct plaintexts.
"""

from __future__ import annotations

from collections import deque


class Transducer:
    """Finite-state transducer, plaintext -> ciphertext direction."""

    def __init__(self) -> None:
        self.trans: list[tuple[int, str | None, tuple[str, ...], int]] = []
        self.finals: set[int] = set()
        self.start: int = 0
        self.n_states: int = 0

    def state(self) -> int:
        q = self.n_states
        self.n_states += 1
        return q

    def add(self, q: int, a: str | None, b, q2: int) -> None:
        b = tuple(b)
        if a is not None:
            assert isinstance(a, str) and len(a) == 1
        self.trans.append((q, a, b, q2))

    def add_final(self, q: int) -> None:
        self.finals.add(q)

    def edges(self) -> dict[int, list[int]]:
        out: dict[int, list[int]] = {}
        for i, (q, _a, _b, _q2) in enumerate(self.trans):
            out.setdefault(q, []).append(i)
        return out

    def input_alphabet(self) -> list[str]:
        return sorted({a for _q, a, _b, _q2 in self.trans if a is not None})

    def output_alphabet(self) -> list[str]:
        return sorted({s for _q, _a, b, _q2 in self.trans for s in b})


def _extend(a: str | None, s: str) -> str:
    return s if a is None else s + a


def witness(T: Transducer, L_max: int, node_cap: int = 2_000_000,
            pending_cap: int = 32):
    """Find a non-injectivity witness with max plaintext length <= L_max.

    Returns None if none exists (within caps), otherwise a dict with p1, p2
    (distinct plaintexts), ciphertext and length = max(|p1|, |p2|), plus the
    move list.  Returns {"capped": True, ...} if the node cap was hit.
    """
    edges = T.edges()
    start = (T.start, T.start, (), 0, "", "")
    # key -> (parent_key, (i1, i2)); i1/i2 are transition indices or None.
    seen: dict = {start: None}
    queue = deque([start])
    while queue:
        key = queue.popleft()
        q1, q2, pending, side, s1, s2 = key
        if q1 in T.finals and q2 in T.finals and not pending and s1 != s2:
            return _reconstruct(T, key, seen)
        for nxt, move in _successors(T, edges, key, L_max, pending_cap):
            if nxt not in seen:
                seen[nxt] = (key, move)
                if len(seen) > node_cap:
                    return {"capped": True, "visited": len(seen)}
                queue.append(nxt)
    return None


def _successors(T, edges, key, L_max, pending_cap):
    q1, q2, pending, side, s1, s2 = key
    out = []
    if side == 0:
        for i in edges.get(q1, []):
            _q, a1, b1, r1 = T.trans[i]
            n1 = _extend(a1, s1)
            if len(n1) > L_max:
                continue
            for j in edges.get(q2, []):
                _q2, a2, b2, r2 = T.trans[j]
                n2 = _extend(a2, s2)
                if len(n2) > L_max:
                    continue
                if b1 == b2:
                    out.append(((r1, r2, (), 0, n1, n2), (i, j)))
                elif len(b1) < len(b2) and b2[:len(b1)] == b1:
                    np = b2[len(b1):]
                    if len(np) <= pending_cap:
                        out.append(((r1, r2, np, 2, n1, n2), (i, j)))
                elif len(b2) < len(b1) and b1[:len(b2)] == b2:
                    np = b1[len(b2):]
                    if len(np) <= pending_cap:
                        out.append(((r1, r2, np, 1, n1, n2), (i, j)))
        for i in edges.get(q1, []):
            _q, a1, b1, r1 = T.trans[i]
            n1 = _extend(a1, s1)
            if not b1 and len(n1) <= L_max:
                out.append(((r1, q2, (), 0, n1, s2), (i, None)))
        for j in edges.get(q2, []):
            _q, a2, b2, r2 = T.trans[j]
            n2 = _extend(a2, s2)
            if not b2 and len(n2) <= L_max:
                out.append(((q1, r2, (), 0, s1, n2), (None, j)))
    elif side == 1:
        for j in edges.get(q2, []):
            _q, a2, b2, r2 = T.trans[j]
            n2 = _extend(a2, s2)
            if len(n2) > L_max:
                continue
            if not b2:
                out.append(((q1, r2, pending, 1, s1, n2), (None, j)))
            elif pending[:len(b2)] == b2:
                np = pending[len(b2):]
                out.append(((q1, r2, np, 1 if np else 0, s1, n2), (None, j)))
            elif b2[:len(pending)] == pending:
                np = b2[len(pending):]
                if len(np) <= pending_cap:
                    out.append(((q1, r2, np, 2, s1, n2), (None, j)))
    else:
        for i in edges.get(q1, []):
            _q, a1, b1, r1 = T.trans[i]
            n1 = _extend(a1, s1)
            if len(n1) > L_max:
                continue
            if not b1:
                out.append(((r1, q2, pending, 2, n1, s2), (i, None)))
            elif pending[:len(b1)] == b1:
                np = pending[len(b1):]
                out.append(((r1, q2, np, 2 if np else 0, n1, s2), (i, None)))
            elif b1[:len(pending)] == pending:
                np = b1[len(pending):]
                if len(np) <= pending_cap:
                    out.append(((r1, q2, np, 1, n1, s2), (i, None)))
    return out


def _reconstruct(T, key, seen):
    q1, q2, pending, side, s1, s2 = key
    moves = []
    k = key
    while seen[k] is not None:
        parent, move = seen[k]
        moves.append(move)
        k = parent
    moves.reverse()
    cipher = []
    for i, _j in moves:
        if i is not None:
            cipher.extend(T.trans[i][2])
    return {"p1": s1, "p2": s2, "ciphertext": "".join(cipher),
            "length": max(len(s1), len(s2)), "moves": moves}


def min_witness_length(T: Transducer, L_max: int, **kw):
    """Smallest L <= L_max with a witness, or None.  Also returns witnesses."""
    for L in range(1, L_max + 1):
        w = witness(T, L, **kw)
        if isinstance(w, dict) and w.get("capped"):
            return {"capped": True, "at_L": L}
        if w is not None:
            return {"L_star": L, "witness": w}
    return None


def decodings(T: Transducer, ciphertext, L_max: int, cap: int = 1000,
              buffer_cap: int = 64, node_cap: int = 500_000):
    """Distinct plaintexts of length <= L_max consistent with ciphertext.

    Returns (sorted_plaintexts, truncated_flag).  truncated is True if the
    plaintext cap or the node cap was reached first.
    """
    c = tuple(ciphertext)
    edges = T.edges()
    start = (T.start, 0, (), "")
    seen = {start}
    queue = deque([start])
    found: set[str] = set()
    truncated = False
    nodes = 0
    while queue:
        q, pos, buf, p = queue.popleft()
        if q in T.finals and pos == len(c) and not buf:
            found.add(p)
            if len(found) >= cap:
                truncated = True
                break
        for i in edges.get(q, []):
            _q, a, b, r = T.trans[i]
            np_ = p if a is None else p + a
            if len(np_) > L_max:
                continue
            if not buf:
                if not b:
                    nbuf, npos = (), pos
                elif c[pos:pos + len(b)] == b:
                    nbuf, npos = (), pos + len(b)
                else:
                    continue
            else:
                total = buf + b
                if c[pos:].startswith(total):
                    nbuf, npos = (), pos + len(total)
                elif total.startswith(c[pos:]):
                    nbuf, npos = total[len(c[pos:]):], len(c)
                else:
                    continue
            if len(nbuf) > buffer_cap:
                continue
            nxt = (r, npos, nbuf, np_)
            if nxt not in seen:
                seen.add(nxt)
                nodes += 1
                if nodes > node_cap:
                    return sorted(found), True
                queue.append(nxt)
    return sorted(found), truncated


# ---------------------------------------------------------------------------
# Model constructors
# ---------------------------------------------------------------------------

def code_model(codewords: dict[str, list[tuple[str, ...]]],
               nulls=()) -> Transducer:
    """Dictionary code: plaintext symbol -> list of ciphertext strings."""
    T = Transducer()
    q0 = T.state()
    T.start = q0
    T.add_final(q0)
    for letter, words in codewords.items():
        for w in words:
            w = tuple(w)
            if not w:
                T.add(q0, letter, (), q0)
                continue
            q = q0
            for k, sym in enumerate(w):
                nxt = q0 if k == len(w) - 1 else T.state()
                T.add(q, letter if k == 0 else None, (sym,), nxt)
                q = nxt
    for sym in nulls:
        T.add(q0, None, (sym,), q0)
    return T


def homophonic_model(mapping: dict[str, list[str]]) -> Transducer:
    """Single-symbol homophonic substitution: letter -> glyphs."""
    return code_model({k: [(g,) for g in v] for k, v in mapping.items()})


def naibbe_model(rows) -> Transducer:
    """Naibbe verbose homophonic model (all tables), character-level output.

    rows: iterable of (code, glyphs) with code like 'unigram_alpha_a'.
    Ciphertext symbols are EVA characters, so a glyph is a character string.
    """
    T = Transducer()
    q0 = T.state()
    qp = T.state()          # after a prefix glyph, expecting a suffix
    T.start = q0
    T.add_final(q0)
    for code, glyphs in rows:
        state, _table, letter = code.split("_")
        g = tuple(glyphs)
        if state == "unigram":
            T.add(q0, letter, g, q0)
        elif state == "prefix":
            T.add(q0, letter, g, qp)
        elif state == "suffix":
            T.add(qp, letter, g, q0)
        else:
            raise ValueError(code)
    return T
