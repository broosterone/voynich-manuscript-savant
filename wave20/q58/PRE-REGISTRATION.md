# PRE-REGISTRATION - Q58: content without order, and text without message

Workstream Q58, wave 20, Voynich assault, 2026-12-17. Folder: `wave20/q58/`.
Written **before** any target statistic of this workstream was computed. No word is
assigned a meaning. No decipherment is claimed.

## Question

Q58 from `OPEN_QUESTIONS_MAP.md` (source `docs/PISTES.md`, "Pistes des 8 et 9 décembre"):

> "Still out of reach: quantities or words with no order, or a text with no message;
> progress would need a passage whose content is known otherwise."

The Codex repository's `research/2026-12-18-listes-et-nombres/RAPPORT.md` reduces its own
list/table/enumeration tests to one surviving variant: "the only variant that remains,
quantities written without any order, cannot be distinguished from a text without a
message" (`Quantités ou mots tirés sans aucun ordre | indiscernable d'un texte sans message`).
The `research/2026-12-08-message-ou-generateur/RAPPORT.md` ends with the same pair of
remaining explanations (a lost repertoire, or a fabricated text) and the same conclusion:
"no solver can succeed from the text alone; progress would need outside information: a
passage whose content is known otherwise."

Q58 is therefore a question about **identifiability**, not about a new measurement of
the manuscript. This workstream asks: can text alone separate (a) content that carries
no order (a multiset of quantities or words) from (b) a text with no message? If not,
what exactly is missing, and what do our waves establish instead?

## Sources read (read-only)

- `alxbouchard/voynich-research` (local snapshot in `wave9/q1-open-questions/data/repo/`):
  `docs/PISTES.md` ("Pistes des 8 et 9 décembre"), `docs/BILAN.md`,
  `research/2026-12-08-message-ou-generateur/RAPPORT.md`,
  `research/2026-12-15-transposition/RAPPORT.md`,
  `research/2026-12-16-repertoire/RAPPORT.md`,
  `research/2026-12-18-listes-et-nombres/RAPPORT.md`,
  `research/2026-12-13-autres-decoupages/RAPPORT.md`,
  `research/2026-12-14-nuls-et-abreviations/RAPPORT.md`,
  `research/2026-12-14-codes-et-passages/RAPPORT.md`,
  `research/2026-12-12-unites-de-lecture/grille/RAPPORT.md`.
- Our waves: `wave5/c7-ciphers` and `wave6/f0-matrix` (the two listed in the map), plus
  `wave3/c4-battery`, `wave3/c5-schwartz`, `wave8/h1-line-filling`, `wave2/e1-bounds`,
  `wave5/b9-paragraph-chain`, `wave7/g1-position-dependence`, `wave7/e4-decisive`.
- Shared transcriptions `tmp/voynich-2026-12-16/ZL3b-n.txt` and `IT2a-n.txt`
  (read-only; P-type paragraph loci only, clean `[a-z]+` EVA tokens).
- `wave5/c7-ciphers/data/corpora/*.txt` (LATIN, HOM, NOM, VIG, TRANS, NAIBBE, TIMM, RUGG).

## Definitions used in the formal part

- A **generator** is a probability distribution over finite texts. It is **message-free**
  if its construction has no plaintext (message) variable: it is a stochastic source,
  not a decryption of something.
- A statistic is **order-free** (word level) if it is invariant under permutation of the
  words: functions of the word multiset and of within-word structure only.
- The **bag generator** of a text T is the exchangeable generator that draws words
  i.i.d. from T's empirical word distribution.
- The **lookup generator** of T is the generator with probability 1 on T.

These are definitions; the propositions using them are part of the report, not
experiments. The two pre-registered experiments below test their numerical
consequences.

## Experiment A - order-free invariance audit

### Corpora (10)

| id | source | glyph units |
|---|---|---|
| ZL | shared ZL3b-n.txt, P loci, clean tokens | EVA greedy |
| IT | shared IT2a-n.txt, P loci, clean tokens | EVA greedy |
| LATIN, HOM, NOM, VIG, TRANS | wave5/c7-ciphers/data/corpora | single letters |
| NAIBBE, TIMM, RUGG | wave5/c7-ciphers/data/corpora | EVA greedy |

### Regimes

- **R0** original.
- **R1** words shuffled within each line (seed 20261216).
- **R2** all words shuffled globally, refilled into the original line lengths (seed 20261216).

### Features

