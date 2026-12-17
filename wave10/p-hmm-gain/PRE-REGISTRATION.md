# P HMM gain - PRE-REGISTRATION

Workstream P (held-out HMM gain), wave 10, Voynich assault, 2026-12-16.
Folder: `wave10/p-hmm-gain/`. Written before any HMM or baseline statistic of this
workstream was computed. I had read the Codex audit's reference implementation
(`wave10/p-mz-test/data/reference/`) and our B8 report before writing this; no number of
this workstream existed yet. Every decision below is fixed. Anything not listed is
exploratory and will be labelled as such in REPORT.md.

## 1. Question and source

Does the Voynich text show an out-of-sample HMM gain that is *language-like*?

Source: PR #7 of the Codex-built project (marceloadryao, branch
`contrib/distributional-grammar-audit`, "distributional grammar audit"). It reports a
word-level HMM sequential gain over a unigram baseline of +0.0453 bits/token for Voynich B
(ZL3b), +0.0595 (IT2a), +0.0571 (Hand 2), versus +0.0714 for single-author Macer Latin,
+0.0186 for a Naibbe-style verbose slot cipher and +0.0059 for `fabriquer4.py`; Currier A /
Hand 1 are negative (-0.0399 / -0.0487). Our wave-9 backlog sweep listed "held-out HMM
gain" as a named coverage gap: our dependence results are plug-in MI estimates, not
held-out HMM likelihood. This workstream re-tests the question independently.

## 2. Data (read-only inputs)

