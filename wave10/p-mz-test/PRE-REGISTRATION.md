# Pre-registration - P MZ test

**Workstream:** P (Montemurro-Zanette information test), wave 10.
**Date written:** 2026-12-16, before any I_MZ was computed on the target corpora.
**Folder:** wave10/p-mz-test/. Nothing outside this folder is modified.

## 1. Question and source of the question

Does the Montemurro-Zanette semantic information I_MZ - the entropy deficit of a
word's distribution over text segments relative to a random-placement null -
distinguish the Voynich text from real prose, from a homophonic ciphertext and
from shuffled text?

Source: gap noted in PR #7 of alxbouchard/voynich-research ("Add independent
offline distributional grammar & generator audit",
https://github.com/alxbouchard/voynich-research/pull/7, branch
marceloadryao:contrib/distributional-grammar-audit). That PR reports
I_MZ = 0.313-0.362 bits (Voynich B, page segments), 0.063 (Macer Latin),
0.095 (meaningless generator) and -0.003 (Naibbe slots). It gives no
pre-registered decision rule and no permutation null, and compares corpora of
different lengths with an unweighted type mean. We re-implement the estimator
independently and test it against controls under a fixed protocol.
Method source: Montemurro & Zanette (2013), semantic information in written
language (as implemented/described in the PR's grammar_models.py
run_montemurro_zanette; our code is an independent implementation).

## 2. Data (read-only sources)

All corpora are cut to the **first N = 10,000 tokens** in reading order (the
smallest corpus, Naibbe, has 11,554).

| name | source | cleaning | start |
|---|---|---|---|
| ZL | wave1/b1-corpus/data/tokens_zl.jsonl (from ZL3b-n.txt) | tokens matching `^[a-z]+$`, lowercased; page field kept | first record |
| IT | wave1/b1-corpus/data/tokens_it.jsonl (from IT2a-n.txt) | same | first record |
| LATIN | wave2/e1-bounds/data/latin_pg218.txt (Caesar, BG I-IV, PG #218) | whitespace split, lowercased, alphabetic only | at "gallia est omnis" |
| ITALIAN | data/italian_manzoni_pg45334.txt (Manzoni, I promessi sposi, PG #45334) | whitespace split, lowercased, `str.isalpha()` tokens | at line "CAPITOLO PRIMO." |
| MACER | data/macer_latin_corpus.json (Macer Floridus, from the PR repo) | whitespace split, lowercased, alphabetic only | JSON order |
| NAIBBE | wave1/c1-naibbe/data/naibbe_ciphertext.txt (Naibbe verbose cipher over Caesar Latin, wave 1) | `^[a-z]+$`, lowercased | first line |

Shuffled control: for every corpus, 200 independent uniform token permutations
(Fisher-Yates, seed 20261216). A token permutation is exactly the
multivariate-hypergeometric null of I_MZ (each word's positions become a
uniform random subset given its frequency and the segment sizes), so the
shuffled distribution is both a control and the null distribution.

## 3. Estimator (fixed before results)

Segments j = 1..P with lengths L_j and total N. For word w with frequency f:
- n_j = count of w in segment j; H_obs(w) = -sum_j (n_j/f) log2(n_j/f).
- H_rand(w) = E[H] of the same counts under uniform random placement without
  replacement, n_j ~ multivariate hypergeometric(N; L_1..L_P; f), computed
  exactly by linearity of expectation over the per-segment hypergeometric
  marginals (same mathematics as the PR, own code).
- I_MZ(w) = H_rand(w) - H_obs(w). Under the shuffle null E[I_MZ(w)] = 0.

Primary segmentation: consecutive non-overlapping **200-token segments**
(P = 50). Primary frequency floor: **min_freq = 10**.

Primary aggregate (one number per corpus):
**weighted mean** I_w = sum_{w: f_w>=10} f_w I_MZ(w) / sum f_w  (bits).
It is the semantic information per token and is robust to vocabulary size.

Secondary aggregates: unweighted type mean, median, p90, fraction with
I_MZ >= 0.5.

## 4. Tests

- Permutation test per corpus: one-sided p = (1 + #{null >= observed}) / 201.
- Effect = observed - mean(null).
- 95% CI for each corpus: segment bootstrap, 1000 resamples of the 50 segments
  with replacement (per resample: recompute counts, H_obs and H_rand; word set
  fixed to types with f>=10 in the original text; weights = resampled
  frequencies). Caveat: resampled segments are not independent text draws.
- "Significant" always means p < 0.01.

## 5. Validation gate (before the corpus comparisons)

- V1 numerical: exact H_rand vs Monte Carlo (20,000 draws) for f=10 and f=50
  on 50 segments: |difference| < 0.02 bits.
- V2 positive control: synthetic topic text (10 topics over a shared
  Zipf vocabulary, one topic per 200-token segment, 10,000 tokens) must give
  I_w > 0.05 bits with p < 0.01.
- V3 negative control: i.i.d. Zipf text (single distribution) must NOT be
  significant at p < 0.01.
If V2 fails, the estimator is declared insensitive and the comparison is
inconclusive (reported as such).

## 6. Pre-registered predictions and decision rules

- **H1 (natural language).** LATIN and ITALIAN: I_w > 0.05 bits and p < 0.01.
- **H2 (cipher).** NAIBBE is not distinguishable from shuffled text:
  I_w <= 0.05 bits or p >= 0.01.
- **H3 (Voynich).** ZL and IT: I_w > 0.05 bits and p < 0.01 each.
- **H4 (transcription robustness).** |I_w(ZL) - I_w(IT)| <= 0.05 bits.
- **H5 (distinguishes?).** Using the bootstrap CIs:
  - "language-like": the ZL CI overlaps the CI of LATIN or ITALIAN;
  - "above prose": ZL lower bound > both prose upper bounds;
  - "below prose": ZL upper bound < both prose lower bounds;
  - "separate from cipher": ZL CI does not overlap the NAIBBE CI.
- **H6 (direction).** Prediction: I_w(Voynich) >= I_w(LATIN) and
  I_w(Voynich) >= I_w(ITALIAN) as point estimates, because the manuscript is
  section-locked vocabulary; and I_w(Voynich) > I_w(NAIBBE).
  False if the ordering is reversed (reported as such).

All six are reported whether or not they hold; a failed prediction is a
result. No prediction is tested on a corpus or aggregate not named here.

## 7. Sensitivity analyses (secondary, same rules)

- min_freq in {5, 20}.
- segment size in {100, 500} tokens (N fixed at 10,000).
- page-matched segmentation: ZL and IT use their real page boundaries within
  the first 10,000 tokens; every other corpus is randomly partitioned into
  segments with the same length multiset as ZL's pages (seed 20261216).
- replication check (descriptive, not a hypothesis): full ZL and IT, real
  pages, min_freq=15, unweighted mean, compared with the PR #7 values
  (0.313 / 0.319 for Voynich B). Different token filters and A/B handling are
  expected; only order-of-magnitude agreement is claimed.

## 8. Reporting

REPORT.md (English, short French abstract): question, source, data, method,
numbers for every corpus and analysis, honest negatives, limitations, next
test. Raw numbers in data/results.json and data/results_tables.csv.
