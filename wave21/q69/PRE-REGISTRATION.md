# PRE-REGISTRATION - Q69 decisive progress gate

Written 2026-12-17 03:08 Europe/Ljubljana, before any held-out statistic of this
workstream was computed. Folder: `wave21/q69/`. No file outside this folder is
modified. Inputs are the shared read-only transcriptions and the project's own
reports (read-only).

## Question (source)

Q69, `docs/PISTES.md` section "Ce qui constituerait un progrès décisif"
(alxbouchard/voynich-research, fetched 2026-12-16):

> "Une règle courte et stable devrait produire des lectures sur des pages qui n'ont
> pas servi à la choisir, expliquer les variantes et les erreurs de copie, conserver
> une grammaire cohérente sur des passages entiers et obtenir des confirmations
> externes. Un exemple isolé ou un taux de mots reconnus ne suffit pas."

Four clauses: (1) held-out reading on pages not used to choose the rule, with the
rule short and stable; (2) explains variants and copy errors; (3) keeps a coherent
grammar over whole passages; (4) obtains external confirmations.

## What can and cannot be tested from text

- Clause 1 has a strong form ("produire des lectures", i.e. an interpretation) and
  a weak form (a short model chosen on some pages predicts held-out pages). The
  strong form has no operational definition unless a candidate reading exists.
  No workstream of this project has produced one (audit in REPORT.md), so only the
  weak form is testable here.
- Clause 2 needs to separate a scribal copy error from a transcription variant.
  Both transcriptions describe the same strokes; without the images the direction
  of a variant is not identifiable. We can only quantify what a rule would have to
  explain.
- Clause 3 can be operationalized as held-out predictive gain per passage.
- Clause 4 is not a text property: it needs a second copy, a gloss or a documented
  method. Their absence is documented in waves A1/A4/Q06.

## New experiment HSG (held-out suffix grammar)

Purpose: test the weak form of clauses 1 and 3 - does a short rule chosen on one
half of the text predict the other half, per passage, and does it discriminate a
reading from a generator?

Corpora: `wave3/c4-battery/data/corpora_full.json` (read-only), lists of
already-cleaned token lines: ZL, IT, LATIN (Caesar), ITALIAN (Manzoni), NAIBBE,
TIMM, SHUF_V. All lines of each corpus are used.

Split: lines are grouped in contiguous blocks of 50; even blocks form half A, odd
blocks half B. Every block of a half is therefore a contiguous run of lines
("pages"), never a random token sample. Both directions are run: train A/test B
and train B/test A.

Rule: suffix class = last two characters of the token (whole token if shorter).
Vocabulary: the 12 most frequent classes of the TRAINING half plus OTHER, K = 13.
Sensitivity variant (secondary, not part of the decision): first two characters
(prefix class).

Models (fixed now):
- M0 unigram: p(c) = (n_c + 0.5) / (N + 0.5 K).
- M1 bigram: p(c | c') = (n_cc' + 0.5) / (n_c' + 0.5 K).
- M2 trigram: same smoothing with K = 13; exploratory only, never part of a
  decision.

Statistic: per held-out token, loss = -log2 p(token's class | its context under the
model). Delta(M1) = L0 - L1 in bits/token (positive = the grammar helps). Delta(M2)
= L1 - L2, exploratory. Unit of replication: the held-out 50-line block. The
standard error is the sample SD of per-block Delta divided by sqrt(number of
blocks); 95% intervals use t with df = blocks - 1.

Stability: total variation TV between the M1 transition matrices estimated on A
and on B. Bootstrap expected TV: resample 50-line chunks of each half with
replacement, re-estimate M1, take the SD of TV to the full-half matrix
(100 draws, seed 20261217). Stable iff TV(A,B) <= 2 x that SD.

MDL penalty of M1 over M0: P = K(K-1)/2 x log2(N_train) / N_test bits/token (156
free parameters).

## Pre-registered decision rules

Validity (positive controls): the run is VALID iff LATIN and ITALIAN both have
Delta(M1) >= 0.10 bits/token with the 95% interval excluding 0. If invalid, no
Q69 verdict is drawn from HSG.

Null control: SHUF_V must satisfy |Delta(M1)| <= 2 SE; otherwise the pipeline is
declared broken.

- **Q69-G (short stable grammar on held-out pages) SUPPORTED** iff ZL has
  Delta(M1) > 0 with the 95% interval excluding 0 in BOTH directions, pooled
  Delta(M1) >= 0.05 bits/token, Delta(M1) > MDL penalty P, and TV(A,B) within the
  stability bound.
- **Q69-D (the test discriminates a reading from a generator) SUPPORTED** iff
  ZL Delta(M1) exceeds max(NAIBBE, TIMM) Delta(M1) by more than 2 pooled SE.
  Otherwise the same held-out gain is reached by generators and cannot certify a
  reading.
- **Q69-L (language-like) SUPPORTED** iff ZL Delta(M1) lies inside
  [min, max] of LATIN and ITALIAN.
- **Passage coherence**: for held-out blocks of 10 lines with >= 20 tokens, the
  fraction of blocks with positive Delta(M1). Coherent iff >= 0.70 for ZL; the
  binomial 95% interval is reported.

All three Q69-G/D/L are evaluated independently; no combined score is defined.
The expected outcome is recorded as-is whichever way it goes; a negative result is
a deliverable.

## Closing the question

Q69 is declared:

- **closed positively** only if a rule exists that passes clauses 1-4. HSG can at
  most support the weak form of clauses 1 and 3; it cannot supply clause 2 or 4.
  Therefore even the best HSG outcome leaves Q69 open unless external data appear.
- **closed negatively (as far as text allows)** if HSG fails Q69-G or if it passes
  only where generators also pass (Q69-D not supported): then the text-addressable
  content of Q69 is exhausted and the remaining clauses need images, a second copy
  or a dated gloss.

## Planned limitations

- Suffix classes are a coarse grammatical proxy, not a reading; a positive result
  would not be a decipherment.
- The 50-line block split leaves serial correlation inside blocks; the block-level
  SE treats blocks as independent, which is conservative for the mean but not
  exact.
- corpora_full.json was cleaned by an earlier wave; we use it unchanged rather
  than re-parsing IVTFF.
- Only two natural-language controls and two generator controls; no Hittite,
  Hebrew or shorthand control.
