"""Ciphertext handling: loading, BPE atom discovery, token structures.

BPE is copied from wave2/c2-solver/src/solver.py so the atom inventory is
exactly the C2 one for the same settings.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


def load_tokens(path):
    return [line.split() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load_truth(path):
    return [line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load_truth_tokens(path):
    tt = json.loads(Path(path).read_text())
    return [x for line in tt for x in line]


def bpe(tokens, n_merges, verbose=False):
    """Byte-pair encoding per token; atoms never cross token boundaries."""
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
    return merges, seqs


class Corpus:
    """A ciphertext corpus with a fixed BPE segmentation.

    Attributes
    ----------
    tokens_by_line : list[list[str]]   ciphertext tokens
    seg : list[list[str]]              atoms of every token (flat, corpus order)
    vocab : dict[str, int]             atom -> id
    inv_vocab : dict[int, str]
    """

    def __init__(self, tokens_by_line, merges):
        self.tokens_by_line = tokens_by_line
        all_tokens = [t for line in tokens_by_line for t in line]
        self.merges_found, segs = bpe(all_tokens, merges)
        vocab = {}
        for seq in segs:
            for a in seq:
                if a not in vocab:
                    vocab[a] = len(vocab)
        for tok in all_tokens:
            for ch in tok:
                if ch not in vocab:
                    vocab[ch] = len(vocab)
        self.vocab = vocab
        self.inv_vocab = {i: a for a, i in vocab.items()}
        self.seg = segs
        self.n_tokens = len(segs)

    def token_atom_ids(self):
        """Atom id sequence of every token."""
        return [[self.vocab[a] for a in seq] for seq in self.seg]

    def letter_stream(self, key):
        """Concatenated decoded letters (int ids) of the whole corpus, plus
        the atom id at every position."""
        letters = []
        owner = []
        for seq in self.seg:
            for a in seq:
                aid = self.vocab[a]
                letters.append(int(key[aid]))
                owner.append(aid)
        import numpy as np
        return np.asarray(letters, dtype=np.int32), np.asarray(owner, dtype=np.int32)
