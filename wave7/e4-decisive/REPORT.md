# REPORT.md - E4 decisive tests: what would change our mind

Workstream E4, wave 7, Voynich assault, 2026-12-16. Folder: wave7/e4-decisive/.
Companion deliverable: DECISIVE_TESTS.md (full per-family design).
No word of Beinecke MS 408 is assigned a meaning; every token is an unread form.

## Question

For each hypothesis family still on the table after waves 1-6 - natural language,
constructed language, verbose cipher, hoax/meaningless writing, shorthand and
glossolalia - what evidence exists, what observation would actually change that
family's verdict, and how much data would that observation require? The task was to
be quantitative, to include power analysis where possible, and to rank tests by
expected information gain per unit effort. This is a design document: nothing was
pre-registered and no new corpus statistic was computed, only sampling errors and
power numbers from existing data.

## Data

- The 28 REPORT.md files of wave1-5 plus wave6/f0-matrix/DECISION_MATRIX.md and
  STATE.md/PROGRESS.md. Every Voynich number quoted below comes from those reports.
- Shared read-only transcriptions ZL3b-n.txt (EVA-), IT2a-n.txt (EVA-T) and
  GC2a-n.txt (v101), and wave1/b1-corpus/data/tokens_zl.jsonl for the jackknife.
- The parallel French project alxbouchard/voynich-research was consulted at README
  and docs/REPRISE.md level only. Its own resumption note asks for two
  discriminating results before launching a test, which is the same criterion used
  here.

## Method

1. Fix what "decisive" means: a test must be able to move a family across a
   decision line (revival by a positive control, closure by a family band, or a
   mechanism with a parameter budget), not just add an item.
2. For each family, collect the wave1-6 evidence and design 1-3 tests with an exact
   statistic, known-answer controls and a proposed decision rule.
3. Compute power from published numbers: E1's permutation null for S_dep (scaled
   as 1/sqrt(N)); a noncentrality fit to B9's chaining detection rates; a binomial
   calculation for PMI pairs; and a line jackknife on ZL for the F7b and h2
   sampling errors.
4. Score every test by expected information gain (EIG) with explicit subjective
   likelihoods over six families, two priors, effort in analyst-days, a target-shift
   measure and a Dirichlet rank-stability check. All of it is in src/eig.py.

## Results

### 1. What the manuscript's size can resolve (src/power_e4.py, data/power_e4.json)

- **S_dep is overpowered.** Null SD 0.00059 at 33,366 adjacent pairs. A 5,000-word
  control gives a two-corpus MDE of 0.0060 bits; a 10,000-word control 0.0043. The
  ZL-Latin gap is 0.148 bits, about 250 SDs. No further manuscript data is needed to
  compare S_dep with a control.
- **F7b and h2 are precise.** Jackknife over 3,642 ZL lines: F7b 0.0264 +/- 0.0011
  (two-corpus MDE 0.0045), h2 2.194 +/- 0.0067 (MDE 0.027). The Latin gaps are
  about 22 SE and 140 SE. The F7b value here differs from C7's 0.0226 only through
  the sample (B6 line set vs C4 sample).
- **G is moderately precise.** G = 0.046 with SE about 0.011 bits: enough to separate
  Voynich from a language (0.443), not from Naibbe (0.046).
- **Paragraph chaining is underpowered.** At N = 533, 80% power needs a true NMI
  excess of 0.0235. Caesar's chain (0.0206) is at 68% and Augustine's (0.0063) at
  22%. Detecting 0.005 needs about 11,800 chain pairs, 0.010 about 2,950. The
  manuscript has 533 paragraphs pairs: the chaining negative is a bound, not a
  refutation.
- **PMI pairs are limited by per-pair power, not by pair count.** 65 pairs give 80%
  power only for a per-pair survival rate of 5% or more; if the Voynich had Latin's
  rate, zero survivors would have probability 3e-54. The pair sets are not
  count-matched, so the comparison is not yet decisive.

### 2. Mind-changing observations (DECISIVE_TESTS.md, summary table)

