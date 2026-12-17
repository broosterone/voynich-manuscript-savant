#!/usr/bin/env python3
"""Q37 - frozen-key transfer, tuning inflation, oracle staircase, decoy acceptance.

Known-answer simulation on the C2 Naibbe control:
  source A = dev split, target B = held-out eval split, true glyph segmentation.
Implements the pre-registered design in PRE-REGISTRATION.md.
"""
import csv
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from solver import CharLM, Solver, evaluate, token_accuracy, ALPHABET, A  # noqa: E402

DATA = ROOT / "data"
OUT = DATA / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED_INIT = 20261216
SEED_DECOY = 20261217
KS = [0, 3, 6, 9, 12, 17, 23]
K_DECOY = [0, 6, 12, 17]
N_DECOY = 20


def load_tokens(path):
    return [l.split() for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def load_truth(path):
    return [l.strip() for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def load_glyph_sets():
    rows = list(csv.DictReader(open(DATA / "naibbe_tables.csv", encoding="utf-8-sig")))
    by = defaultdict(lambda: defaultdict(set))
    for r in rows:
        state, table, letter = r["code"].split("_", 2)
        by[letter][state].add(r["glyphs"])
    return by


def true_split(token, letters, by):
    """Recover the glyph split of a token from the tables and its true letters."""
    if len(letters) == 1:
        return [token] if token in by[letters[0]]["unigram"] else None
    if len(letters) == 2:
        L1, L2 = letters
        for i in range(1, len(token)):
            if token[:i] in by[L1]["prefix"] and token[i:] in by[L2]["suffix"]:
                return [token[:i], token[i:]]
    return None


class CorpusSolver(Solver):
    """Solver with a fixed segmentation and a shared vocabulary (no re-segmentation)."""

    def __init__(self, tokens_by_line, lm, seg_tokens, vocab=None, seed=0):
        self.tokens_by_line = tokens_by_line
        self.lm = lm
        self.T = lm.trigram_tensor()
        self.seed = seed
        if vocab is None:
            vocab = {}
            for seq in seg_tokens:
                for a in seq:
                    if a not in vocab:
                        vocab[a] = len(vocab)
        self.vocab = vocab
        self.inv_vocab = {i: a for a, i in vocab.items()}
        self.seg_tokens = seg_tokens


def build_corpus(name, by, vocab=None):
    tokens = load_tokens(DATA / f"{name}_cipher.txt")
    truth = load_truth(DATA / f"{name}_truth.txt")
    truth_tokens = [x for line in json.loads((DATA / f"{name}_truth_tokens.json").read_text())
                    for x in line]
    flat = [t for line in tokens for t in line]
    assert len(flat) == len(truth_tokens)
    seg, pairs, unresolved = [], [], 0
    for tok, letters in zip(flat, truth_tokens):
        sp = true_split(tok, letters, by)
        if sp is None:
            unresolved += 1
            sp = [tok]
        else:
            pairs.extend(zip(sp, letters))
        seg.append(sp)
    if vocab is None:
        vocab = {}
        for seq in seg:
            for a in seq:
                if a not in vocab:
                    vocab[a] = len(vocab)
    else:
        for seq in seg:
            for a in seq:
                if a not in vocab:
                    vocab[a] = len(vocab)
    return dict(name=name, tokens=tokens, truth=truth, truth_tokens=truth_tokens,
                seg=seg, pairs=pairs, unresolved=unresolved, vocab=vocab)


def glyph_letters(pairs):
    d = defaultdict(set)
    for a, L in pairs:
        d[a].add(L)
    return d


def em_run(solver, q, rounds=8, alpha=0.2, clamp=None):
    for _ in range(rounds):
        q, decoded, tok_letters = solver.em_round(q, alpha)
        if clamp:
            for a, L in clamp.items():
                p = np.zeros(A)
                p[ALPHABET.index(L)] = 1.0
                q[a] = p
    return q, decoded, tok_letters


def extend_q(solver, q):
    """Give unseen atoms a uniform distribution (no information from B)."""
    n_new = 0
    for a in solver.vocab:
        if a not in q:
            q[a] = np.full(A, 1.0 / A)
            n_new += 1
    return q, n_new


def best_of_restarts(solver, restarts, rounds, clamp, seed):
    rng = random.Random(seed)
    best = None
    for r in range(restarts):
        q = solver.init_q_freq() if r == 0 else solver.init_q_random(rng, 1.0)
        q, decoded, _tl = em_run(solver, q, rounds, clamp=clamp)
        text = "".join(ALPHABET[l] for line in decoded for l in line)
        sc = solver.lm.score(text)
        if best is None or sc > best[0]:
            best = (sc, q)
    return best


def metrics(solver, q, corpus):
    _, decoded, tok_letters = solver.em_round(q, 0.2)   # decode with q, ignore the update
    ev = evaluate(decoded, corpus["truth"])
    ev["token_accuracy"] = token_accuracy(tok_letters, corpus["truth_tokens"])
    text = "".join(ALPHABET[l] for line in decoded for l in line)
    ev["lm_score_per_letter"] = solver.lm.score(text) / len(text)
    ev["decoded_text"] = text
    return ev


def onehot_argmax(q):
    return {a: ALPHABET[int(np.argmax(p))] for a, p in q.items()}


def q_from_key(solver, key):
    q = {}
    for a in solver.vocab:
        L = key.get(a)
        if L is None:
            q[a] = np.full(A, 1.0 / A)
        else:
            p = np.zeros(A)
            p[ALPHABET.index(L)] = 1.0
            q[a] = p
    return q


def main():
    t0 = time.time()
    by = load_glyph_sets()
    lm = CharLM(order=5)
    lm.train(Path(DATA / "latin_lm.txt").read_text(encoding="utf-8").splitlines())

    dev = build_corpus("dev", by)
    ev = build_corpus("eval", by, vocab=dev["vocab"])
    sdev = CorpusSolver(dev["tokens"], lm, dev["seg"])
    sev = CorpusSolver(ev["tokens"], lm, ev["seg"], vocab=dev["vocab"])

    results = {
        "meta": {
            "dev_unresolved_tokens": dev["unresolved"], "dev_tokens": len(dev["seg"]),
            "eval_unresolved_tokens": ev["unresolved"], "eval_tokens": len(ev["seg"]),
            "dev_atoms": len(dev["vocab"]), "eval_atoms": len(ev["vocab"]),
            "seed_init": SEED_INIT, "seed_decoy": SEED_DECOY,
        }
    }
    gl = glyph_letters(dev["pairs"])
    results["meta"]["dev_glyphs_multi_letter"] = sum(1 for v in gl.values() if len(v) > 1)

    # ---------------- T1: frozen transfer A -> B ----------------
    sc1, q1 = best_of_restarts(sdev, 2, 8, None, SEED_INIT)
    q1, n_new = extend_q(sev, q1)
    m1 = metrics(sev, q1, ev)
    results["T1_frozen"] = {"dev_lm_score": sc1, "unseen_eval_atoms": n_new,
                            "char_accuracy": m1["char_accuracy"],
                            "token_accuracy": m1["token_accuracy"],
                            "lm_score_per_letter": m1["lm_score_per_letter"]}
    del m1["decoded_text"]

    # ---------------- T2: tuned on B ----------------
    sc2, q2 = best_of_restarts(sev, 2, 8, None, SEED_INIT)
    m2 = metrics(sev, q2, ev)
    results["T2_tuned"] = {"eval_lm_score": sc2,
                           "char_accuracy": m2["char_accuracy"],
                           "token_accuracy": m2["token_accuracy"],
                           "lm_score_per_letter": m2["lm_score_per_letter"]}
    results["T2_tuned"]["delta_char_vs_frozen"] = m2["char_accuracy"] - results["T1_frozen"]["char_accuracy"]
    del m2["decoded_text"]

    # ---------------- T3: oracle staircase ----------------
    effective = sorted({L for L in "".join(ev["truth_tokens"])})
    known_order = sorted(effective, key=lambda c: (-lm.uni.get(c, 0), c))
    results["meta"]["effective_alphabet"] = "".join(effective)
    results["meta"]["known_letter_order"] = known_order
    staircase = {}
    q_by_k = {}
    for k in KS:
        known = set(known_order[:k])
        clamp = {a: next(iter(ls)) for a, ls in gl.items()
                 if len(ls) == 1 and next(iter(ls)) in known}
        q = sdev.init_q_freq()
        q, _, _ = em_run(sdev, q, 8, clamp=clamp)
        q, _ = extend_q(sev, q)
        m = metrics(sev, q, ev)
        staircase[str(k)] = {"known_letters": sorted(known), "clamped_atoms": len(clamp),
                             "char_accuracy": m["char_accuracy"],
                             "token_accuracy": m["token_accuracy"],
                             "lm_score_per_letter": m["lm_score_per_letter"]}
        q_by_k[k] = q
    results["T3_staircase"] = staircase

    # ---------------- T4: decoy acceptance ----------------
    acceptance = {}
    for k in K_DECOY:
        q = q_by_k[k]
        cand = onehot_argmax(q)
        clamp_atoms = set()
        if k > 0:
            known = set(known_order[:k])
            clamp_atoms = {a for a, ls in gl.items() if len(ls) == 1 and next(iter(ls)) in known}
        unm = sorted(a for a in cand if a not in clamp_atoms)
        labels = [cand[a] for a in unm]
        rng = random.Random(SEED_DECOY)
        keys = [dict(cand)]
        for _ in range(N_DECOY):
            perm = labels[:]
            rng.shuffle(perm)
            d = dict(cand)
            for a, L in zip(unm, perm):
                d[a] = L
            keys.append(d)
        scores = []
        for key in keys:
            qk = q_from_key(sev, key)
            _, decoded, _tl = sev.em_round(qk, 0.2)
            text = "".join(ALPHABET[l] for line in decoded for l in line)
            scores.append(sev.lm.score(text) / len(text))
        cand_score = scores[0]
        best_decoy = max(scores[1:])
        rank = 1 + sum(1 for s in scores[1:] if s > cand_score)
        acceptance[str(k)] = {"candidate_npl": cand_score,
                              "best_decoy_npl": best_decoy,
                              "margin": cand_score - best_decoy,
                              "rank": rank,
                              "valid": bool(rank == 1 and cand_score - best_decoy >= 0.05)}
    results["T4_acceptance"] = acceptance

    results["meta"]["runtime_seconds"] = time.time() - t0
    (OUT / "experiments.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