| corpus | source | status |
|---|---|---|
| ZL | `tmp/voynich-2026-12-16/ZL3b-n.txt` via `wave1/b1-corpus/data/tokens_zl.jsonl` | Voynich (EVA-) |
| IT | `tmp/voynich-2026-12-16/IT2a-n.txt` via `wave1/b1-corpus/data/tokens_it.jsonl` | Voynich (EVA-T) |
| LATIN | `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg #218) | natural language |
| ITALIAN | `wave3/c4-battery/data/pg45334_raw.txt` (Manzoni, #45334) | natural language |
| NAIBBE | `wave2/e1-bounds/data/naibbe_ciphertext.txt` | verbose homophonic cipher of LATIN |
| TIMM | `wave2/e1-bounds/data/timm_selfcitation.txt` | self-citation generator caricature |

Notes fixed in advance: NAIBBE and LATIN share the same underlying text and are not
statistically independent. ITALIAN is 19th-century narrative prose, not 15th-century
Tuscan. TIMM is our documented caricature (`wave2/e1-bounds/src/timm_schinner.py`), not the
authors' code. GC (v101) is excluded: its alphabet is not EVA-comparable.

## 3. Preprocessing (exact)

- Voynich lines: keep lines whose `meta` matches `^[@+=&*]P` (paragraph text; same rule as
  `wave3/c4-battery/src/build_corpora.py`). Labels, circles and other meta lines are dropped.
- Text corpora: one sequence per physical line. LATIN drops the first 5 Gutenberg header
  lines (as in `wave7/g2-suffix-grammar/src/g2lib.py`). ITALIAN keeps only text between the
  `START OF THE PROJECT GUTENBERG` and `END OF THE PROJECT GUTENBERG` markers.
- Tokens: NFD, drop combining marks, lowercase, keep tokens fully matching `^[a-z]+$`;
  drop all other tokens; drop empty lines.
- Matching ("matched size"): lines are shuffled with `random.Random(20261216)`; whole lines
  are taken in that order until the cumulative token count is >= 20,000 (the line that
  crosses the target is included). Exact counts are reported. This is applied to every
  corpus. Sensitivity (glyph level only): same procedure with target 90,000 letters.
- Word-level sequences: each sampled line is a sequence of word tokens. No end-of-line
  symbol: line lengths are external to every model (removes line-length modelling as a
  confound).
- Glyph-level sequences: each word is a separate sequence of its letters. No space, no
  end-of-word symbol: word lengths are external to every model. EVA digraphs are not
  merged; every corpus is a plain character stream.

## 4. Split and folds

- 5-fold cross-validation over lines. Sampled lines are shuffled with seed 20261216 and
  assigned round-robin to folds 1..5. For each fold, the held-out lines are the test set
  and the other four folds are the training set.
- Inner validation: inside each training fold, 20% of its lines (seeded shuffle) are held
  out. All hyperparameter selection (HMM K, restart, bigram lambda) uses only this inner
  validation set.

## 5. Models

Vocabulary: built from the training fold only; types with training count >= 2 are kept;
all other training tokens and all unseen test tokens map to UNK.

- **Unigram**: add-0.5 over vocabulary + UNK.
- **First-order Markov (bigram)**: `p(w|prev) = lambda * p_ML(w|prev) + (1-lambda) * p_uni(w)`,
  with `lambda` in {0, 0.1, ..., 0.9, 0.95, 0.99, 1.0} chosen on inner validation, and the
  unigram fallback for line-initial tokens.
- **HMM**: discrete HMM with K hidden states, parameters pi, A, B. Baum-Welch EM in log
  space, batched over sequences. Initialisation: pi ~ Dirichlet(1), rows of A ~ Dirichlet(0.8),
  B rows proportional to `p_uni * Gamma(0.5)`. M-step smoothing: pi 0.05, A 0.05, B 0.3.
  At most 40 EM iterations; stop when the relative change of the training log-likelihood
  is below 1e-6. Two restarts (numpy seeds 20261216 and 20261217).
  K grid: {2, 3, 4, 6, 8, 10, 12, 16}.
  (K, restart) is chosen by inner-validation bits/token (ties: smaller K, then restart 0);
  the final model is refit on the whole training fold with that (K, restart).
- All models are scored on identical held-out sequences with the identical UNK mapping.

## 6. Metrics

`bits/token = -(sum of log2 p(sequence)) / N`, where N is the number of word tokens
(word level) or letter tokens (glyph level).

- `dU = b_unigram - b_hmm` (HMM sequential gain over unigram; the PR #7 statistic)
- `dB = b_bigram - b_hmm` (HMM gain over first-order Markov)
- `G1 = b_unigram - b_bigram` (first-order gain, context only)

Results are pooled over the 5 folds; the fold mean +/- SD is reported. Confidence
intervals are bootstrap over held-out lines (2,000 resamples; lines are the resampling
unit at both levels).

## 7. Controls

Comparison corpora (known status): LATIN, ITALIAN (natural language), NAIBBE (cipher),
TIMM (generator).

Shuffle controls (paired: same sampled lines, same folds, and the HMM uses the same K per
fold as the real run of that corpus, same restart):

- **S_word**: words shuffled within each line (seed 20261216). Word level and glyph level
  (at glyph level it leaves each word intact, so it is expected to change nothing).
- **S_glyph**: letters shuffled within each word (glyph level only).

Known-answer synthetics (20,000 words, ZL sampled line lengths, seed 20261216):

- **SYN_iid**: words drawn iid from the ZL-sample unigram. Expected `dU ~ 0`.
- **SYN_bigram**: words from a lambda-interpolated bigram fitted on the ZL sample (its own
  validation split). Expected `dB ~ 0`.
- **SYN_hmm**: a 3-state HMM fitted on the ZL sample with our own procedure, then sampled.
  Expected `dU > 0`.
- Glyph-level only: **SYN_letters_iid** (words with ZL lengths, letters iid from the ZL
  letter marginal; expected `dU ~ 0`) and **SYN_letters_hmm** (letters from a 3-state
  letter HMM fitted on ZL words; expected `dU > 0`).

## 8. Decision rules (fixed)

- **D0 estimator validity**: `|dU(SYN_iid)| <= 0.01` AND `dU(SYN_hmm) >= 0.05` AND
  `|dB(SYN_bigram)| <= 0.01` (glyph analogues for the glyph-level synthetics). If violated,
  all corpus results are reported as "estimator not validated" and no D1-D4 claim is made.
- **D1 Voynich HMM gain is real**: `dU(ZL) > 0.01` bits and its 99% bootstrap CI lower
  bound > 0; IT must also show `dU > 0` with 99% CI lower bound > 0. Otherwise negative.
- **D2 language-like**: let `dist(c) = |dU(ZL) - dU(c)|` over the four controls and
  `closest = argmin dist`.
  - "language-like" if closest is LATIN or ITALIAN and `dist(closest) + 0.005 <` the
    smallest distance to a non-language control;
  - "cipher-like" if closest is NAIBBE and `dist(NAIBBE) + 0.005 <` the second-smallest
    distance;
  - "generator-like" if closest is TIMM and the same margin condition holds;
  - otherwise "undecided".
  The rule is applied to ZL and to IT; if the two classes differ the outcome is
  "transcription-dependent".
- **D3 shuffle gate**: if `dU(S_word, ZL) > 0.01` bits or > 25% of `dU(ZL)`, then D2 is
  downgraded to "inconclusive (marginal structure)". The same gate is reported for every
  corpus.
- **D4 beyond first order**: `dB(ZL) > 0` and its 99% bootstrap CI lower bound > 0.

Secondary analyses (same rules by analogy, reported separately and never used to overturn
the primary D2): glyph-level D1/D2/D4 with S_glyph and the equal-letter sensitivity; the
full K curves `dU(K)` for all corpora; a Currier A/B split of ZL (page comments in
ZL3b-n.txt), descriptive; a reference-style word-level run with the vocabulary capped at
the 250 most frequent training types, descriptive.

## 9. Multiple comparisons

Primary family {D1, D2, D4}: D1 and D4 require 99% bootstrap CIs, which is conservative
relative to a Bonferroni threshold 0.05/3 = 0.0167; D2 is a fixed-margin classification
without a p-value. Every other comparison is descriptive with 95% CIs and is not used for
a positive claim.

## 10. What counts as a negative

If D1 fails, or D2 returns cipher-like / generator-like / undecided, that is the result
and it will be the headline of REPORT.md. No re-analysis with a different K, vocabulary,
smoothing constant or corpus will be substituted after seeing the numbers.

## 11. Reproducibility

All code in `src/`, all raw outputs in `data/`, seeds fixed as above. No file outside
`wave10/p-hmm-gain/` is written. Commands and input hashes are recorded in REPORT.md.
