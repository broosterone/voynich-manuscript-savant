# G3 positional null - PRE-REGISTRATION

Workstream G3, wave 7, Voynich assault, 2026-12-16. Written **before** any
generative-null or target statistic was computed. Folder:
`wave7/g3-positional-null/`.

## Question

The Voynich text has a within-line word-boundary mutual information of about
0.18 bits (E1 S_dep, ZL full size: Delta = 0.1800 bits; C4 F4 on the 20k sample:
ZL 0.173, IT 0.157). Is that anomaly explained by **position effects alone** -
i.e. by the fact that the first, middle and last word of a line are drawn from
different word distributions?

Generative formulation: build a null text in which each word is drawn
**independently** from the distribution of its line position (first / middle /
last), preserving the original sequence of line lengths. If this generator
reproduces the Voynich's within-line MI, the anomaly needs no mechanism beyond
positional word choice.

## Data (read-only inputs)

| corpus | source | parsed with |
|---|---|---|
| ZL | `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-) | IVTFF parser `src/ivtff.py` (copy of wave2/b6-line-grammar/src/ivtff.py; md5 df3d8030...) |
| IT | `tmp/voynich-2026-12-16/IT2a-n.txt` (EVA-T) | same |
| LATIN | `wave2/e1-bounds/data/latin_pg218.txt` (Gutenberg #218, Caesar) | NFD, combining marks removed, lowercase, non `a-z` as separator |

Preprocessing replicates C4 exactly: EVA tokens lose apostrophes and are kept
only if they match `^[a-z]+$`; prose is split on non-letters.

**Equal-size sample (primary):** first complete lines with cumulative clean
token count >= 20,000 (C4 rule). Shapes (counts only; seen before registration):
ZL 20,002 tokens / 2,584 lines; IT 20,004 / 2,607; LATIN 20,005 / 2,094.

**Single-word lines** (n = 1; ZL 26, IT 26, LATIN 22) are dropped from all
statistics: they have no well-defined first/middle/last distinction and no
within-line pair. All statistics below are computed on the remaining lines
(ZL 2,558 lines / 19,976 tokens; IT 2,581 / 19,978; LATIN 2,072 / 19,983).
Break pairs are taken between consecutive retained lines.

## Position classes

For a line of n >= 2 tokens, word i (0-based) is
- **first** if i = 0,
- **last** if i = n - 1,
- **middle** otherwise.

Empirical position distributions P_first, P_middle, P_last are the word-type
frequencies in those slots (MLE, no smoothing).

## Generators

- **POS (primary null):** for each line, draw each word independently from
  P_position(i), keeping the corpus's own line-length sequence.
- **UNI (control):** same line lengths, every word drawn independently from the
  global unigram word distribution P_all. This isolates the contribution of
  position: any POS - UNI difference is due to position-specific distributions.

Replicates: **R = 200**, one seed per replicate (`numpy.default_rng(20261216 + r)`).

## Statistics (identical definitions to C4 F1, F2, F4, F5)

Glyphs: greedy longest EVA match `cth ckh cph cfh ch sh`, else one character
(ZL, IT); characters (Latin). A word is a glyph sequence g1..gm.

1. **h2** = `H(g_{i+1} | g_i)` over all within-word adjacent glyph pairs,
   plug-in: H(pair) - H(prev), bits.
2. **H_word** = word unigram entropy, plug-in, bits.
3. **MI within** = for every adjacent word pair in a line, A = last glyph of
   w_i, B = first glyph of w_{i+1}. Delta = I(A;B) - mean(I under permutation
   of B within each line). Bits. **This is the primary statistic.**
4. **MI break** = same A/B coding for pairs (last word of line j, first word of
   line j+1). Delta = I(A;B) - mean(I under permutation of B across breaks). Bits.

Permutations: **999** for observed corpora, **99** per generated replicate
(permutation-mean noise is averaged over 200 replicates). Permutation RNG is
independent of the generation RNG, seeded per (corpus, replicate).

**Analytic note (stated before results):** because POS draws whole words from
position-specific empirical distributions with the empirical position
frequencies, the induced marginal word distribution, and therefore H_word and
h2, equal the original ones **in expectation**. h2 and H_word are therefore
consistency checks, not discriminators; only the sequential statistics (MI
within, MI break) can separate POS from the observed text.

## Primary decision rule (pre-registered)

MDE margin = **0.01 bits**, the practical between-corpus resolution established
in E1 (`Delta` differences below ~0.01 bits are not reliably distinguishable at
38k words; at 20k words the resolution is no better). The stricter 0.005 bits is
also reported. For each corpus c:

- **EXPLAINED**: |Delta_POS(c) - Delta_obs(c)| <= 0.01 bits.
- **UNDER-EXPLAINED**: Delta_POS(c) < Delta_obs(c) - 0.01 bits.
- **OVERSHOOT**: Delta_POS(c) > Delta_obs(c) + 0.01 bits.

The headline verdict concerns ZL, MI within. IT is a replication; Latin is the
language reference.

## Directional expectations (pre-computed, before results)

- B6 found position NMI of only 0.0117 for suffix x position, and the parallel
  project's line-beginning study (alxbouchard/voynich-research,
  `research/2026-12-26-debuts-de-ligne/RAPPORT.md`) finds real but localised
  edge morphology (d/y/s open lines, p/t open paragraphs). I therefore expect
  POS to explain **only a minority** of the ZL within-line MI, i.e.
  Delta_POS(ZL) < 0.18 - 0.01 (UNDER-EXPLAINED). This is a prediction, not a
  preference: the opposite outcome (EXPLAINED) would retire the anomaly.
- UNI is expected to give Delta ~ 0 for both MI statistics (only finite-sample
  residual after permutation correction).
- For Latin, where Delta_obs is only ~0.031, POS could plausibly reach the same
  order; no directional expectation is registered beyond the same rule.
- h2 and H_word are expected to match the observed values within replicate
  noise (<= 0.05 bits); a larger gap would falsify the mixture argument.

## Secondary analyses (pre-registered, descriptive unless stated)

1. Full matrix: observed, POS (mean [2.5, 97.5] percentiles) and UNI for all
   three corpora x four statistics, plus C4's published values as cross-check.
2. **Stratum decomposition** of MI within by position pair
   (first->middle, middle->middle, middle->last, first->last): observed I,
   POS I, UNI I and pair counts. Shows where any position-induced MI arises.
3. **Residual MI beyond position:** within each position-pair stratum,
   I_stratum(A;B) minus its within-stratum permutation mean, weighted by pair
   share and summed. This is the within-line dependence left after conditioning
   on position pair. Descriptive; if it is at least half of Delta_obs, position
   does not carry the majority of the anomaly even if POS miss its total.
4. **Ratio** f = Delta_POS / Delta_obs with a line-bootstrap 95% interval for
   Delta_obs (1,000 resamples over lines), reported descriptively.
5. **Full-size sensitivity:** repeat POS (R = 50) on the full ZL and IT corpora
   to check that the 20k sample does not drive the verdict.

## Limitations acknowledged in advance

- The Latin line unit is a Gutenberg typographic line (~9.5 words), the Voynich
  unit is a manuscript line (~7.7 words); line-edge effects are not directly
  comparable in strength, only in kind.
- POS uses position distributions estimated from the same text it is meant to
  explain (20k tokens); estimation noise is small but not zero, and POS is
  therefore a slightly optimistic (smoothed) version of "position effects".
- Three position classes are a coarse summary of position; a richer positional
  model (second, penultimate, paragraph-initial) could explain more. That is the
  declared next test if POS under-explains.
- Delta is permutation-corrected but the plug-in estimator remains biased for
  sparse glyph pairs; the same bias applies to observed and generated texts, which
  is why the comparison is internal and not against an absolute zero.
