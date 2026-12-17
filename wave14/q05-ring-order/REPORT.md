# Q05 - Ring order: can a new rule discriminate on independent information and reject decoys built with the same connections?

Voynich assault, wave 14, workstream Q05. 2026-12-16.

## Résumé (français)

Après l'étude 159, dont la règle d'orientation des anneaux réussit aussi sur des suites fabriquées sans message, nous demandons si une nouvelle règle peut à la fois orienter les anneaux, s'appuyer sur une information indépendante des raccords du premier ordre et refuser des leurres construits avec les mêmes raccords. Nous reconstruisons exactement la portée publiée (41 anneaux) et reproduisons les scores de l'étude 159 (32/38/36/36). Toute règle du premier ordre est mathématiquement invariante sous les réarrangements qui conservent les raccords (3 280/3 280 leurres identiques pour la règle d'origine). Trois règles du second ordre ont été pré-enregistrées. Aucune ne satisfait tous les critères : la règle des bigrammes de bord oriente 36/37/31/31 anneaux mais est anticorrélée avec le leurre fabriqué (341/347/314 sur 1 000, hors de la bande 450-550) et préfère le mauvais côté de l'échange f70v1.12 ; la règle conditionnelle de distance 2 reste trompée 1 000/1 000 ; la règle des longueurs n'oriente pas. Un leurre construit avec les raccords propres à la règle des bigrammes de bord la trompe 992 fois sur 1 000. La réponse est négative pour cette famille.

## 1. Question and source

Q05 of the open-questions map (`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`), taken from `docs/PISTES.md` after studies 158-160 and from the S159 report `research/2026-12-15-le-debut-du-cercle/RAPPORT.md` of the Codex-built project (https://github.com/alxbouchard/voynich-research):

> Ring-order preference (S159): after the fabricated-sequence and f70v1.12 exchange controls, can any new rule discriminate competing readings on independent information and reject decoys built with the same connections?

The question is methodological, not a decipherment attempt. S159 learned a boundary rule from prose and used it to orient 41 circular texts of the manuscript. The rule also oriented, 1000 times out of 1000, an invented suite whose only structure was an oriented link between neighbours (endings y/l drive the next start q/o). S159 also showed that exchanging two groups on f70v1.12 leaves every neighbour distance identical.

Operational definitions, fixed in `PRE-REGISTRATION.md` before any new rule was run:

- a rule is **first-order** if its ring score depends only on the multiset of adjacent ordered pairs of group extremity signatures (first and last EVA letter of each group, closing edge included);
- **independent information** = a rule that is not invariant under every rearrangement of the ring preserving that multiset;
- **reject a decoy** = the rule does not follow the decoy's construction direction more often than chance.

## 2. Data and scope

Read-only shared transcriptions `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt` (sha256 bf5b6d4a...) and `IT2a-n.txt` (7f27a8b0...), the exact files and digests pinned by the Codex study. The ring scope was rebuilt from them with the S159 criteria (hand 4, `Cc`, present in both editions, not f71r, not an arc or the spiral, at least 18 groups in both editions): **41 rings** on 19 panels and four supports (sheets I1, J1, K1, L1), matching every row of the published `scope159.csv` (84 rows, 41 `in`).

Training text: `P0` prose of the split `fit` sheets, excluding sheets starting with H, I, J, K, L or N, exactly as `direction159.prepare`; no ring text is ever used for learning. Prose controls use the `test` sheets.

No manuscript image is required for this question. The image-side check of the ring direction (S159's PHOTOS.md) is a separate matter and was not repeated here.

## 3. Method

All rules are antisymmetric, so reversing a ring flips the score sign; the verdict is the sign of the score (+1 file order, -1 reverse, 0 abstain). Groups are the ring-line fields, commas joined or split; an uncertain group keeps its place and mutes both incident edges.

- **R0** (reference, S159): `w0(x,y) = PMI(last(x), first(y)) - PMI(last(y), first(x))`, add-half over 26x26, learned on prose.
- **R1** (boundary 2-gram): `w1(x,y) = PMI2(last2(x), first2(y)) - PMI2(last2(y), first2(x))`, add-half over 702 one- and two-letter strings. It reads characters inside groups beyond the first and last, so it is not first-order.
- **R2** (conditional distance-2): on signatures `a,b,c = sig(g_i), sig(g_i+1), sig(g_i+2)`, score `sum_i [log2 P(c|b,a) - log2 P(a|b,c)]` with an interpolated trigram (lambda = n/(n+10), bigram backoff, 676 signature pairs).
- **R3** (length transition): `wL(x,y) = PMI(len x, len y) - PMI(len y, len x)` on lengths 1..8+.

Controls (all pre-registered):

1. **Positive control:** S159's 30-group prose blocks on test sheets (`std`) and hand-4 blocks on I/J (`near`), concealed rotation and direction; at least two thirds correct.
2. **D1 fabricated links:** S159's `no_message` generator, 1000 sequences of 30 groups, endings y/l, next start q/o, random middle. The rule must land in 450-550/1000.
3. **D2 pair-preserving decoys:** 20 per ring and variant, preserving exactly the directed multiset of signature transitions inside each readable segment (Eulerian paths, random group assignment, uncertain groups fixed).
4. **D3 whole-group shuffles:** 199 per ring, rate (ties half) must be in [0.45, 0.55].

Pass criteria per rule, in each of the four variants: P1 at least 28/41 strict wins; P2 D1 band and D2 and D3; P3 positive control. A rule passes only if P1, P2 and P3 hold in all four variants.

## 4. Results

### 4.1 Replication of S159 (R0)

| Variant | Wins / 41 | S159 published |
|---|---:|---:|
| ZL joined | 32 | 32 |
| ZL split | 38 | 38 |
| IT joined | 36 | 36 |
| IT split | 36 | 36 |

Exact match, including zero ties. R0 also gives **1000/1000** on the fabricated suite, as published, and is **exactly invariant on 3280/3280** pair-preserving decoys (41 rings x 20 decoys x 4 variants; score identical to the last bit, asserted in the code).

### 4.2 The new rules on the 41 rings

| Variant | R1 wins | R2 wins | R3 wins |
|---|---:|---:|---:|
| ZL joined | 36 (p=3.9e-7) | 27 (p=0.030) | 26 (p=0.059) |
| ZL split | 37 (p=5.1e-8) | 33 (p=5.6e-5) | 23 (p=0.27) |
| IT joined | 31 (p=7.3e-4) | 33 (p=5.6e-5) | 24 (p=0.17) |
| IT split | 31 (p=7.3e-4) | 33 (p=5.6e-5) | 24 (p=0.17) |

R1 clears the 28/41 threshold in all four variants; R2 fails only in ZL joined (27); R3 never clears it. Verdict agreement with R0 is 35, 36, 28 and 28 rings respectively for ZL joined, ZL split, IT joined, IT split: R1 largely reproduces the old rule rather than adding an independent vote. Cross-edition agreement (ZL joined against IT joined) is 35/41 for R0, 32 for R1, 31 for R2 and 25 for R3.

### 4.3 Controls

| Rule | Positive std | Positive hand 4 | D1 fabricated (correct/ties/reverse, ZL joined) | D2 mean invariant | D2 mean above | D3 shuffle rate |
|---|---:|---:|---|---:|---:|---:|
| R0 | 320/362 | 7/9 | 1000/0/0 | 1.000 | 0.500 | 0.494 |
| R1 | 317/362 | 8/9 | 341/40/619 | 0.043 | 0.417 | 0.501 |
| R2 | 302/362 | 8/9 | 1000/0/0 | 0.111 | 0.513 | 0.500 |
| R3 | 196/362 | 5/9 | 0/1000/0 | 0.028 | 0.477 | 0.496 |

(The other variants are in `data/derived/results.json`; positive controls and shuffle rates are stable across them. D1 for R1 is 341, 347, 314 and 314; R2 is 1000 in all four; R3 is 1000 ties in all four.)

### 4.4 Verdict against the pre-registered criteria

| Rule | P1 discrimination | P2 decoys | P3 positive | Overall |
|---|---|---|---|---|
| R0 | pass | **fail** (D1) | pass | fail (reference) |
| R1 | pass | **fail** (D1) | pass | fail |
| R2 | **fail** (ZL joined) | **fail** (D1) | pass | fail |
| R3 | **fail** | **fail** | **fail** | fail |

**No rule passes.** R1 is the closest: it orients the rings in every variant and passes the positive controls, D2 and D3, but its fabricated-suite count (341/347/314/314) is outside the pre-registered 450-550 band. It does not follow the decoy: it prefers the reverse direction in 599-660 of 1000 cases. That is not evidence of validity either - on message-free material it makes a confident arbitrary choice - and the band was two-sided on purpose. A single pass would in any case have been provisional.

### 4.5 The f70v1.12 exchange (diagnostic, post hoc example)

Groups `okeodal` and `okeolol` (7 letters, same first and last) keep all four neighbour distances under exchange. R0, R2 and R3 are exactly tied (delta = 0) in all four variants. R1 is not tied but prefers the **exchanged** order: delta = original - swapped = -0.054 (ZL joined), -0.067 (ZL split), -0.004 (IT). So the one new rule that discriminates this case discriminates it in the wrong direction.

### 4.6 Arms race (post hoc, not pre-registered)

A decoy built from R1's own boundary 2-gram statistics (real prose words chained by the learned 2-gram transitions, 1000 sequences of 30 words, seed 777001) fools **R1 992/1000** and R0 971/1000. In the same table, the S159 y/q decoy fools R0 1000/1000 and leaves R1 at 341 positive, 619 negative, 40 ties. Each rule is fooled by the decoy built from its own connections.

### 4.7 How much independent information is there?

On held-out prose, a paired comparison of the interpolated signature trigram against its bigram backoff gains **0.183 bits per triple** for ZL joined (8125 triples), 0.180 for ZL split (8999), and 0.177 for IT (9367). So some second-order information exists, but it is modest, and the ring experiments show that neither R1 nor R2 turns it into a validated discriminator. (An earlier unpaired estimate of 1.2-1.4 bits compared sums over different position sets and is superseded by this paired one.)

## 5. Interpretation

The answer to Q05 for this family is **negative**, on two levels.

1. **First-order rules cannot reject pair-preserving decoys.** If a score depends only on the multiset of adjacent ordered pairs, every rearrangement preserving that multiset has exactly the same score. This is a combinatorial identity, verified empirically here on 3280 decoys for R0. The millions of orders with the same S159 score (S159 bounds) are exactly such decoys. No amount of first-order retuning changes this.
2. **Second-order rules did not deliver a validated discriminator.** R2 was still fooled by the fabricated suite; R1 escaped that particular decoy only to be anti-correlated with it, was not significantly better than pair-preserving decoys (mean rank fraction 0.417-0.444, one-sided p 0.17-0.5), agreed with R0 on most rings, and preferred the wrong side of the f70v1.12 exchange. And a decoy built with R1's own connections fools R1 992 times out of 1000.

This last point is the general lesson: for any finite rule one can build a decoy that matches its statistics. "Reject decoys built with the same connections" is therefore not a stable property of a rule family; it can only be evaluated against a fixed decoy suite, and passing one suite is a move in an arms race, not a proof. What would break the race is external information - a second copy, an unambiguous gloss, or a documented method - which is exactly Q06.

## 6. Limitations

- One small sample: 41 rings, one hand, four supports, 19 panels; the same sample on which the rules were motivated.
- R1, R2 and R3 are specific operationalizations. Other second-order statistics (longer context, position-specific models) might do better; the invariance argument only rules out the first-order family.
- R1's D2 rank preference is not significant; no independent sample exists here for replication.
- The arms-race decoy and the exchange analysis are post hoc; they are diagnostics, not confirmatory tests.
- Multiple comparisons: three new rules were tried; nothing passed, so no correction issue arises, but any single future pass needs replication.
- No image data was inspected; the material direction of `Cc` remains S159's photo-based check, not this text study.

## 7. Next test

An external prediction: obtain a second copy of a ring text, an unambiguous gloss, or a historically documented reading method (Q06), and test whether it ranks ring orders that our statistics cannot. A cheaper step is to extend the ring sample to other circular texts (other hands, other sections) and to re-run R1 with the q-touching junctions removed, as S159 did, to see whether its 31-37 wins survive without the q asymmetry.

## Files

- `PRE-REGISTRATION.md` - rules, controls, thresholds, written before the new rules were run.
- `src/corpus_q05.py` - IVTFF reader; `src/scope_q05.py` - 41-ring scope; `src/rules_q05.py` - R0-R3; `src/decoys_q05.py` - controls and decoys; `src/run_q05.py` - main run; `src/cond_info.py` - paired trigram gain; `src/posthoc_arms_race.py` - R1-tailored decoy; `src/decide_q05.py` - criteria applied.
- `data/derived/results.json`, `scores_rings.csv`, `pair_decoys.csv`, `cond_info.json`, `arms_race.json`, `replication_r0.json`, `scope_check.json`.
- `data/codex-src/` - fetched Codex sources and published results used for replication (read-only reference).
