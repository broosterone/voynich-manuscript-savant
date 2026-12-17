# C6 - Transcription robustness of the three strongest text findings

Workstream C6, wave 4, Voynich assault, 2026-12-16. Folder: `wave4/c6-robustness/`.
Pre-registration: `PRE-REGISTRATION.md`, written before any of the three robustness
statistics was computed. No word is assigned a meaning anywhere.

## Question

Do the three strongest text findings of waves 2-3 survive (a) a change of
transcription and (b) order permutations?

- **F1** line-end register effect (B6): suffix class depends on position in line.
- **F2** within-line word dependency (E1): last glyph of a word predicts the first glyph of the next word.
- **F3** section vocabulary profiles (B5): sections have distinctive vocabularies.

Pre-registered rule: a finding is robust if it replicates in IT at the same
threshold and survives the order permutation (line shuffling for F1/F2, random
page order for F3). GC (v101) is a third transcription, reported separately.

## Data

Shared read-only files in `tmp/voynich-2026-12-16/`: `ZL3b-n.txt` (EVA-, md5
1b9c653b...), `IT2a-n.txt` (EVA-T, md5 0e7b3a6a...), `GC2a-n.txt` (v101, md5
0f61fb8a...). Controls in `wave2/e1-bounds/data/`: Latin prose (Gutenberg #218),
Naibbe ciphertext and the Timm-style self-citation generator. Section map S1
from `wave3/b5-sections/data/section_map.csv`.

| corpus | kept tokens | notes |
|---|---|---|
| ZL | 38,623 | lowercased EVA- |
| IT | 37,759 | lowercased EVA-T |
| GC | 40,283 | v101, case preserved |

Tokens containing `?` or an `@NNN` high-ascii reference are dropped from all
tests; every remaining character must belong to that transcription's alphabet.

## Method

### The v101 equivalence table

No textual v101-EVA correspondence is published: the voynich.nu tables are
images (downloaded to `data/v101a_RZ.gif`, `v101b_RZ.gif`), and the v101 font in
`data/v101.ttf` carries only generic glyph names. The table was therefore
*learned* from the parallel text: on the 5,366 loci shared by ZL and GC, loci
with equal clean token counts (3,405) give token pairs; pairs seen >= 3 times
(1,019 distinct) are aligned with a merge-aware monotone alignment in which one
v101 character may consume 0-3 EVA glyphs; the dominant correspondence per
character is tabulated.

Result: `data/v101_equivalence_table.csv`, 54 entries (28 confident, 3
ambiguous, 23 rare). The essential alphabet:

| v101 | EVA | support | share | | v101 | EVA | support | share |
|---|---|---|---|---|---|---|---|---|
| o | o | 8,085 | 0.99 | | 2 | sh | 1,077 | 1.00 |
| 9 | y | 5,402 | 0.87 (ambig.) | | 7 | d | 738 | 0.91 |
| a | a | 4,601 | 0.99 | | C | e | 791 | 1.00 |
| c | e | 4,008 | 1.00 | | n | in | 627 | 0.98 |
| 1 | ch | 3,614 | 1.00 | | s | s | 587 | 0.95 |
| 8 | d | 3,312 | 0.93 | | K | cth | 362 | 1.00 |
| h | k | 3,457 | 1.00 | | H | ckh | 306 | 1.00 |
| e | l | 3,350 | 0.99 | | p | m | 265 | 1.00 |
| 4 | q | 2,191 | 1.00 | | A | o | 62 | 0.71 (ambig.) |
| y | r | 2,089 | 0.99 | | m | iin | 1,635 | 0.99 |

Validation (same loci, token-to-token): ZL vs IT - the reference ceiling for two
EVA transcriptions - agrees exactly on 47.9% of token lists with mean token Dice
0.8546. GC converted through the table agrees with ZL exactly on 30.9% with Dice
0.7882, and with IT on 28.1% with Dice 0.7710 (`data/v101_map_validation.json`).
The mapped GC is therefore somewhat noisier than an EVA transcription but far
from random; the residual loss is concentrated in genuinely ambiguous merges
(`9` = y/ey, `8` = d/e, `C` = e/ee, `A` = o/a).

### The three tests (all thresholds pre-registered)

- **F1**: suffix class (edy dy aiin ey ol ar al or in other) x position (first,
  second, middle, penult, last) on prose lines with >= 5 tokens; Cramer V and
  NMI; 1,000 global word shuffles as control. GC classes are read off the mapped
  EVA string.
- **F2**: adjacent word pairs; A = last glyph of w_i, B = first glyph of
  w_{i+1}; Delta = I(A;B) - mean over 999 within-line permutations of B; the
  E1 controls rerun from the same files.
- **F3**: Monroe informative-Dirichlet log-odds (a0 = 1000) per section-word
  pair (c_w >= 25, y_sw >= 5), page-shuffle null, p < 0.01 and |z| >= 3 and BH
  q < 0.05. GC uses native v101 words (no mapping needed) and, secondarily,
  mapped EVA words for the cross-transcription correlation.

Permutation designs: line-order shuffle (F1/F2, must be invariant because the
statistics are line-local) plus a destructive within-line word shuffle (must
collapse); random page order with fixed section sizes (F3, 1,000 permutations,
the label sequence re-assigned to shuffled pages).

## Results

### Robustness table (the deliverable)

| finding | ZL (original) | IT | GC | IT replicates? | order permutation | verdict |
|---|---|---|---|---|---|---|
| F1 line-end register | V = 0.1130, NMI = 0.0118, N = 33,180 | V = 0.1217, NMI = 0.0135 | V = 0.1039 (mapped), NMI = 0.0102 | **yes** (>= 0.10, > shuffle max 0.0228) | line order: contingency table exactly identical; V differs only by float rounding (2.4e-07) | **robust** |
| F2 within-line dependency | Delta = 0.1805 bits | Delta = 0.1657 bits | Delta = 0.2063 bits (mapped); 0.2129 (native) | **yes** (>= 0.10 and > Latin + 0.05) | line order: max |dDelta| = 0.00046 bits <= 0.005 MDE | **robust** |
| F3 section vocabulary | 183 significant / 734 tested | 189 / 705; Spearman 0.878-0.989 | 199 / 705 (native); 180 / 779 (mapped), Spearman 0.925-0.974 | **yes** (rho >= 0.7, no sign reversal) | page order: 183-199 significant vs permutation max 16-33 | **robust** |

All three findings pass the pre-registered rule. Details and counterweights
follow.

### F1 - line-end register

| corpus | V | chi2 | N | NMI | shuffle max | within-line shuffle (mean / max) | replicates |
|---|---|---|---|---|---|---|---|
| ZL | 0.1130 | 1694.9 | 33,180 | 0.0118 | 0.0228 | 0.0197 / 0.0260 | yes |
| IT | 0.1217 | 1944.0 | 32,832 | 0.0135 | 0.0228 | 0.0198 / 0.0243 | yes |
| GC mapped | 0.1039 | 1505.9 | 34,889 | 0.0102 | 0.0231 | 0.0194 / 0.0247 | yes (thin margin) |
| GC native | 0.0157 | 34.3 | 34,910 | 0.0564 | 0.0150 | 0.0071 / 0.0117 | not a valid test |

The GC-native row is *not* a fair test and is reported only for completeness:
the suffix classes are defined by EVA strings, which do not exist in the v101
alphabet; the mapped row is the valid GC replication. The ZL value differs from
B6's 0.1127 only through token-cleaning details (B6 N = 33,243, here 33,180).
The GC margin over the 0.10 floor is thin (0.1039); the mapped string carries
the documented ambiguity, which can only dilute the effect, so a true effect of
the ZL size would be expected to land at or above the floor as observed.

### F2 - within-line dependency

| corpus | pairs | Delta (bits) | normalised | permutation p |
|---|---|---|---|---|
| ZL | 33,275 | 0.1805 | 0.0735 | 0.001 |
| IT | 32,566 | 0.1657 | 0.0687 | 0.001 |
| GC mapped | 34,911 | 0.2063 | 0.0813 | 0.001 |
| GC native | 34,941 | 0.2129 | 0.0725 | 0.001 |
| Latin prose | 18,395 | 0.0319 | 0.0097 | 0.001 |
| Naibbe cipher | 79,243 | 0.0043 | 0.0017 | 0.001 |
| Timm-style generator | 32,718 | 0.0055 | 0.0015 | 0.001 |

The E1 control values are reproduced to the third decimal (Latin 0.0319 vs
0.0318, Naibbe 0.0043, Timm 0.0055), which validates this reimplementation.
GC shows the same Voynich-scale dependency as ZL/IT - in fact slightly higher -
and 6.5x Latin and 37-48x the generators. The mapped and native values agree,
so the result is not an artefact of the equivalence table.

### F3 - section vocabulary

| corpus | pages | tokens | types | tested | significant | share p<0.01 | page-perm max | page-perm mean |
|---|---|---|---|---|---|---|---|---|
| ZL | 218 | 35,532 | 7,567 | 734 | 183 | 0.300 | 17 | 1.10 |
| IT | 217 | 34,732 | 7,571 | 705 | 189 | 0.314 | 16 | 1.12 |
| GC mapped | 218 | 37,095 | 6,677 | 779 | 180 | 0.270 | 33 | 1.13 |
| GC native | 218 | 37,124 | 8,974 | 705 | 199 | 0.323 | 20 | 1.29 |

Per-section significant counts (ZL / IT / GCnative): biological 67 / 69 / 69,
recipes 89 / 92 / 96, pharmaceutical 18 / 19 / 15, astronomical 4 / 3 / 4,
cosmological 5 / 6 / 11, herbal 0 / 0 / 4. Spearman of delta vs ZL: IT
0.878-0.989, GC mapped 0.925-0.974. Every top-10 ZL word that is testable in IT
or GC keeps the same sign (IT 53/53, GC 52/52 across sections).

The page-order permutation is passed with a wide margin in every transcription:
the observed count (183-199) is 5.5-12x the largest count ever produced by 1,000 random page orderings (16-33; mean ~1.1), at the same thresholds.

## Deviations from the pre-registration (all reported, none silent)

1. **Line-order float threshold.** The pre-registration demanded
   |V_perm - V_obs| <= 1e-12. The observed maximum is 2.4e-07 because chi-square
   is accumulated in a different order after permuting lines. The contingency
   tables themselves are *exactly identical* (integer check, all corpora), so the
   literal rule failed only through floating-point summation order; the check
   passes in substance. F2's line-order differences (<= 0.00046 bits) are
   Monte-Carlo noise of the 99-permutation mean, within the 0.005 MDE.
2. **F1 destructive control.** The pre-registered 'must fall below V = 0.02'
   holds for the mean (0.0197) but not for every one of 100 reps (max 0.0260):
   the shuffle noise floor itself spans 0.016-0.026 at this N. The effect drops
   from 0.113 to the floor (5.7x), which is the intended conclusion.
3. **F3 counts vs B5.** B5's REPORT states 834 tested and 205 significant for
   ZL; recomputing from B5's own stored counts (`counts_zl.json`, `section_map.csv`)
   gives 734 tested, exactly as here. The difference is in B5's reporting, not in
   this pipeline. B5's stored q-values also imply a BH over a much smaller
   effective set than its 188 tested herbal pairs. The robustness verdict does
   not depend on these counts (it rests on Spearman and the permutation test).
4. **BH resolution.** With 1,000 permutations the smallest attainable p is
   0.000999; in a section with m tested pairs BH can only declare words when
   enough p-values tie at the floor. This is why herbal has 0 significant words
   here despite 5% of its pairs at p < 0.01, and it applies equally to all
   transcriptions.

## Limitations

- The equivalence table is derived from the text, not published; 3 entries are
  flagged ambiguous and 23 rare. Cross-transcription word matching through it is
  approximate (Dice 0.79 vs the 0.85 ZL-IT ceiling). GC counts are indicative,
  not exact.
- The three files transcribe the *same* manuscript, so 'replication' tests
  transcription convention and segmentation, not the reality of the underlying
  pattern. It is a robustness check, not independent evidence.
- Line-order permutation is mathematically an invariance check for line-local
  statistics; the informative part is the destructive control that follows it.
- The page-order permutation keeps the section sizes and the page token
  vectors; it does not test alternative section boundaries (B5's S2 map already
  showed the small cosmological section is boundary-sensitive).
- Section is confounded with Currier language and hand (B5); nothing here
  separates them.
- GC case is meaningful in v101; case-folding would change a few counts.

## Next test

1. Recover the published v101 tables from the GIF images (OCR or manual entry)
   and replace the learned table with a documented one; the two can be compared
   entry by entry.
2. Adjudicate the ambiguous entries (`9`, `8`, `A`, `C`) against the Yale scans.
3. Repeat F1-F3 on STA or any further independent transcription.
4. Within-language section control (B5 next test 1) to see whether section adds
   anything beyond Currier A/B.

## Outputs and reproduction

`PRE-REGISTRATION.md`, `REPORT.md`; `src/ivtff.py` (shared parser),
`src/load_corpora.py`, `src/c6lib.py`, `src/learn_v101_map.py`, `src/export_map.py`,
`src/f1_line_end.py`, `src/f2_dep.py`, `src/f3_sections.py`, `src/f3_sign_check.py`,
`src/f1f2_supplement.py`; `data/` holds `lines_all.json`, the equivalence table,
validation JSONs and `f1_line_end.json`, `f2_dep.json`, `f3_sections.json`,
`f3_sign_check.json`, `f1f2_supplement.json`.

```bash
cd wave4/c6-robustness
python3 src/load_corpora.py
python3 src/export_map.py
python3 src/f1_line_end.py
python3 src/f2_dep.py
python3 src/f3_sections.py
python3 src/f3_sign_check.py
python3 src/f1f2_supplement.py
```

Seeds: 20261216 (F1/F2/F3 main), 20261217 (supplement). numpy/scipy only.
