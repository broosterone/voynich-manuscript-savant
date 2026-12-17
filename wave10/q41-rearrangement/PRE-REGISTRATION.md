# PRE-REGISTRATION · Q41 · Free-rearrangement readings must predict word correspondences

Written 2026-12-16, before any multiset statistic was computed on the manuscript.
All thresholds below are fixed now; any post-hoc addition will be labelled as such
in REPORT.md (the Codex project's own convention).

## 1. The question

Source: Codex repo, docs/PISTES.md, section "Apres l'etude 120", echoed as Q41 in our
wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md:

> "Une vraie lecture sous rearrangement libre doit predire les correspondances
> entre mots sans utiliser leur ordre interne ni choisir le sens apres coup."
> (A true reading under free rearrangement must predict word correspondences
> without using internal order nor choosing direction after the fact.)

Study 120 (research/2026-12-14-ordre-des-signes/) tested a *specific* rearrangement
(one-pass alphabet sorting) and excluded it under generous freedoms. Q41 asks what
any remaining "free rearrangement" reading would have to do to count as a reading.

## 2. Precise restatement (interpretation, fixed now)

Definitions. A *free-rearrangement reading* of a text is a pair (phi, pi): a key
phi that maps each sign of the transcription to a plaintext letter (possibly
many-to-one, possibly empty for null signs) and, for every token t, a permutation
pi_t of its signs. The reading assigns to t the plaintext letter multiset
phi(m(t)) where m(t) is the multiset of signs of t.

Consequences (proved in REPORT.md):
- (C1) Order-free: the reading's output for a token depends only on m(t). Any
  statistic that changes when signs are permuted within words cannot be required
  by the reading.
- (C2) Direction-free: reversal preserves m(t). Hence a free-rearrangement reading
  never needs to choose a reading direction, and a direction chosen after seeing
  the data adds no evidence. The two clauses of Q41 are one requirement: the
  reading must be evaluated through order-invariant statistics only.
- (C3) Maximal key-free prediction: without a specified phi, the only correspondences
  a reading *forces* are between tokens with equal multisets: m(t)=m(t') implies
  phi(m(t))=phi(m(t')), so t and t' are predicted to be the same plaintext word up
  to anagram. Any prediction between different multisets needs phi (or a language
  model) and is therefore not a consequence of free rearrangement alone.

Operational restatement tested here: *a free-rearrangement reading is a genuine
reading only if its order-free, direction-free content (the multiset partition)
predicts word identity above chance, and if that predictive power is non-trivial
on a real anagram cipher.* This yields three necessary conditions, tested below:
identifiability (I), consistency (S), and power (P).

## 3. Data

- Manuscript: ZL3b-n.txt (EVA), IT2a-n.txt (EVA-T), GC2a-n.txt (v101) from
  /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/.
  MAIN set: tokens on loci whose meta contains P0, excluding tokens containing
  '?', '@', '{', '}', apostrophe or '*'. ROBUSTNESS set: all clean tokens.
  Units: EVA characters for ZL/IT (lowercased), code points for GC (case kept).
  Known limitation: multi-character EVA glyphs are split into characters; this is
  applied identically to all texts and only makes multisets finer.
- Plaintext references: Latin (Caesar, wave2/e1-bounds/data/naibbe_plaintext_respaced.txt)
  and Italian (wave3/c4-battery/data/corpora_full.json, ITALIAN), both from our own waves.
- Positive controls (constructed here, seed 41): free-rearrangement ciphers of the
  plaintexts, letters uniformly permuted inside each word.
  Ana-1: bijective key, no nulls. Ana-2: homophones (2 signs for the 6 most frequent
  letters) + nulls (p=0.15 per word). Ana-3: Ana-2 plus 1% sign substitution noise.
  Cipher alphabet size 29 (Ana-1) / 29 (Ana-2,3), comparable to the manuscript's
  ~20-30 active signs.
- Negative controls: Rand = Ana-1 token sequence with signs resampled without
  replacement from the global sign distribution, word lengths preserved (keeps
  marginal frequencies, destroys word-level content). Truth labels stay at their
  token positions. Also Shuf = manuscript word order shuffled (for context tests).

## 4. Statistics and pre-registered tests

### B1. Multiset-class structure (manuscript vs controls)
For a token list: class of a token = all types with the same sorted unit tuple.
Report: V_types, V_classes, compression V_classes/V_types, token-weighted mean
class size, share of tokens in classes with >=2 types, max class size (types).
No threshold on its own; used to interpret B2/B3.

### B2. Correspondence power (controls only, where truth is known)
Truth y_i = plaintext word type at token position i. Predicted equivalence:
same multiset (M), same ciphertext type (T, uses order), same type up to reversal
(D, direction chosen per word after the fact).
Report pairwise precision = P(same truth | predicted same), recall =
P(predicted same | same truth), and V-measure, all computed exactly from the
contingency between predicted class and truth.
POWER GATE: on Ana-1 with Latin, M must reach V-measure >= 0.30 and precision
>= 0.50. If the gate fails, the manuscript part is declared INCONCLUSIVE (no
power) rather than negative.

### B3. Consistency (manuscript): do class members behave like one word?
Context profile of a type: distribution over the next word type (full vocabulary,
add-0.5 smoothing), same for the previous type. Similarity = cosine.
Candidate pairs: types in the same multiset class, each with n>=10 tokens,
class with <=4 types.
References: SELF = random split-half of one type's occurrences (noise ceiling);
RAND = pairs of types in different classes matched on frequency decile;
OVER = pairs with the same length and sign-set Jaccard >= 0.8 but different
multisets (controls for shared-sign morphology).
Statistic: mean cosine per reference. Test: one-sided Mann-Whitney of candidate
vs RAND; CONSISTENCY GATE: candidate mean > RAND mean with p < 0.01 AND
candidate >= 0.5 * (SELF - RAND) + RAND in ZL, and candidate > RAND with
p < 0.05 in both IT and GC (same direction).
Calibration: the same statistic is run on Ana-1 (must pass) and Rand (must fail).

### B4. Direction / order invariance
- Reverse every token; recompute B1 and B3; require exact equality (up to
  floating-point tolerance 1e-12) of all class metrics.
- Quantify the "direction after the fact" hazard: for random word pairs from the
  null, mean longest common prefix in a fixed direction vs the maximum over the
  two directions; report the inflation ratio.
- Quantify the order hazard: V-measure of T and D vs M on the controls (what
  order buys over multiset).

## 5. Decision rules (fixed)

- Q41 is ANSWERED NEGATIVELY (a free-rearrangement reading cannot satisfy the
  requirement on this corpus) if the power gate passes but the consistency gate
  fails in ZL or fails to replicate in IT/GC.
- Q41 is ANSWERED POSITIVELY (order-free reading is viable) if power gate and
  consistency gate both pass in all three transcriptions.
- Otherwise INCONCLUSIVE, with the failing clause named.

## 6. What is not covered

Key search (phi is never estimated here), language-model selection of plaintext
anagrams, nulls beyond multiset merging, multiple rounds of rearrangement,
lost word boundaries, and any reading that uses sign order (it is outside Q41 by
definition).
