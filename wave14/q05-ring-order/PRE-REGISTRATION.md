# Q05 pre-registration: can a second-order rule orient ring text and reject oriented decoys?

Written 2026-12-16, before implementing or running any new rule. The S159
results (32/41, 38/41, 36/41 orientation wins; fabricated decoy 1000/1000;
pair-preserving bounds of at least millions of orders) were already known when
this was written, as were the ring scope and the f70v1.12 exchange. No score of
any rule defined below has been computed yet.

## Question and source

Q05 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`docs/PISTES.md` (after studies 158-160) and
`research/2026-12-15-le-debut-du-cercle/RAPPORT.md` (S159): after the
fabricated-sequence and f70v1.12 exchange controls, can any new rule
discriminate competing readings on independent information and reject decoys
built with the same connections?

Operational reading: a rule is **first-order** when its score on a ring depends
only on the multiset of adjacent ordered pairs of group extremity signatures
(first and last EVA letter of each group, including the closing pair).
"Independent information" = a rule that is not invariant under every
rearrangement of the ring that preserves that multiset. "Reject a decoy" = the
rule does not reproduce the decoy's construction direction more often than
chance.

## Data (read-only)

Pinned transcriptions `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/
ZL3b-n.txt` (sha256 bf5b6d4a...) and `IT2a-n.txt` (7f27a8b0...), the same files
and digests as the Codex study. Ring scope is the S159 scope: hand 4, `Cc`,
present in both editions, not f71r, not arc/spiral, at least 18 groups in both
editions. It was verified to reproduce `scope159.csv` exactly: 41 rings on
sheets I1, J1, K1, L1. Training lines: `P0` prose of the split `fit` sheets,
excluding sheets whose first letter is in HIJKLN, exactly as
`direction159.prepare`; the eval split for prose controls is the `test`
sheets. No ring text is used for training any rule.

## Rules (all antisymmetric, so reversing the ring flips the score sign)

Groups are as in S159: fields of a ring line, commas joined or split as a
variant; an uncertain/unreadable group stays in place and mutes both incident
edges (`None`). A drawing is a muted slot. `sig(g)` = first+last letter.

- **R0 (reference, S159):** weight `w0(x,y) = PMI(x[-1], y[0]) - PMI(y[-1], x[0])`,
  add-half smoothing over 26x26, learned on prose; score = sum over the ring
  including the closing edge.
- **R1 (boundary 2-gram):** `w1(x,y) = PMI2(x[-2:], y[:2]) - PMI2(y[-2:], x[:2])`
  where `PMI2(a,b)` is the add-half smoothed pointwise mutual information of a
  and b over prose boundaries (a = last two letters of the left group, b = first
  two of the right group; a one-letter group is used as-is). Uses characters
  inside groups beyond the first and last, so it is not first-order.
- **R2 (conditional distance-2):** on signatures, score
  `sum_i [log2 P(c | b,a) - log2 P(a | b,c)]` with `a,b,c = sig(g_i), sig(g_{i+1}), sig(g_{i+2})`
  (indices mod n), where `P(c|b,a)` is an interpolated trigram estimated on prose:
  `lambda * ML(c|b,a) + (1-lambda) * P_bigram(c|b)`, `lambda = n_abc/(n_abc+10)`,
  `P_bigram` add-half over 676 signature pairs. Any `None` in the triple gives
  weight 0. This is the distance-2 / conditional variant; it is not first-order
  because a triple involves non-adjacent groups.
- **R3 (length transition):** `wL(x,y) = PMI(len x, len y) - PMI(len y, len x)`
  on lengths binned as 1,2,3,4,5,6,7,8+ (uncertain group = bin 0, muted), learned
  on prose, add-half over 9x9. Uses no character identity.

Verdict: +1 if score > 1e-9, -1 if < -1e-9, 0 otherwise (same as S159).

## Controls

1. **Positive control (prose blocks, S159 `slices`):** 30-group blocks of `P0`
   prose on test sheets (`std`), and hand-4 blocks on I/J (`near`), with a
   concealed random rotation and direction (seed 1590101 as in S159). Each rule
   must reach at least two thirds correct on `std` and on `near`.
2. **D1 fabricated links (S159 `no_message`, seed 1590101):** 1000 sequences of
   30 invented groups with endings y/l, next start q after y and o after l, and
   a middle drawn from ['ax','ee','zz','sh']. R0 is expected to score 1000/1000
   (known). A new rule must land between 450 and 550 successes out of 1000
   (two-sided band around 1/2, about 3.2 sigma).
3. **D2 pair-preserving decoys:** for each of the 41 rings, 20 random circular
   rearrangements that preserve exactly the directed multiset of signature
   transitions inside each readable segment (first and last group of every
   segment fixed, uncertain groups fixed in place, segments reordered by
   Eulerian paths with random group assignment per signature). R0 is invariant
   on every such decoy by construction (identical score; it cannot reject any
   of them). For a new rule: (i) the fraction of decoys with exactly the
   original score must be below 0.5; (ii) the mean fraction of decoys scoring
   strictly above the original, over the 41 rings, must not exceed 0.5 by the
   one-sided sign test at 0.025 (the rule must not systematically prefer paired
   decoys); (iii) the same rank fraction is also a diagnostic for preferring
   the real order (one-sided p at 0.05 would be a discovery, reported but not
   used for the pass). Ties count half.
4. **D3 whole-group shuffles:** 199 shuffles per ring and variant; the share of
   correct directions (ties half) must lie in [0.45, 0.55].

## Primary outcome and pass criteria

For each of R1, R2, R3, in each of the four variants (ZL joined, ZL split, IT
joined, IT split):

- **P1 discrimination:** at least 28/41 strict wins (the S159 threshold, coin
  tail p = 0.0002 one-sided). Required in all four variants.
- **P2 decoy rejection:** D1 in [450,550]/1000 AND D2 passes AND D3 in
  [0.45,0.55].
- **P3 positive control:** at least two thirds on `std` and `near`.

A rule **passes** only if P1, P2 and P3 hold in all four variants. A rule with
P3 but not P1 is a valid-but-weak rule; a rule with P1 but not P2 is confounded
with the decoy class. With three new rules, a single pass is provisional and
needs replication on an independent edition or sample. If no rule passes, the
answer to Q05 is negative for this family: no pre-registered second-order rule
both orients the rings and rejects the decoys.

## Diagnostics (reported, never used to change a decision)

- f70v1.12 exchange (okeodal/okeolol, four neighbour distances identical): R0
ties by construction; report the preference of each new rule. Post hoc example,
  not confirmatory.
- Conditional mutual information on prose at distance 2 given the middle group,
  in bits per triple, with and without a bigram baseline, to say how much
  independent information exists at all.
- For each ring, the number of orders with exactly the R0 score is at least the
  S159 lower bound; D2 construction gives concrete witnesses (original included).
- Per-sheet sums for every rule.

No threshold below will be changed after seeing a score. Any extra analysis is
labelled post hoc in REPORT.md.