| Family | To Leading | To Excluded |
|---|---|---|
| Natural language | a matched corpus or mechanism reproducing h2 <= 2.5, F4 >= 0.15, F7b >= 0.020 | 12+ natural corpora all at F4 <= 0.08, F7b <= 0.006 |
| Constructed language | conlang inside the band on the fingerprint and paradigm regularity | all conlangs >= 3 SE away on h2 or G while Voynich morphology looks natural |
| Verbose cipher | resegmentation or position-conditioned homophones reaching F4 >= 0.15 or F7b >= 0.020 | stream x segmentation grid all below F4 0.08, F7b 0.008 |
| Hoax | a <= 50-parameter generator reproducing the fingerprint | >= 200 parameters needed, or worst MDL |
| Shorthand | shorthand corpora in the band with language-like G | all shorthand at G >= 0.2 while Voynich is 0.046 |
| Glossolalia | transcripts matching the triple with context-explainable sections | far outside on vocabulary or section structure |

### 3. Ranked tests (EIG per analyst-day, status prior)

Full 15-row table with absolute EIG, target shift and stability in
DECISIVE_TESTS.md section 6. Top of the ranking:

| Rank | Test | Days | EIG (bits) | EIG/day |
|---|---|---|---|---|
| 1 | T01 S_dep vs glyph inventory | 0.5 | 0.047 | 0.093 |
| 2 | T02 S_dep conditioned on position | 1 | 0.049 | 0.049 |
| 3 | T05 position-conditioned homophones | 2 | 0.074 | 0.037 |
| 4 | T15 ZL/IT disagreement concentration | 1 | 0.036 | 0.036 |
| 5 | T06 chaining generator sweep | 2 | 0.056 | 0.028 |

By absolute EIG the order is T11 MDL model comparison (0.145), T07 natural-language
band (0.133), T12 strongest meaningless generator (0.100), T10 glossolalia battery
(0.097). The two orders differ by design: cheap audits buy little information very
cheaply, corpus batteries buy more information slowly. A 10-day plan (T01, T02, T03,
T15, T05, T06, T13) has EIG about 0.33 bits against a prior entropy of 2.57 bits.

### 4. The design's main claim

The decisive bottleneck is not more statistics on the manuscript but three missing
pieces: cheap robustness audits of the two unexplained anomalies, control corpora
for the three families that never had one (conlang, shorthand, glossolalia), and
mechanism challenges that try to reproduce the Voynich triple F4 ~ 0.17,
F7b ~ 0.023, h2 ~ 2.2 with a bounded parameter budget. Until one mechanism does,
the anomaly list discriminates between families poorly, as F0 already concluded.

## Limitations

- The EIG likelihoods are subjective planning estimates. The ranking is a product
  of them; the perturbation check shows that only T11, T07, T12 and T10 stay in the
  top five under +/-0.10 noise. EIG values are not additive and the portfolio sums
  are upper bounds.
- Power numbers are analytic approximations: 1/sqrt(N) scaling for S_dep, a
  two-point noncentrality fit for chaining, a binomial model that ignores unequal
  per-pair power for PMI, and jackknife SEs from one transcription.
- Corpus availability is the real constraint for T07-T10; the proposal names
  candidate texts but does not verify that every one is machine-readable under a
  suitable licence.
- The family list and the six-way partition are conventions; the families overlap
  and no test cleanly separates all six.
- The manuscript numbers are second-hand from wave1-6 reports; the only new
  calculations are the sampling errors and the derived power figures.

## Next test

Run the cheap audits first: T01 (S_dep under four glyph inventories), T02 (S_dep
after conditioning on line position), T15 (concentration on ZL/IT disagreement
lines) and T03 (A/B and section decomposition), about 3.5 days in total. They can
remove an anomaly from the constraint set, which changes every family ranking at
once. Then T05 (position-conditioned homophones) and T06 (chaining generator),
which are the first explicit attempts to reproduce the Voynich triple.

## Files

- DECISIVE_TESTS.md - full design: constraint set, power, six family sections,
  cross-family tests, ranking, tests that cannot decide, limitations.
- REPORT.md - this summary.
- src/power_e4.py - power calculations (S_dep scaling, jackknife SEs, chaining,
  PMI).
- src/eig.py - expected-information-gain model, ranking and rank stability.
- data/power_e4.json, data/eig.json - computed outputs.
