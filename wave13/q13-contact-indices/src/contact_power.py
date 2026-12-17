#!/usr/bin/env python3
"""P3: how good must contact-mark recovery be before the 8 discriminating contacts decide?

Model fixed in ../../PRE-REGISTRATION.md. Sequential ('singulion') orders of the five
quire-13 sheets: sheet f = {f, 159-f}, f in 75..79. An order gives 9 openings:
5 invariant conjugate openings + 4 variable between-sheet openings out of 20 directed pairs.
Detector: sensitivity q on true contacts, false-positive rate p per variable pair.
Decision: maximum likelihood over the 120 orders with known (q, p).
Output: data/p3_power.json (+ printed table).
"""
import itertools, json, os
import numpy as np

F = [75, 76, 77, 78, 79]
ORDERS = list(itertools.permutations(F))  # 120
PAIRS = [(a, b) for a in F for b in F if a != b]  # directed between-sheet (second-leaf verso -> next first-leaf recto)
PIDX = {f"{a}-{b}": i for i, (a, b) in enumerate(PAIRS)}
E = np.array([[PIDX[f"{o[k]}-{o[k+1]}"] for k in range(4)] for o in ORDERS])  # 120 x 4

T14 = (77, 78, 75, 76, 79)
T15 = (76, 77, 79, 75, 78)
I14, I15 = ORDERS.index(T14), ORDERS.index(T15)

QS = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
PS = [0.0, 0.005, 0.01, 0.02, 0.05, 0.1]
RUNS = 20000
SEED = 20261216


def likelihood_weights(D, q, p):
    """D: runs x 20 bool detections -> weights runs x 20 (score contribution if pair is an edge)."""
    q1 = q if q < 1 else 1 - 1e-9  # q=1 is a limiting case, not a division by zero
    p1 = p if p > 0 else 1e-12     # p=0: no false positives are ever drawn
    return np.where(D, np.log(q1 / p1), np.log((1 - q1) / (1 - p1)))


def run_cell(rng, q, p):
    # truth uniform over the 120 orders (P(correct) is the same for all truths by symmetry)
    truth = rng.integers(0, 120, RUNS)
    edge_mask = np.zeros((RUNS, 20), bool)
    edge_mask[np.arange(RUNS)[:, None], E[truth]] = True
    U = rng.random((RUNS, 20))
    D = U < np.where(edge_mask, q, p)
    W = likelihood_weights(D, q, p)
    scores = W[:, E].sum(axis=2)  # runs x 120
    mx = scores.max(axis=1, keepdims=True)
    is_max = scores == mx
    tie = is_max.sum(axis=1)
    hit = is_max[np.arange(RUNS), truth]
    p_unique = float(np.mean(hit & (tie == 1)))
    p_random = float(np.mean(hit / tie))
    p_in_set = float(np.mean(hit))
    # pairwise Table 14 vs 15: detections drawn with the stated truth fixed
    i14 = [PIDX[f"{T14[k]}-{T14[k+1]}"] for k in range(4)]
    i15 = [PIDX[f"{T15[k]}-{T15[k+1]}"] for k in range(4)]

    def pair_prob(truth_idx, other_idx):
        em = np.zeros((RUNS, 20), bool)
        em[:, truth_idx] = True
        U2 = rng.random((RUNS, 20))
        D2 = U2 < np.where(em, q, p)
        W2 = likelihood_weights(D2, q, p)
        st = W2[:, truth_idx].sum(1)
        so = W2[:, other_idx].sum(1)
        return float(np.mean(so > st)), float(np.mean(so == st))
    p15_given_14, tie_14 = pair_prob(i14, i15)
    p14_given_15, tie_15 = pair_prob(i15, i14)
    return {"q": q, "p": p, "p_unique": p_unique, "p_random_tiebreak": p_random,
            "p_in_argmax": p_in_set, "p_T15_given_T14": p15_given_14, "tie_T14_T15": tie_14,
            "p_T14_given_T15": p14_given_15}


def main():
    assert len(set(E.flatten().tolist())) == 20
    counts = np.bincount(E.flatten(), minlength=20)
    assert set(counts.tolist()) == {24}, counts  # each variable pair is an opening in 24 of 120 orders
    rng = np.random.default_rng(SEED)
    rows = [run_cell(rng, q, p) for q in QS for p in PS]
    # smallest q at p=0.01 with P(unique correct) >= 0.95
    cand = [r["q"] for r in rows if r["p"] == 0.01 and r["p_unique"] >= 0.95]
    out = {"orders": 120, "pairs": 20, "runs": RUNS, "seed": SEED, "rows": rows,
           "min_q_for_95_at_p001": min(cand) if cand else None}
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    with open(os.path.join(d, "p3_power.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("q     p      Pun     Prand   Pin     P(15|14) P(14|15)")
    for r in rows:
        print(f"{r['q']:.1f}  {r['p']:.3f}  {r['p_unique']:.3f}  {r['p_random_tiebreak']:.3f}  {r['p_in_argmax']:.3f}  {r['p_T15_given_T14']:.3f}   {r['p_T14_given_T15']:.3f}")
    print("min q for P(unique)>=0.95 at p=0.01:", out["min_q_for_95_at_p001"])


if __name__ == "__main__":
    main()
