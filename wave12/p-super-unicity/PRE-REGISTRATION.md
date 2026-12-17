# PRE-REGISTRATION - P super-unicity

Workstream **P super-unicity**, wave 12, Voynich assault, 2026-12-16.
Written **before** the calibration and application runs. Only a smoke test of
the core on textbook toy codes was run before this file (a known non-UD code
found its known witness, an overlapping homophonic model failed at length 1,
a prefix code found nothing); no corpus value was inspected.

## Question

Gap from PR #8 (JF10R/voynich-research -> alxbouchard/voynich-research):
the super-unicity transducer. PR #8 summarises `exp15` as a GPU
super-unicity asynchronous transducer (Skip-PPMI + Gromov-Wasserstein,
2-phase EM annealing over homophones up to H = 16, 30 % nulls, 20 %
contractions, Alberti 4 registers, Volvelle 17 phases): 12/18 planted regimes
pierced but 0 validated candidates above `NEG_CTRL_SKIP_MARKOV` on ZL + IT.

Minimal formal question addressed here: **given a candidate cipher model, is
a ciphertext uniquely decodable for all plaintexts of bounded length
(transducer/uniqueness criterion)?** We implement that criterion, calibrate
it on codes with known answers, and apply it to a Naibbe ciphertext and to ZL
where meaningful. No decipherment is attempted and no language model is used.

## Definitions (fixed now)

A cipher model is a finite-state transducer T with input alphabet P
(plaintext symbols) and output alphabet C (ciphertext symbols): each
transition consumes at most one input symbol and emits a finite output string
(possibly empty). It induces a relation R subseteq P* x C*.

- **L-super-unic**: T is L-super-unic iff no two *distinct* plaintexts
  p1 != p2 with |p1|, |p2| <= L share a ciphertext: R(p1) cap R(p2) = {}.
  A pair (p1, p2, c) with p1 != p2 and c in R(p1) cap R(p2) is a **witness**;
  L* is the smallest max(|p1|, |p2|) over witnesses.
- **Bounded nature**: a witness at L extends to every larger L by appending a
  common plaintext suffix to both sides. Hence the property is monotone and a
  run at L_max certifies L_max-super-unicity, never global unique
  decipherability. This is reported as a limitation, not a failure.
- **Ciphertext-level**: for a fixed ciphertext c, the distinct plaintexts
  p with |p| <= L and (p, c) in R are enumerated; c is uniquely decodable up
  to L iff exactly one exists.

## Method (fixed now)

Product construction of T with itself, synchronised on the emitted
ciphertext; BFS over (q1, q2, pending, side, s1, s2), accepting when both
paths are final, pending is empty and s1 != s2 (see
`src/super_unicity.py` for the exact normal form: only the behind side moves
while pending is non-empty; in sync a side may move alone only with empty
output).

Fixed caps: per witness search `node_cap = 2 000 000`, `pending_cap = 32`;
per ciphertext decoding `buffer_cap = 64`, `node_cap = 500 000`, plaintext
cap as stated per experiment. A capped run is reported as such and never
counted as "no witness".

Models: dictionary codes (letter -> codeword set), single-glyph homophonic
models, and the Naibbe model (all six published tables, output symbols =
EVA characters, so a glyph is a character string).

## Calibration E1 (fixed cases, L_max = 6)

| case | code | expected |
|---|---|---|
| C0 | prefix code a->0, b->10, c->11 | no witness <= 6 |
| C1 | a->0, b->01, c->10 | L* = 2 (witness ac vs ba, ciphertext 010) |
| C2 | a->0, b->01, c->011 | no witness <= 2, and L* = 3 (bc vs bac) |
| C3 | overlapping homophonic a->{0,1}, b->{1,2} | L* = 1 |
| C4 | disjoint homophonic a->{0,1}, b->{2,3} | no witness <= 6 |
| C5 | simple substitution a->0, b->1, c->2 | no witness <= 6 |

