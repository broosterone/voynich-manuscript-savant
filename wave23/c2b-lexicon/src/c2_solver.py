#!/usr/bin/env python3
"""Unsupervised segmentation + substitution solver for Voynich-style ciphers.

Model
-----
A ciphertext token is a string over a small glyph alphabet, produced by
concatenating *atoms*; every atom encodes exactly one Latin letter (several
atoms may encode the same letter: homophony).  Nothing is known about the
atom inventory or the mapping.

Pipeline
--------
1. Atom discovery: byte-pair encoding (BPE) over the ciphertext, one token at
   a time, so atoms never cross token boundaries.
2. Letter mapping: hard EM.  Each atom a carries a distribution q[a] over
   26 letters.  Every EM round Viterbi-decodes each line (trigram character
   LM over the concatenated letters) and re-estimates q from the chosen
   letters.
3. Re-segmentation: with q fixed, re-segment every token (beam DP) to
   maximise LM score + atom prior; then repeat step 2.
Restarts with different initialisations are ranked by the full 5-gram LM
score of the decoded training text; the best restart is kept.

Everything is trained on the ciphertext only; --truth is used solely to
report accuracy metrics.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ALPHABET = list("abcdefghijklmnopqrstuvwxyz")
BOUND = "$"
SYMS = ALPHABET + [BOUND]          # 27 symbols: letters + boundary
A = len(ALPHABET)                  # 26
S = len(SYMS)                     # 27

NEG = -1e18


# --------------------------------------------------------------------------
# Character n-gram language model (Witten-Bell interpolation)
# --------------------------------------------------------------------------
class CharLM:
    def __init__(self, order=5):
        self.order = order
        self.counts = defaultdict(Counter)   # context tuple -> Counter(next)
        self.totals = defaultdict(int)
        self.types = defaultdict(int)
        self.uni = Counter()
        self.uni_total = 0

    def train(self, lines):
        for line in lines:
            letters = [c for c in line.lower() if "a" <= c <= "z"]
            seq = [BOUND] * (self.order - 1) + letters
            for i in range(self.order - 1, len(seq)):
                ctx = tuple(seq[i - self.order + 1:i])
                ch = seq[i]
                self.counts[ctx][ch] += 1
                self.totals[ctx] += 1
                self.uni[ch] += 1
                self.uni_total += 1
        for ctx, c in self.counts.items():
            self.types[ctx] = len(c)

    def prob(self, ch, ctx):
        """P(ch | ctx) with Witten-Bell backoff; ctx is a tuple (oldest first)."""
        if not ctx:
            # unigram with a small uniform floor
            return (self.uni.get(ch, 0) + 0.01) / (self.uni_total + 0.01 * A)
        c = self.counts.get(ctx)
        if not c:
            return self.prob(ch, ctx[1:])
        n = self.totals[ctx]
        t = self.types[ctx]
        return (c.get(ch, 0) + t * self.prob(ch, ctx[1:])) / (n + t)

    def logp(self, ch, ctx):
        return math.log(self.prob(ch, ctx))

    def score(self, letters):
        """Full-order log score of a letter string."""
        seq = [BOUND] * (self.order - 1) + list(letters)
        total = 0.0
        for i in range(self.order - 1, len(seq)):
            total += self.logp(seq[i], tuple(seq[i - self.order + 1:i]))
        return total

    def trigram_tensor(self):
        """T[x, y, l] = log P(l | (x, y)) for all 27x27x27 symbol triples."""
        T = np.full((S, S, A), NEG, dtype=np.float64)
        for x in range(S):
            for y in range(S):
                ctx = (SYMS[x], SYMS[y])
                for l in range(A):
                    T[x, y, l] = self.logp(ALPHABET[l], ctx)
        return T

    def bigram_matrix(self):
        """B[y, l] = log P(l | y)."""
        B = np.full((S, A), NEG, dtype=np.float64)
        for y in range(S):
            for l in range(A):
                B[y, l] = self.logp(ALPHABET[l], (SYMS[y],))
        return B


# --------------------------------------------------------------------------
# BPE atom discovery (per token, atoms never cross token boundaries)
# --------------------------------------------------------------------------
def bpe(tokens, n_merges, verbose=False):
    seqs = [list(t) for t in tokens]
    merges = []
    for m in range(n_merges):
        pairs = Counter()
        for seq in seqs:
            for a, b in zip(seq, seq[1:]):
                pairs[(a, b)] += 1
        if not pairs:
            break
        best, cnt = max(pairs.items(), key=lambda kv: (kv[1], kv[0]))
        if cnt < 2:
            break
        merges.append(best)
        new = best[0] + best[1]
        out_seqs = []
        for seq in seqs:
            out = []
            i = 0
            while i < len(seq):
                if i + 1 < len(seq) and seq[i] == best[0] and seq[i + 1] == best[1]:
                    out.append(new)
                    i += 2
                else:
                    out.append(seq[i])
                    i += 1
            out_seqs.append(out)
        seqs = out_seqs
        if verbose and (m + 1) % 50 == 0:
            print(f"  bpe merge {m + 1}: {best} -> {new} (count {cnt})", flush=True)
    return merges, seqs


# --------------------------------------------------------------------------
# Viterbi decode of an atom sequence with a trigram LM and q distributions
# --------------------------------------------------------------------------
def viterbi_line(atom_ids, q_log, T):
    """Return list of letters (one per atom) maximising the trigram score.

    State after atom i: (u, v) = (letters[i-1], letters[i]); u may be the
    boundary symbol for i = 0.  q_log: atom_id -> log q(letter | atom);
    T: (S, S, A) trigram log-probabilities.
    """
    start = SYMS.index(BOUND)
    n = len(atom_ids)
    if n == 0:
        return []
    # first atom: state ('$', l)
    Sarr = np.full((S, A), NEG)
    Sarr[start, :] = T[start, start, :] + q_log[atom_ids[0]]
    bps = []
    for a in atom_ids[1:]:
        D = Sarr[:, :, None] + T[:, :A, :]    # (x, y, l)
        M = D.max(axis=0)                     # (y, l)
        BP = D.argmax(axis=0)                 # (y, l) -> x
        Sarr = np.full((S, A), NEG)
        Sarr[:A, :] = M + q_log[a][None, :]
        bps.append(BP.astype(np.int16))
    flat = Sarr.reshape(-1)
    best = int(flat.argmax())
    u, v = divmod(best, A)
    letters = [None] * n
    letters[n - 1] = v
    for i in range(n - 1, 0, -1):
        x = int(bps[i - 1][u, v])
        letters[i - 1] = u
        u, v = x, u
    return letters


# --------------------------------------------------------------------------
# Solver
# --------------------------------------------------------------------------
class Solver:
    def __init__(self, tokens_by_line, lm, merges=350, seed=0):
        self.tokens_by_line = tokens_by_line
        self.lm = lm
        self.T = lm.trigram_tensor()
        self.seed = seed
        self.merges = merges
        all_tokens = [t for line in tokens_by_line for t in line]
        self.merges_found, segs = bpe(all_tokens, merges)
        # atom vocabulary from the final segmentation
        vocab = {}
        for seq in segs:
            for a in seq:
                if a not in vocab:
                    vocab[a] = len(vocab)
        # every single character must be a candidate atom (BPE may have
        # merged away all occurrences of some character)
        for tok in all_tokens:
            for ch in tok:
                if ch not in vocab:
                    vocab[ch] = len(vocab)
        self.vocab = vocab
        self.inv_vocab = {i: a for a, i in vocab.items()}
        self.seg_tokens = segs  # flat, aligned with all_tokens

    # ---- helpers -------------------------------------------------
    def atom_freq(self):
        c = Counter()
        for seq in self.seg_tokens:
            for a in seq:
                c[a] += 1
        return c

    def latin_freq(self):
        c = self.lm.uni
        total = sum(c[ch] for ch in ALPHABET)
        return {ch: c[ch] / total for ch in ALPHABET}

    def init_q_freq(self, temperature=0.3):
        """Frequency-rank initialisation: atoms sorted by frequency get
        letters in Latin-frequency order, with a soft distribution."""
        af = self.atom_freq()
        lf = self.latin_freq()
        order = sorted(af, key=lambda a: (-af[a], a))
        letters = sorted(ALPHABET, key=lambda c: (-lf[c], c))
        # cumulative Latin mass -> assign letters proportionally
        cum = []
        acc = 0.0
        for c in letters:
            acc += lf[c]
            cum.append(acc)
        q = {}
        n = len(order)
        for rank, a in enumerate(order):
            target = (rank + 0.5) / n * cum[-1]
            li = next(i for i, v in enumerate(cum) if v >= target)
            p = np.full(A, temperature / A)
            p[li] += 1 - temperature
            q[a] = p / p.sum()
        return q

    def init_q_random(self, rng, temperature=1.0):
        q = {}
        for a in self.vocab:
            u = np.array([max(rng.random(), 1e-12) for _ in range(A)])
            logits = -np.log(-np.log(u)) * temperature
            logits -= logits.max()
            p = np.exp(logits)
            q[a] = p / p.sum()
        return q

    # ---- re-segmentation -----------------------------------------
    def build_atom_prior(self, alpha=0.5):
        c = self.atom_freq()
        total = sum(c.values()) + alpha * len(self.vocab)
        return {a: math.log((c.get(a, 0) + alpha) / total) for a in self.vocab}

    def resegment(self, q, atom_prior, beam=16):
        """Re-segment every token with the current mapping (beam DP).

        State: (u, v) = last two letters; transitions are atoms matching at
        the current position, scored with log prior + trigram LM.
        """
        q_arg = {a: int(np.argmax(p)) for a, p in q.items()}
        Tl = self.T.tolist()          # fast scalar lookups
        start = SYMS.index(BOUND)
        new_segs = []
        for line in self.tokens_by_line:
            for tok in line:
                # candidate atoms at each position
                choices = []
                for i in range(len(tok)):
                    cand = []
                    for L in range(1, min(9, len(tok) - i) + 1):
                        a = tok[i:i + L]
                        if a in self.vocab:
                            cand.append(a)
                    choices.append(cand)
                # beam DP
                states = [dict() for _ in range(len(tok) + 1)]
                states[0][(start, start)] = (0.0, None)
                for i in range(len(tok)):
                    if not states[i]:
                        continue
                    # prune to the beam
                    if len(states[i]) > beam:
                        keep = sorted(states[i].items(), key=lambda kv: -kv[1][0])[:beam]
                        states[i] = dict(keep)
                    for (u, v), (sc, _bp) in states[i].items():
                        for a in choices[i]:
                            l = q_arg[a]
                            ns = (v, l)
                            nsc = sc + Tl[u][v][l] + atom_prior[a]
                            cur = states[i + len(a)].get(ns)
                            if cur is None or nsc > cur[0]:
                                states[i + len(a)][ns] = (nsc, (i, (u, v), a))
                end = states[len(tok)]
                if not end:
                    new_segs.append([tok])
                    continue
                best_state = max(end, key=lambda st: end[st][0])
                # backtrack
                atoms = []
                pos = len(tok)
                st = best_state
                while pos > 0:
                    _sc, bp = states[pos][st]
                    pi, pst, a = bp
                    atoms.append(a)
                    pos, st = pi, pst
                new_segs.append(atoms[::-1])
        assert len(new_segs) == len(self.seg_tokens)
        self.seg_tokens = new_segs

    # ---- EM -------------------------------------------------------
    def em_round(self, q, alpha=0.2, fixed=None):
        q_log = {a: np.log(np.clip(p, 1e-12, None)) for a, p in q.items()}
        counts = defaultdict(lambda: np.zeros(A))
        decoded_lines = []
        token_letters = []          # per-token decoded letters, in corpus order
        idx = 0
        for line in self.tokens_by_line:
            seqs = self.seg_tokens[idx:idx + len(line)]
            idx += len(line)
            atom_ids = [a for seq in seqs for a in seq]
            letters = viterbi_line(atom_ids, q_log, self.T)
            for a, l in zip(atom_ids, letters):
                counts[a][l] += 1
            pos = 0
            for seq in seqs:
                token_letters.append("".join(ALPHABET[l] for l in letters[pos:pos + len(seq)]))
                pos += len(seq)
            decoded_lines.append(letters)
        # M-step
        q_new = {}
        for a in self.vocab:
            c = counts.get(a, np.zeros(A))
            q_new[a] = (c + alpha) / (c.sum() + alpha * A)
        if fixed:
            for a, l in fixed.items():
                q_new[a] = np.zeros(A); q_new[a][l] = 1.0
        return q_new, decoded_lines, token_letters

    def run(self, restarts=6, rounds=8, alpha=0.2, reseg_rounds=2, fixed=None):
        """Fixed-budget search: restarts x (reseg_rounds+1) EM phases x rounds,
        plus one re-segmentation between phases."""
        rng = random.Random(self.seed)
        results = []
        for r in range(restarts):
            if r == 0:
                q = self.init_q_freq()
            else:
                q = self.init_q_random(rng, temperature=1.0)
            for phase in range(reseg_rounds + 1):
                for _ in range(rounds):
                    q, decoded, token_letters = self.em_round(q, alpha, fixed)
                if phase < reseg_rounds:
                    self.resegment(q, self.build_atom_prior())
            text = "".join(ALPHABET[l] for line in decoded for l in line)
            score = self.lm.score(text)
            results.append((score, r, q, decoded, token_letters))
        results.sort(key=lambda x: -x[0])
        best = results[0]
        return {"score": best[0], "restart": best[1], "q": best[2],
                "decoded": best[3], "token_letters": best[4],
                "all_scores": [r[0] for r in results]}


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------
def levenshtein_counts(a, b):
    """Return (matches, substitutions, insertions, deletions) under an
    optimal alignment of strings a (decoded) and b (truth)."""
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


def evaluate(decoded_lines, truth_lines, truth_tokens=None):
    """decoded_lines: list of letter-index lists; truth_lines: list of strings."""
    total_truth = total_match = total_sub = total_ins = total_del = 0
    token_ok = token_n = 0
    for dec, truth in zip(decoded_lines, truth_lines):
        dec_s = "".join(ALPHABET[l] for l in dec)
        m, s, i, d = levenshtein_counts(dec_s, truth)
        total_match += m
        total_sub += s
        total_ins += i
        total_del += d
        total_truth += len(truth)
    char_acc = total_match / max(1, total_truth)
    out = {
        "char_accuracy": char_acc,
        "substitutions": total_sub,
        "insertions": total_ins,
        "deletions": total_del,
        "truth_letters": total_truth,
        "matched": total_match,
    }
    return out


def token_accuracy(token_letters, truth_tokens):
    """Exact-match accuracy of the 1-2 letter plaintext of every token."""
    ok = n = 0
    for dec, truth in zip(token_letters, truth_tokens):
        ok += int(dec == truth)
        n += 1
    return ok / max(1, n)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def load_tokens(path):
    return [line.split() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load_truth(path):
    return [line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", required=True)
    ap.add_argument("--lm-text", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--truth", default=None)
    ap.add_argument("--truth-tokens", default=None)
    ap.add_argument("--merges", type=int, default=350)
    ap.add_argument("--restarts", type=int, default=6)
    ap.add_argument("--rounds", type=int, default=12)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    lm = CharLM(order=5)
    lm.train(Path(args.lm_text).read_text(encoding="utf-8").splitlines())
    tokens_by_line = load_tokens(args.cipher)
    solver = Solver(tokens_by_line, lm, merges=args.merges, seed=args.seed)
    print(f"atoms: {len(solver.vocab)}", flush=True)
    result = solver.run(restarts=args.restarts, rounds=args.rounds)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "decoded.txt").write_text(
        "\n".join("".join(ALPHABET[l] for l in line) for line in result["decoded"]) + "\n",
        encoding="utf-8")
    metrics = {"lm_score": result["score"], "restart": result["restart"],
               "restart_scores": result["all_scores"], "atoms": len(solver.vocab)}
    if args.truth:
        truth = load_truth(args.truth)
        metrics.update(evaluate(result["decoded"], truth))
        if args.truth_tokens:
            tt = json.loads(Path(args.truth_tokens).read_text())
            tt = [x for line in tt for x in line]
            metrics["token_accuracy"] = token_accuracy(result["token_letters"], tt)
    print(json.dumps(metrics, indent=2))
    (outdir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
