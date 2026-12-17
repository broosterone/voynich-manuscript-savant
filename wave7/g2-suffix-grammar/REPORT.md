# G2 suffix-class transition grammar - REPORT

Workstream G2, wave 7, Voynich assault, 2026-12-16.
Folder: `wave7/g2-suffix-grammar/`. Pre-registration: `PRE-REGISTRATION.md` (written before
any transition statistic of this workstream was computed). No word is assigned a meaning.

## Question

Build the matrix of transitions between suffix classes of adjacent words for ZL, IT,
Latin prose and Italian prose, and decide whether the Voynich matrix looks like a
natural-language matrix or like a constrained/generated one. Pre-registered measures:
sparsity, forbidden transitions, symmetry, second-order gain.

## Data

Read-only sources; the same cleaning for every corpus (lowercase, accents removed,
only runs of `[a-z]+`). ZL/IT are paragraph (P) lines of the IVTFF files, taken from
`wave3/c4-battery/data/corpora_full.json`; Latin is Caesar (Gutenberg #218) with the
five Gutenberg header lines dropped; Italian is Manzoni, *I promessi sposi*
(Gutenberg #45334, body between the markers). NAIBBE (homophonic cipher of the
Latin), TIMM (self-citation caricature) and SHUF_V (ZL words shuffled within each
line) are the reference controls from earlier waves.

| corpus | kind | tokens | lines | adjacent pairs |
|---|---|---|---|---|
| ZL | Voynich EVA- | 34,863 | 4,130 | 30,733 |
| IT | Voynich EVA-T | 34,411 | 4,117 | 30,294 |
| LATIN | natural language | 20,524 | 2,147 | 18,377 |
| ITALIAN | natural language | 239,304 | 21,968 | 217,336 |
| NAIBBE | cipher control | 11,554 | 305 | 11,249 |
| TIMM | constrained generator | 38,000 | 5,282 | 32,718 |
| SHUF_V | independence control | 34,863 | 4,130 | 30,733 |

## Method

Full definitions are in `PRE-REGISTRATION.md`. In short:

- **Suffix class**: last two characters of a word (whole word if shorter); the 12
  most frequent classes per corpus plus OTHER, so K = 13. Sensitivity: last three
  characters, K = 8 and K = 16, and interior pairs only.
- **Matrix**: counts of adjacent within-line pairs (word i -> word i+1), row-conditioned.
- **M1 sparsity** S: share of zero cells at a matched sample of 10,000 pairs.
- **M2 forbidden transitions** F: cells with expected count > 5 under independence
  but observed zero; F_norm = F / eligible cells; chance expectation F_exp.
- **M3 symmetry** D_sym: total variation between the joint matrix and its transpose.
- **M4 second-order gain**: G2 (in-sample conditional-entropy gain) and G2_cv
  (held-out log-loss gain of order 2 over order 1, 5-fold CV by lines).
- **Nulls**: 499 within-line word shuffles (preserve line lengths and unigrams);
  100 first-order Markov surrogates; 100 order-2 copy surrogates as a positive control.
- Count-sensitive measures use a fixed 10,000-pair subsample, with 200 resamples for
  intervals.

The parallel project `alxbouchard/voynich-research` was consulted
(`research/2026-11-18-ordre-des-noms/herbier/transitions.py`,
`voynich_phase19/data/markov_models.json`): it has character-level Markov models and
material-adjacency tests but no suffix-class transition matrix, so no result was reused.

## Results

### 1. Classes and matrices at a glance

Top classes (last two characters, K = 12 + OTHER):

| corpus | top classes | OTHER share |
|---|---|---|
| ZL | dy, in, ey, ol, ar, hy, or, al, am, ky, ir, ty | 15.5% |
| IT | dy, in, ey, ol, ar, or, hy, al, am, ky, ir, ty | 14.1% |
| LATIN | um, is, us, nt, et, ue, re, es, em, os, am, se | 47.8% |
| ITALIAN | to, e, he, re, la, di, on, te, no, ta, ra, le | 60.7% |
| NAIBBE | dy, in, ey, ar, ol, al, or, am, hy, ir, eo, ed | 15.2% |
| TIMM | in, im, dy, il, ir, iy, is, sh, em, el, en, on | 53.7% |
| SHUF_V | same as ZL | 15.5% |

The two-character suffix inventory of EVA is much more compact than that of prose:
only 15.5% of ZL tokens fall outside the 12 most frequent endings, versus 47.8% in
Latin and 60.7% in Italian. This is a known property of the manuscript's restricted
morphology, not a new discovery, but it matters for the measures below.

Matrix summaries (full data):

| corpus | diagonal share | expected under independence | ratio | mean row entropy / log2 K |
|---|---|---|---|---|
| ZL | 0.178 | 0.118 | 1.50 | 0.88 |
| IT | 0.173 | 0.118 | 1.47 | 0.88 |
| LATIN | 0.278 | 0.259 | 1.07 | 0.74 |
| ITALIAN | 0.375 | 0.382 | 0.98 | 0.63 |
| NAIBBE | 0.126 | 0.130 | 0.97 | 0.87 |
| TIMM | 0.482 | 0.332 | 1.45 | 0.59 |
| SHUF_V | 0.162 | 0.118 | 1.38 | 0.89 |

The ZL diagonal excess (1.50x) is close to the shuffled control (1.38x), and the rate
of identical adjacent words is the same in ZL and SHUF_V (0.94% vs 0.96%, Latin 0.00%,
Italian 0.22%, TIMM 4.25%). Repeated words inside lines, not a preference for
same-suffix neighbours, carry most of the diagonal.

Top transitions by lift (observed/expected, count >= 20): ZL `am->am` 5.97 (n=24),
`ir->ir` 2.83, `or->or` 1.93, `hy->ty` 1.83; IT `am->am` 6.73, `hy->ty` 1.94,
`or->or` 1.92; LATIN `am->em` 3.85 (n=59), `os->os` 3.30, `re->et` 2.84;
ITALIAN `la->ta` 4.68 (n=937), `la->ra` 2.69, `di->re` 2.39; TIMM `el->el` 13.45,
`sh->sh` 12.66, `em->em` 11.94. ZL and IT agree very strongly: after aligning the
common classes, the total variation between their joint matrices is 0.029 (97.1%
overlap), versus ZL-NAIBBE 0.189, ZL-TIMM 0.452 and ZL-SHUF_V 0.066.

### 2. M1 sparsity - negative (saturated)

At K = 13 and 10,000 pairs, S = 0.000 for ZL and Latin, 0.012 for IT and Italian,
0.006 for NAIBBE and SHUF_V, 0.041 for TIMM. Only TIMM is above its shuffle null
(p = 0.046); Italian is at the null boundary (p = 0.002) with two zero cells. The measure does not
separate the corpora at this K/N and therefore carries no evidence about the Voynich
matrix. At the pre-registered K = 8/16 sensitivities the ordering is equally flat.

### 3. M2 forbidden transitions - negative

At 10,000 pairs the only corpus with any forbidden cell is ITALIAN (F = 2, F_exp = 0.07,
F_norm = 0.012, p = 0.002): `e->e` (expected 19.0) and `ta->re` (expected 9.6). Both
vanish in the full 217,336-pair corpus (F = 0), so they are a finite-sample accident
of the 10k subsample, not a grammatical constraint. ZL and IT have F = 0. No evidence
of excess constraint in the Voynich matrix.

### 4. M3 symmetry - the one measure that separates natural from generated

D_sym (joint matrix vs transpose), at 10,000 pairs:

| corpus | D_sym | shuffle null | excess | p (two-sided) |
|---|---|---|---|---|
| ZL | 0.077 | 0.054 | **+0.023** | 0.002 |
| IT | 0.079 | 0.054 | **+0.025** | 0.002 |
| LATIN | 0.073 | 0.046 | **+0.027** | 0.002 |
| ITALIAN | 0.075 | 0.043 | **+0.033** | 0.002 |
| NAIBBE | 0.064 | 0.050 | +0.013 | 0.004 |
| TIMM | 0.031 | 0.037 | -0.006 | 0.192 |
| SHUF_V | 0.055 | 0.054 | +0.002 | 0.766 |

At K = 12 the ordering of the excess is Italian > Latin > IT > ZL > NAIBBE > TIMM ~
SHUF_V. The grouping (the four natural texts well above the controls) reproduces in
every sensitivity configuration, while the exact order inside the natural group is
not stable (k=2/K=8: ZL +0.035, IT
+0.038, Latin +0.036, Italian +0.035, NAIBBE +0.001, TIMM +0.003, SHUF_V +0.002;
k=2/K=16: ZL +0.052, IT +0.035, Latin +0.053, Italian +0.065, NAIBBE +0.012, TIMM
+0.005, SHUF_V +0.005; k=3/K=12: ZL +0.033, IT +0.034, Latin +0.028, Italian +0.047,
NAIBBE +0.004, TIMM -0.004, SHUF_V -0.002; interior pairs: ZL +0.019, IT +0.021,
Latin +0.039, Italian +0.036, NAIBBE +0.003, TIMM -0.004, SHUF_V -0.006).

Caveat: D_sym is strongly inflated by marginal skew and finite-sample noise. For ZL
the exact product-independence value of its margins is 0.058, and 30k independent
pairs give 0.075 - numerically the observed full-data value (0.0745). The raw number
therefore mostly reflects marginals and N; only the excess over the matched shuffle
null is comparable across corpora, and even that excess is partly a diagonal effect.
What is robust is the relative ordering: ZL and IT behave like Latin and Italian, and
unlike the TIMM generator (at its null) and the shuffled control.

### 5. M4 second-order gain - no positive gain; controls show the measure works

Positive control (order-2 copy process): G2_cv = +0.55 to +0.81 (mean over 100
surrogates per corpus), so the test can detect genuine second-order structure.
First-order Markov surrogates: -0.069 to -0.092, as they must (no second-order
structure; the negative value is the extra-parameter overfitting penalty).

| corpus | G2_cv at 10k | shuffle null | p | G2_cv full data (+/- 1.96 SE) |
|---|---|---|---|---|
| ZL | -0.063 | -0.071 | 0.059 | -0.014 +/- 0.004 |
| IT | -0.058 | -0.073 | 0.020 | -0.014 +/- 0.007 |
| LATIN | -0.055 | -0.073 | 0.010 | -0.035 +/- 0.003 |
| ITALIAN | -0.063 | -0.065 | 0.317 | **+0.007** +/- 0.000 |
| NAIBBE | -0.088 | -0.083 | 0.842 | -0.069 +/- 0.006 |
| TIMM | -0.067 | -0.049 | 1.000 | -0.033 +/- 0.005 |
| SHUF_V | -0.070 | -0.075 | 0.198 | -0.025 +/- 0.003 |

At matched size every corpus is negative, and only LATIN passes the Bonferroni
threshold of 0.0125 (p = 0.010, the floor with 100 permutations); ZL has p = 0.059
and IT p = 0.020, so neither has a significant excess. The measure is sample-size-limited: Italian,
7x larger than the rest, is the only corpus with a positive full-data gain. ZL and IT
sit with the natural languages at comparable size, far from NAIBBE and not below TIMM.

### 6. Pre-registered classification - formally natural-like, but the rule is not specific

Applying the pre-registered 4-feature rule: ZL 4/4 measures inside the natural range ->
**natural-like**; IT 4/4 -> **natural-like**. But the same rule also labels TIMM (3/4)
and SHUF_V (3/4) natural-like, and LATIN/ITALIAN naturally so. The rule therefore has
no specificity: it is driven by M1/M2 being saturated (all corpora near zero) and M4
being non-discriminating at these sizes. The Voynich "natural-like" label is not by
itself evidence for natural language.

Post-hoc, using only the two measures that discriminate at all (M3 and M4): ZL and IT
are inside the natural range on both; NAIBBE is outside on both ("generated/cipher-
like"); TIMM and SHUF_V are outside on M3 but inside on M4 ("mixed"). This is the same
picture as the per-measure results: the Voynich matrix is consistent with natural
language on these statistics and clearly unlike the tested constrained generator, but
the evidence is weak.

### 7. Sensitivity

- k = 3 suffix classes: ZL S = 0.006 vs Latin 0.160 and Italian 0.432 - the Voynich
  suffix inventory is far more repetitive than prose, and closer to NAIBBE (0.012).
  D_sym excess ordering unchanged (ZL/IT with the natural languages, controls at 0).
- K = 8 and K = 16: same grouping of the D_sym excess (ZL/IT/Latin/Italian well
  above the controls); the exact order inside the natural group is not stable.
- Interior pairs only (removing line-first/line-final effects): ZL excess 0.019, IT
  0.021, Latin 0.039, Italian 0.036, controls <= 0.003. Same direction, weaker for
  Voynich.

## Summary verdict

- **Constrained/generated?** Not like the TIMM generator: ZL/IT have far more
  directional structure (M3 excess ~0.024 vs -0.006), much lower sparsity, and a much
  less concentrated matrix. Not like NAIBBE either on M4 (ZL -0.014 vs NAIBBE -0.069).
- **Natural?** On all four measures ZL and IT are indistinguishable from Latin and
  Italian at matched size. M3 is the only measure that separates the natural texts
  from the generator control, and there the Voynich excess falls inside the
  natural-language band.
- **Honest bottom line:** the matrix tests do not distinguish the Voynich transition
  grammar from natural-language prose, and they do distinguish it from the tested
  constrained generator; but two of the four pre-registered measures are saturated and
  the fourth is overfitting-dominated, so this is weak evidence, not proof of
  "language". The matrix alone cannot settle cipher vs language vs meaningless text.

## Limitations

- Suffix classes are coarse (2 characters, K = 13) and mean different things in
  different scripts; only label-invariant matrix shape measures are compared.
- M1 and M2 are saturated at K = 13/N = 10k (near-zero sparsity everywhere, zero
  forbidden cells); they contribute no evidence.
- D_sym is strongly biased by marginal skew and sample size (ZL: exact independence
  value 0.058, finite-sample value 0.075). Only excess over the matched shuffle null
  is comparable, and within-line shuffling preserves repeated words, so the null is
  conservative for diagonal-driven effects.
- G2_cv is negative for every corpus at 10k; the overfitting penalty dominates. Only
  the relative ordering, and the Italian full-data positive, are interpretable.
- Italian is 6-7x larger than the other corpora; matched-size results are the fair
  comparison, full-data results are reported separately.
- Latin and Italian are single-author prose from different genres and eras; they
  bracket "natural language" only loosely.
- No claim about meaning or decipherment is made or supported.

## Next test

Pre-register a power-based version of M4 before running it: simulate natural-language
class sequences with a known second-order component (e.g., 10-30% copy rate) at 10k,
20k and 40k pairs to find the sample size where G2_cv becomes positive for Latin-like
morphology. Then apply the same size to ZL/IT and to a deliberately constrained
template generator. In parallel, replace D_sym with a bias-corrected mutual
information I(C_i; C_{i+1}) estimated against the matched shuffle null, and repeat the
whole battery on the GC (v101) transcription as an independent alphabet check.