The ten features F1-F10 of `wave3/c4-battery` (metric code adapted from
`wave3/c4-battery/src/features.py`): F1 h2, F2 H word (Miller-Madow), F3 |Zipf slope|,
F4 within-line boundary MI (Delta over 199 within-line permutations), F5 across-break
MI (199 permutations), F6 edge coupling (Delta over 199 permutations), F7 position NMI,
F8 hapax rate, F9 h1, F10 mean word length. NPERM = 199, SEED = 20261216.

### Implementation check (before any prediction is judged)

- **P0**: on R0, ZL gives h2 in [2.18, 2.23], F4 in [0.16, 0.20] and F7 in [0.008, 0.016];
  IT gives h2 in [2.18, 2.24] and F4 in [0.14, 0.19]. These windows span the values
  published by C4 (sample), E1/H1 (full text) and B6 (position NMI). If P0 fails the
  code is wrong and the experiment is rerun, not reinterpreted.

### Predictions and thresholds

- **P1 (invariance).** For every corpus, under R1 and R2, the features that depend
  only on the word multiset or on within-word structure are unchanged. For the six
  deterministic ones (F1, F2, F3, F8, F9, F10): max |Delta| <= 1e-6. For F6, which is
  permutation-corrected, the multiset is preserved exactly but the Monte Carlo null mean
  is not: |Delta F6| <= 0.002. (Forced in expectation by construction; the test verifies
  the code and the claim over 10 corpora. The F6 tolerance is fixed after a 9-permutation
  benchmark of ZL showed 3e-4 drift, which is null-estimation noise, not an order effect.)
- **P2 (collapse).** For every corpus, under R1 and R2: |F4| <= 0.02, |F5| <= 0.02 and
  F7 <= 0.0025. (Expected from C4's SHUF_V row: F4 -0.003, F5 0.007, F7 0.0009; this is a
  replication over more corpora, not a blind prediction.)
- **P3 (decomposition of the Voynich's distinctiveness).** Against the eight independent
  corpora (all but ZL/IT), count the features for which both ZL and IT lie outside the
  control range on R0. Predict that exactly the order-based ones among them (F4, F7)
  fall inside under R2, while the order-free ones (expected F2, F3, F6, F10) stay outside.
  Judged feature by feature; a mismatch is reported as such.
- **P3' (multiset profile).** On the seven order-free features, z-scored across the ten
  R2 corpora, the nearest independent corpus to ZL is NAIBBE or RUGG. (Uncertain; both
  are close to ZL on h2 and word entropy in C4/C7.)

### Decision rule

Experiment A supports Proposition 2 (the bag generator reproduces every order-free
statistic of every corpus exactly) if P1 passes in all 10 x 2 cases and P2 in all cases.
P3 and P3' are descriptive. No outcome of A can distinguish message-bearing from
message-free content: that is the point.

## Experiment B - Markov ladder

Five replicates for each generator, seed 20261217 + r, generated on ZL's own line and
word-length structure (ZL clean tokens, P loci).

- **B0 unigram letters**: order-0 Markov model of EVA glyph units fitted on ZL.
- **B1 bigram letters**: order-1 Markov model fitted on ZL.
- **B2 unigram words**: i.i.d. words from ZL's empirical word distribution.
- **B3 bigram words**: word-level Markov chain fitted on ZL.

Each generator is message-free by construction (a stochastic n-gram source).
h1 and h2 are computed on generated text with the C4 definitions; F4 and F7 as in A.

### Predictions

- **P4a**: B0 median h1 within +/- 0.02 of ZL h1.
- **P4b**: B1 median h2 within +/- 0.05 of ZL h2.
- **P5**: B3 median F4 in [0.15, 0.22]; B2 median |F4| <= 0.01 (negative control).
- **P6**: B3 median F7 <= 0.003 (chained words do not create position classes).

### Decision rule

If P4-P6 pass, then each of h1, h2 and F4 is reproduced in turn by a message-free
generator of finite order, while the joint profile is not reproduced by the lowest
order that matches any single statistic. If a prediction fails, the failure is
reported and the ladder claim is restricted accordingly.

## What would count as closing Q58

- **Positive closure** (not expected): a text-only statistic that separates unordered
  content from no-message content on a control where the truth is known. None exists
  in the design space because of the bag-generator identity; if P1/P2 fail in a way
  that contradicts the identity, the identity would be the thing to re-examine.
- **Limits closure** (expected): P1-P6 pass, and the report states that no further
  progress is possible from text alone, with the exact missing information named:
  a passage whose content is independently known (parallel text, crib, gloss), or
  provenance evidence fixing the generator class.

## Files

`PRE-REGISTRATION.md` (this file), `REPORT.md`, `src/` (audit.py, metrics.py, ivtff.py,
ladder.py), `data/` (audit_results.json, ladder_results.json, tables.csv, input hashes).