C2 is the "sufficient length" control: at L = 2 the check would wrongly look
super-unic; the witness appears only at L = 3.

**Brute-force cross-check**: an independent enumerator lists every plaintext
of length <= 4 over the case's input alphabet, computes its ciphertext set,
and checks all pairs for intersection. It must agree with the product result
(L* capped at 4) on C0-C5.

**Decision rule**: every calibration case must match. Any mismatch means the
implementation is invalid: the application results are then declared void and
only the failure is reported.

## Application E2: Naibbe ciphertext

Read-only data from `wave1/c1-naibbe/data`: `naibbe_tables.csv`,
`naibbe_ciphertext.txt`, `naibbe_plaintext_respaced.txt` (token-aligned with
the ciphertext, 11 554 tokens each).

- **E2a, model level**: Naibbe model over all six tables, L_max = 4.
  **Prediction: L* = 2 exactly.** Fixed structural justification: within each
  state (unigram/prefix/suffix) no glyph is shared by two plaintext letters
  (0 cross-letter duplicates), so there is no L = 1 witness; 125 bigram
  strings equal a unigram glyph and 105 bigram strings admit two letter-pair
  readings, so an L = 2 witness exists.
- **E2b, ciphertext level**: windows of w in {4, 6} consecutive ciphertext
  tokens, the first 100 non-overlapping windows, ciphertext = the concatenated
  window characters (spaces are formatting, not part of the cipher), L_max =
  total characters of the window, plaintext cap 200.
  - *Validity requirement* (not a prediction): the true plaintext window
    (concatenation of the aligned plaintext tokens) must be among the
    enumerated decodings for 100 % of windows; any miss invalidates the
    implementation.
  - **Prediction**: unique-decoding fraction at w = 6 is >= 90 % (PASS),
    50-90 % (WEAK), < 50 % (FAIL: the Naibbe ciphertext is not super-unic on
    its own model family). At w = 4, expected >= 95 % unique (secondary).

## Application E3: ZL

Read-only data: `ZL3b-n.txt`. Clean EVA words (letters only).

- **E3a, inventory feasibility**: G = number of distinct EVA letter types in
  ZL (measured 25 before this file; specials `$ { }` and uppercase H, I
  excluded). For a homophonic model with P plaintext letters, H homophones
  each and **disjoint** homophone sets, L = 1-super-unicity is feasible iff
  P*H <= G. Predictions: (P = 23, H = 1) is feasible and the constructed
  disjoint model has no witness <= 6; (P = 23, H = 2) and (P = 26, H = 1) are
  infeasible (46 > 25, 26 > 25), so every assignment has overlapping sets and
  L* = 1.
- **E3b, ZL words under the Naibbe family**: the first 200 distinct ZL word
  types (first-appearance order, letters only, length <= 8), decoded as
  character strings. **Meaningfulness gate**: the test is meaningful iff
  >= 50 % of these types admit at least one full decoding. **Prediction**
  among segmentable types: ambiguity fraction (>= 2 distinct plaintexts,
  cap 50) >= 90 %, median count >= 10. If the gate fails, E3b is reported as
  "not meaningful", which is a legitimate outcome.

## Decision rules (fixed now)

- The check is **validated** iff E1 all-match and E2b true plaintext present in
  100 % of windows. Only then are E2/E3 numbers interpreted.
- No p-values: all outcomes are exact deterministic counts; there is no
  multiple-testing issue.
- Negative results are deliverables: a FAIL for the Naibbe ciphertext, an
  ambiguous ZL, or a failed meaningfulness gate are all reported with numbers.
- No threshold is changed after seeing results; any exploratory number
  outside this list is labelled "exploratory" in the report.

## Limits (fixed now)

Bounded L (never global unique decipherability); node caps; the Naibbe model
is formalised at the character level with spaces as formatting; no plaintext
language model, so homophonic models with free homophone assignment are
structurally ambiguous (this is exactly what E3a quantifies); glyph tables are
trusted as published.
