# G3 positional null - REPORT

Workstream G3 (positional generative null), wave 7, Voynich assault, 2026-12-16.
Folder: `wave7/g3-positional-null/`. Pre-registration: `PRE-REGISTRATION.md`
(written before any target statistic was computed).

## Question

The Voynich text has a within-line word-boundary mutual information of about
0.18 bits: the last glyph of a word and the first glyph of the next word are
dependent beyond what within-line shuffling predicts (E1 S_dep = 0.1800 bits on
full ZL; C4 F4 = 0.173 on a 20k sample). Is that anomaly explained by **position
effects alone** - the fact that the first, middle and last word of a line are
drawn from visibly different word distributions?

Pre-registered formulation: generate text where every word is drawn
independently from the distribution of its position in the line
(first / middle / last), preserving line lengths. If the generated text
reproduces the Voynich's within-line MI, the anomaly is a position artifact.

## Data

Read-only inputs, preprocessed exactly as in C4:
`tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA-) and `IT2a-n.txt` (IT, EVA-T)
via the IVTFF parser (copy of wave2/b6-line-grammar/src/ivtff.py), and
`wave2/e1-bounds/data/latin_pg218.txt` (Latin, Gutenberg #218 Caesar).
EVA tokens lose apostrophes and are kept only if `^[a-z]+$`; prose is
lowercased with non-letters as separators. Each corpus is cut to its first
complete lines with >= 20,000 clean tokens. Single-word lines (ZL 26, IT 26,
LATIN 22) are dropped (no position class, no within-line pair).

| corpus | tokens | lines | types V | within pairs | break pairs | first / middle / last slots |
|---|---|---|---|---|---|---|
| ZL | 19,976 | 2,558 | 4,512 | 17,418 | 2,557 | 2,558 / 14,860 / 2,558 |
| IT | 19,978 | 2,581 | 4,617 | 17,397 | 2,580 | 2,581 / 14,816 / 2,581 |
| LATIN | 19,983 | 2,072 | 5,593 | 17,911 | 2,071 | 2,072 / 15,839 / 2,072 |

Full-size sensitivity corpora: ZL 34,836 tokens / 4,103 lines / 30,733 pairs;
IT 34,384 / 4,090 / 30,294.

## Method

**Position classes.** For a line of n >= 2 words, word i is *first* (i = 0),
*last* (i = n-1) or *middle*. Empirical distributions P_first, P_middle,
P_last are the word-type frequencies in those slots.

**Generators.**
- **POS (primary null):** each word drawn independently from P_position(i),
  with the corpus's own sequence of line lengths.
- **UNI (control):** same line lengths, every word drawn from the global
  unigram distribution. Isolates the contribution of position.

R = 200 replicates per corpus (seeds 20261216 + r).

**Statistics.** Same definitions as C4 F1/F2/F4/F5:
- **h2** = H(g_{i+1} | g_i) over within-word adjacent glyph pairs (bits);
- **H_word** = word unigram entropy (bits); Miller-Madow `H_word_mm` also reported;
- **MI within** = I(last glyph of w_i ; first glyph of w_{i+1}) for adjacent
  words in a line, minus its permutation mean (B shuffled within lines);
- **MI break** = the same across line breaks, minus its permutation mean
  (B shuffled across breaks).

999 permutations for observed corpora, 99 per generated replicate. Glyphs by
greedy EVA longest match (ZL, IT) or characters (Latin).

**Decision rule (pre-registered).** Equivalence margin 0.01 bits (E1's practical
between-corpus resolution). EXPLAINED if |Delta_POS - Delta_obs| <= 0.01;
UNDER-EXPLAINED if Delta_POS < Delta_obs - 0.01; OVERSHOOT otherwise.

**Validation (added before results were read).** Because POS draws whole words
from position-specific distributions, it must reproduce the observed position
grammar. Check: B6-style NMI between suffix class and position class
(first/middle/last).

## Results

### 1. Primary result: the positional null does not reproduce within-line MI

Delta in bits, 20k samples; brackets are the 2.5-97.5 percentiles over 200
replicates.

| corpus | MI within observed | POS mean [95%] | UNI mean | verdict | observed - POS |
|---|---|---|---|---|---|
| **ZL** | **0.1728** | **-0.0030 [-0.0050, -0.0009]** | -0.0026 | **UNDER-EXPLAINED** | **0.1758** |
| IT | 0.1572 | -0.0025 [-0.0044, -0.0006] | -0.0023 | UNDER-EXPLAINED | 0.1597 |
| LATIN | 0.0309 | -0.0059 [-0.0077, -0.0042] | -0.0055 | UNDER-EXPLAINED | 0.0368 |

The positional generator produces **essentially zero** within-line MI
(-0.003 bits, i.e. at the noise floor; its entire 95% interval is below zero
because the within-line permutation slightly over-corrects when B marginals are
pooled across positions). The observed ZL value is 0.176 bits away - 17 times
the pre-registered equivalence margin. **The pre-registered hypothesis "position
effects alone explain the anomaly" is refuted for ZL, replicated in IT and in
Latin.** UNI gives the same answer, so the failure is not specific to the way
position distributions were estimated.

### 2. Validation: the null does carry the position grammar

Suffix-class x position NMI (3 position classes, B6 suffix classes):

| corpus | observed | POS mean [95%] |
|---|---|---|
| ZL | 0.0102 | 0.0106 [0.0094, 0.0114] |
| IT | 0.0111 | 0.0116 [0.0107, 0.0127] |
| LATIN | 0.0039 | 0.0058 [0.0036, 0.0077] |

POS reproduces the observed position NMI in ZL and IT (observed inside the
replicate interval). For Latin the suffix classes are not linguistically
meaningful and POS is slightly above observed, but observed is still inside the
interval. The null is therefore **not a straw man**: it has the position
structure of the real text, and still produces no within-line MI.

### 3. Where the MI lives: stratum decomposition (ZL)

Adjacent pairs split by position pair; I is the raw plug-in MI (bits).

| stratum | pairs | share | I observed | I POS | Delta observed |
|---|---|---|---|---|---|
| first -> middle | 2,509 | 14.4% | 0.2705 | 0.0642 | 0.2049 |
| middle -> middle | 12,351 | 70.9% | 0.2103 | 0.0201 | 0.1900 |
| middle -> last | 2,509 | 14.4% | 0.2486 | 0.0706 | 0.1775 |
| first -> last | 49 | 0.3% | 1.0827 | 0.8197 | 0.1780 |

Weighted residual (Delta within position-pair strata): **0.1903 bits**, i.e. at
least as large as the total within-line Delta. The decisive cell is
**middle -> middle**, 71% of all pairs and free of any position effect by
construction: observed 0.2103 bits against 0.0201 for POS. IT is identical
(middle -> middle I = 0.1890 observed vs 0.0181 POS; residual 0.1751). Latin is
smaller but qualitatively the same (middle -> middle 0.0548 vs 0.0182; residual
0.0385).

Position-specific distributions do generate some raw MI at line edges
(first -> middle 0.064, middle -> last 0.071 in ZL), but that is a quarter of
the observed edge MI (0.27 / 0.25), and zero in the interior.

### 4. Across-line-break MI

| corpus | MI break observed | POS mean [95%] | UNI mean | verdict |
|---|---|---|---|---|
| ZL | 0.0112 | 0.0002 [-0.0078, 0.0094] | -0.0004 | UNDER-EXPLAINED (marginal) |
| IT | 0.0039 | 0.0000 [-0.0089, 0.0095] | 0.0000 | EXPLAINED |
| LATIN | 0.0045 | -0.0006 [-0.0139, 0.0157] | -0.0003 | EXPLAINED |

Across-break dependence is small in every corpus and the positional null gives
zero. For ZL the observed value exceeds the POS 97.5 percentile by 0.0018 bits,
so the letter of the rule says UNDER-EXPLAINED, but the effect (0.011 bits) is
an order of magnitude below the within-line anomaly and within the sampling
uncertainty of the null.

### 5. h2 and word entropy: a consistency check, with one honest failure

| corpus | h2 obs | h2 POS | H_word obs | H_word POS | H_word_mm obs | H_word_mm POS |
|---|---|---|---|---|---|---|
| ZL | 2.2238 | 2.2198 | 9.8649 | 9.6809 | 10.0278 | 9.7999 |
| IT | 2.2300 | 2.2260 | 9.9361 | 9.7465 | 10.1028 | 9.8682 |
| LATIN | 3.1382 | 3.1361 | 10.6680 | 10.4412 | 10.8699 | 10.5925 |

**h2 passes** the pre-registered 0.05-bit check (differences 0.002-0.004).
**H_word fails it** (differences 0.18-0.23, Miller-Madow included). This is a
known finite-sample effect, not a position effect: drawing 20k tokens iid from
the empirical distribution loses rare types and duplicates common ones, which
lowers the plug-in entropy. POS and UNI drop H_word by the same amount
(9.6809 vs 9.6824 in ZL), while a within-line shuffle - which preserves the word
multiset exactly - would drop nothing. The mixture argument holds for the
population distribution; the plug-in entropy of a resample is downward-biased.
The pre-registered check is reported as failed for H_word, with this
explanation.

### 6. Sampling uncertainty of the observed within-line Delta

| corpus | Delta obs | line bootstrap 95% (mean) | half-sampling 95% (SE) |
|---|---|---|---|
| ZL | 0.1728 | [0.1702, 0.1923] (0.1811) | [0.1650, 0.1805] (0.0040) |
| IT | 0.1572 | [0.1546, 0.1755] (0.1651) | [0.1501, 0.1645] (0.0037) |
| LATIN | 0.0309 | [0.0358, 0.0463] (0.0411) | [0.0267, 0.0350] (0.0021) |

The naive line bootstrap is upward-biased for MI (duplicated lines raise the
plug-in estimate; its mean sits above the point estimate and, for Latin, its whole
interval excludes it). The half-sampling calibration (Delta on half the lines,
without replacement, scaled by sqrt(1/2)) is not biased and contains the point
estimate in all three corpora. Either way the observed ZL value is ~0.17 bits,
an order of magnitude above its SE - the comparison with POS (0.00) is not
marginal.

### 7. Full-size sensitivity (not the 20k sample)

| corpus | MI within observed | POS mean [95%] | verdict |
|---|---|---|---|
| ZL | 0.1839 | -0.0023 [-0.0034, -0.0007] | UNDER-EXPLAINED |
| IT | 0.1695 | -0.0020 [-0.0032, -0.0010] | UNDER-EXPLAINED |

Same conclusion; the full-size ZL observed value (0.1839) also closely
reproduces E1's S_dep (0.1800, all lines, 199 permutations).

### 8. Cross-check against the C4 battery

Observed values here vs C4 (20k samples): MI within ZL 0.1728 vs 0.173, IT
0.1572 vs 0.157, LATIN 0.0309 vs 0.031; h2 2.2238 / 2.2300 / 3.1382 vs 2.225 /
2.231 / 3.138; H_word_mm 10.0278 / 10.1028 / 10.8699 vs 10.033 / 10.108 / 10.875.
Agreement is within 0.005 bits; small differences come from dropping
single-word lines.

## Interpretation

Position-specific word distributions - real and strong as they are in the
Voynich (line-initial words are morphologically special; the parallel project's
line-beginning study documents d/y/s line openings and p/t paragraph openings) -
**cannot account for the within-line word-boundary dependence**. The positional
null reproduces the position grammar, generates the expected edge MI, and
yields zero within-line Delta, while the real text keeps 0.19 bits of it even
between two interior words. The anomaly is a genuine sequential dependence
between adjacent words, not a by-product of where the words sit in the line.

## Limitations

- **Three position classes are coarse.** Second and penultimate words,
  paragraph-initial lines and line-length effects are folded into "middle" or
  ignored. A richer positional model could in principle explain more; the
  middle -> middle result limits how much, but does not eliminate this.
- **POS is estimated from the same sample** it explains, which makes it
  optimistic about position effects, not pessimistic.
- **The Latin line unit** is a Gutenberg typographic line (~9.5 words), not a
  manuscript line (~7.7); edge effects are comparable in kind, not strength.
- **Delta is permutation-corrected but not an additive decomposition**: the
  residual over strata uses a different (within-stratum) null, which is why it
  can exceed the total Delta.
- **H_word is not a valid discriminator** at this sample size (resampling bias,
  Section 5); h2 is.

## Next test

1. **Richer position model**: five classes (first, second, middle, penultimate,
   last) plus a paragraph-initial flag, generated the same way. If the residual
   persists, position is fully exonerated.
2. **Conditional null on the previous word's class**: draw w_{i+1} from
   P(word | position, suffix class of w_i). This tests whether the residual is
   local class-level agreement (e.g. matching suffix families) or something
   deeper.
3. **Stratum-specific residual analysis** with suffix classes: which
   transitions (e.g. -dy -> qo-, -aiin -> daiin) carry the middle -> middle
   dependence.

## Files

- `PRE-REGISTRATION.md` - registered design and thresholds.
- `src/corpora.py` - corpus loading (C4 rules); `src/ivtff.py` - IVTFF parser.
- `src/vstats.py` - glyph parsing, MI, entropy, permutations.
- `src/g3.py` - generators, statistics, strata, bootstrap/half-sampling.
- `src/check_position_nmi.py` - position-grammar validation.
- `src/summarize.py` - pre-registered verdicts.
- `data/results_main.json`, `data/results_full.json`,
  `data/position_nmi_check.json` - all numbers above; `data/run_*.log` - run logs.
