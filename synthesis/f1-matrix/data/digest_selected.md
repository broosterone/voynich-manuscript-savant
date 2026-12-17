# P 17-signature - the 17-signature bench of PR #8, applied to ZL, IT and four controls
## Results

### 17 signatures, primary layout (`zl`)

| signature | ZL | IT | LATIN | ITALIAN | NAIBBE | TIMM | control range | verdict |
|---|---|---|---|---|---|---|---|---|
| 1_immed_rep_ratio | 3.735 | 2.667 | 0.068 | 0.255 | 0.397 | 154.5 | [0.068, 154.5] | no |
| 2_adj_edit12_excess_pp | 3.97 | 3.43 | -0.52 | -3.56 | -0.29 | 20.68 | [-3.56, 20.68] | no |
| 3_intra_line_seam_bits | 0.1888 | 0.1475 | 0.0317 | 0.0638 | 0.0063 | 0.0097 | [0.0063, 0.0638] | **discriminative** |
| 4a_post_break_q_after_y | 0.1299 | 0.1971 | 0.0 | 0.0 | 0.1746 | 0.0247 | [0.0, 0.1746] | no |
| 4b_pre_break_len_diff | -4.935 | -5.071 | -6.045 | -4.631 | -5.272 | -5.748 | [-6.045, -4.631] | no |
| 5_line_start_dys_rate | 0.4345 | 0.2574 | 0.127 | 0.1844 | 0.2239 | 0.2377 | [0.127, 0.2377] | suggestive |
| 6a_full_line_last_len_diff | -0.366 | -0.05 | -0.173 | 0.172 | -0.005 | 0.2 | [-0.173, 0.2] | no |
| 6b_line_end_m_rate | 0.1612 | 0.0266 | 0.1477 | 0.0016 | 0.0465 | 0.1362 | [0.0016, 0.1477] | no |
| 7_peeled_core_lag1_bits | 0.042 | 0.0317 | 0.0039 | 0.0366 | 0.0057 | 0.0216 | [0.0039, 0.0366] | no |
| 8_mean_word_len | 4.957 | 5.069 | 6.004 | 4.65 | 5.279 | 5.761 | [4.65, 6.004] | no |
| 9_char_cond_entropy_bits | 2.1128 | 2.1037 | 3.291 | 3.1304 | 2.0985 | 3.2369 | [2.0985, 3.291] | no |
| 10_type_token_ratio | 0.3492 | 0.3569 | 0.4295 | 0.3618 | 0.3707 | 0.6536 | [0.3618, 0.6536] | suggestive |
| 11_hapax_type_share | 0.7029 | 0.7027 | 0.691 | 0.7281 | 0.6722 | 0.7343 | [0.6722, 0.7343] | no |
| 12a_hollow_mid_6_20_share | 0.2444 | 0.2226 | 0.2059 | 0.1918 | 0.1219 | 0.083 | [0.083, 0.2059] | suggestive |
| 12b_core_gt20_share | 0.308 | 0.3106 | 0.2132 | 0.344 | 0.3744 | 0.0138 | [0.0138, 0.3744] | no |
| 13_hapax_mid_to_edge_ratio | 0.577 | 0.989 | 1.032 | 0.934 | 1.124 | 0.938 | [0.934, 1.124] | no |
| 14_cross_half_type_exist | 0.3717 | 0.3707 | 0.4025 | 0.3569 | 0.4561 | 0.3613 | [0.3569, 0.4561] | no |

"suggestive" = outside the control range for both ZL and IT, but at least one
control's bootstrap CI overlaps. Pass counts (Voynich value inside the
control range): **ZL 9/17, IT 12/17**.

### 17 signatures, natural layout (`natural`)

| signature | ZL | IT | LATIN | ITALIAN | NAIBBE | TIMM | control range | verdict |
|---|---|---|---|---|---|---|---|---|
| 1_immed_rep_ratio | 3.735 | 3.231 | 0.0 | 0.246 | 0.097 | 81.2 | [0.0, 81.2] | no |
| 2_adj_edit12_excess_pp | 3.97 | 4.82 | -0.35 | -3.43 | -0.35 | 24.19 | [-3.43, 24.19] | no |
| 3_intra_line_seam_bits | 0.1888 | 0.1576 | 0.0407 | 0.0767 | 0.0047 | 0.0084 | [0.0047, 0.0767] | **discriminative** |
| 4a_post_break_q_after_y | 0.1299 | 0.1418 | 0.0 | 0.0 | 0.2174 | 0.0278 | [0.0, 0.2174] | no |
| 4b_pre_break_len_diff | -4.935 | -5.067 | -5.842 | -4.517 | -5.239 | -5.6 | [-5.842, -4.517] | no |
| 5_line_start_dys_rate | 0.4345 | 0.4637 | 0.1213 | 0.1818 | 0.2763 | 0.1627 | [0.1213, 0.2763] | **discriminative** |
| 6a_full_line_last_len_diff | -0.366 | -0.386 | 0.364 | 0.252 | -0.154 | 0.038 | [-0.154, 0.364] | suggestive |
| 6b_line_end_m_rate | 0.1612 | 0.1778 | 0.1667 | 0.0 | 0.0066 | 0.0923 | [0.0, 0.1667] | no |
| 7_peeled_core_lag1_bits | 0.042 | 0.0393 | 0.0096 | 0.0449 | 0.0114 | 0.0279 | [0.0096, 0.0449] | no |
| 8_mean_word_len | 4.957 | 5.073 | 5.999 | 4.587 | 5.237 | 5.65 | [4.587, 5.999] | no |
| 9_char_cond_entropy_bits | 2.1128 | 2.1065 | 3.2846 | 3.1298 | 2.1073 | 3.2458 | [2.1073, 3.2846] | no |
| 10_type_token_ratio | 0.3492 | 0.3574 | 0.4291 | 0.3542 | 0.3742 | 0.6542 | [0.3542, 0.6542] | no |
| 11_hapax_type_share | 0.7029 | 0.6965 | 0.698 | 0.7238 | 0.6772 | 0.7272 | [0.6772, 0.7272] | no |
| 12a_hollow_mid_6_20_share | 0.2444 | 0.2399 | 0.2123 | 0.1972 | 0.1372 | 0.0753 | [0.0753, 0.2123] | suggestive |
| 12b_core_gt20_share | 0.308 | 0.2979 | 0.2137 | 0.3553 | 0.3579 | 0.0152 | [0.0152, 0.3579] | no |
| 13_hapax_mid_to_edge_ratio | 0.577 | 0.586 | 0.766 | 0.819 | 1.397 | 0.826 | [0.766, 1.397] | **discriminative** |
| 14_cross_half_type_exist | 0.3717 | 0.3637 | 0.3935 | 0.3597 | 0.4656 | 0.3614 | [0.3597, 0.4656] | no |

Pass counts: ZL 11/17, IT 10/17.

### Which signatures are discriminative

- **Robust across both layouts: only 3 (`intra_line_seam_bits`).** ZL 0.1888
  and IT 0.1475-0.1576 against a control maximum of 0.0638-0.0767 (Italian).
  ZL is 6/6 (highest) and IT 5/6 in both layouts; the nearest control is
  Italian, still 2.0-3.0x lower. The within-line last-glyph -> first-glyph
  dependency is the one signature of the 17 that survives every control.
- **Layout-dependent:** 5 (`line_start_dys_rate`) is discriminative only in
  the natural layout (CIs overlap NAIBBE/TIMM in the primary layout);
  13 (`hapax_mid_to_edge_ratio`) only in the natural layout (it is driven by
  ZL's 0.577 vs IT's 0.989 disagreement, and in the primary layout the CIs
  overlap all controls).
- **Suggestive in the primary layout:** 5, 10, 12a (outside the control range
  for both transliterations but CI-overlapping).
- **Currier B secondary check** (ZL_B layout, no bootstrap; `data/currier_b.json`):
  range rule holds for 3, 4a, 9, 10, 12a; pass counts ZL_B 7/17, IT_B 12/17.
  Signature 9 becomes discriminative there (ZL_B 2.004, IT_B 2.008 vs control
  minimum 2.095), because Currier B has lower character entropy than A.

### Where the Voynich falls

- On 3, 5, 12a and (primary only) 7 the Voynich is at or near the **top** of
  the six-corpus order; on 6a, 10 and 13 it is at the **bottom**.
- It is **not** separable on the classic low-entropy signature 9:
  NAIBBE reaches 2.0985-2.1073, statistically indistinguishable from
  ZL (2.1128) and IT (2.1037-2.1065); Latin, Italian and Timm are 1.0-1.2 bits
  higher. The verbose homophonic cipher reproduces the Voynich's character
  entropy, and only that.
- It is **not** separable on the repetition signatures 1-2 either, but in the

# P position-key retry - REPORT
## 4. Results

### 4.1 Synthetic control (2 000 Latin words)

| key | positions N>=100 | S1 exact | positions 30-99 | S1 exact | min margin (bits) |
|---|---|---|---|---|---|
| POS_K1 | 11 | **11/11** | 2 | 2/2 | 195.7 |
| POS_K2 | 11 | **11/11** | 2 | 2/2 | 195.7 |
| NEG_ID | 11 | 11/11 | 2 | 2/2 | 195.7 |

The median margin at N>=100 is 2 096 bits; the true shift is rank 0 at every position with
N>=100 (rank 1 only at N = 6 and 2). N_p = 2000, 1981, 1725, 1504, 1317, 1094, 843, 595,
427, 265, 152 for p = 0..10. S2 (position-specific model) is also exact 11/11.

**The control PASSES (C1 and C2).** The three controls have identical margins, as expected
by shift equivariance of the solver.

Implementation note: the first execution had an indexing bug that made q uniform (all
margins zero). It was fixed before the recorded run; no design element or threshold changed.

### 4.2 ZL (conditional stage, run because C1 passed)

| mapping | G (bits) | null median | null p95 | p | held-out (bit/letter) | pre-registered verdict |
|---|---|---|---|---|---|---|
| freq-rank (primary) | 34.87 | 58.58 | 98.75 | 0.851 | 1.18e-4 | **negative** |
| alphabetical (robustness) | 625 746.4 | 522 248.3 | 523 601.0 | 0.0050 | 3.685 | numerically positive, not evidentiary |

With the primary mapping the observed gain is *below* the median of the shuffled null: the
solver gains more on structureless text than on ZL. The recovered key is the identity at 12
of 16 positions (non-zero only at p = 11, 12, 13, 15, where N_p is small). The held-out gain
is 1.18e-4 bit/letter, two orders of magnitude below the 0.01 threshold. **ZL verdict:
negative.**

The alphabetical mapping is deliberately arbitrary, and it flips the outcome: every position
gets a non-zero shift and both numerical criteria are met. This is the expected signature of
Voynichese's strong positional structure being absorbed by 16 free shift parameters under a
mismatched alphabet, not of a key: the two mappings disagree, so the statistic is not
mapping-invariant and cannot identify a key. The pre-registered primary mapping governs, and
the robustness check fails.


# Q65 - Independent palaeography of the discriminating loci
## Results

### 1. Cross-transcription loci

| Quantity | Value |
|---|---:|
| Matched lines | 4,572 |
| Aligned token pairs | 34,129 |
| Identical | 30,679 (89.9 %) |
| Different | 3,450 (10.1 %) |
| Unpaired tokens (one side only) | 1,736 |
| Candidate discriminating loci | 5,964 (17.5 %) |
| - unequal pairs | 3,450 |
| - ambiguous but identical pairs | 2,514 |

Markup census: ZL has 671 alternatives, 357 uncertain readings, 94 unknown
signs, 2,473 uncertain spaces (comma) and 750 gaps; IT has 148 unknown signs
and 785 gaps and no alternative/uncertain/comma markup. A direct count of the
ZL constructs gives 676 [a:b] alternatives of 165 distinct types (the token
pipeline records 671; the two counts differ by five and are reported as-is).

The 5,964 candidates are the operational size of the palaeographic workload
if every discriminating locus were examined. It is a lower bound: the 1,736
unpaired tokens are excluded by the pre-registered candidate rule. The pages
with most candidates are f75r (93), f111r (90), f111v (79), f76r (78) and
f86v6 (78).

### 2. Where the letterforms disagree

The 3,450 unequal pairs contain 5,901 glyph operations: 1,881 substitutions,
2,207 insertions and 1,813 deletions, i.e. 1.71 operations per unequal pair.
The substitutions form 132 distinct unordered glyph pairs. The 7 most frequent
pairs cover 61.6 % of all substitutions:

| Pair | Count | Share | Cumulative | Example (ZL/IT) |
|---|---:|---:|---:|---|
| a/o | 490 | 26.1 % | 26.1 % | f100r.15.6 dareu/dorean |
| r/s | 235 | 12.5 % | 38.5 % | f101r.4.16 dairin/daisin |
| ch/e | 128 | 6.8 % | 45.4 % | f100r.14.9 ykeeeo/ykecho |
| k/t | 100 | 5.3 % | 50.7 % | f101r.3.3 qokol/qotol |
| o/y | 86 | 4.6 % | 55.2 % | f101r.3.4 shey/sheo |
| ch/sh | 61 | 3.2 % | 58.5 % | f100r.13.7 deeomchol/deeamshol |
| e/o | 58 | 3.1 % | 61.6 % | f102r2.17.9 choky/cheky |

H1 (concentration) is supported: six glyphs - o, a, e, r, s, ch - cover 80 %
of the substitution events (pre-registered threshold <= 10), and the ranking
is stable across halves (Spearman rho = 0.971, p = 5.7e-19, 30 glyphs).

The ZL transcriber's own alternatives, which are independent of the ZL/IT
comparison, name nearly the same contrasts: o:a 95, s:r 57, a:o 52, r:s 36,
o:y 23, y:o 19, ch:ee 14, g:m 14, a:y 12, ee:ch 11, t:k 9. The uncertain
readings are dominated by gallows groups: ikh 32, cthh 26, ith 24, ckhh 24,
ch' 22, ck 21, ct 17 (397 constructs, 104 types).

### 3. v101: how much letterform detail EVA collapses

GC (v101) uses 76 distinct symbols (158,629 instances, entropy 4.156 bits,
top-20 share 95.3 %, no singletons) against 31 EVA glyphs on the same lines
(157,073 instances, entropy 3.881 bits). The alphabet ratio is 2.45.

H3 was stated as two clauses: more symbol types, and more symbols per token.
The first holds; the second does not. v101 has 3.891 symbols per token against
4.458 EVA glyphs per token (ratio 0.873): it distinguishes more variant forms
but merges some EVA composites (e.g. ch as one symbol).

An exploratory mapping (index-paired words in equal-count lines, 76,381 mapped
symbol pairs) is strongly interpretable: for the 50 v101 symbols with at least
20 observations, the weighted share of pairs going to one majority EVA glyph is
95.5 %, against 32.9 % for a page-shuffled pairing. The median EVA glyph is
written with 3 distinct v101 symbols (>= 5 % share each); the maximum is e with
15, then r, s, sh with 8, h 7, m 6. This is the best textual estimate of how
much allographic detail EVA merges - but it cannot separate a true allograph
from a transcription error or a different segmentation convention.

### 4. Register proxies

Currier A pages: 114 pages, 10,954 aligned tokens, 10.99 % disagreement.
Currier B pages: 81 pages, 22,243 tokens, 9.11 %. Difference 1.88 points,
two-sided permutation p = 0.0001 (10,000 label shuffles).

H2 is not supported: the pre-registered rule required p <= 0.01 and an

# Q18 - Space above a first line: does the `p f` choice follow the moving end of the previous paragraph?
## Results

### Primary

| corpus | sites | S_obs | permutation mean (sd) | p | sextiles positive | leave-one-out |
|---|---:|---:|---:|---:|---:|---|
| ZL | 2,185 | **146.36** | 96.32 (8.32) | **0.00005** (0/19,999) | 6/6 | all positive |
| IT | 2,227 | **137.97** | 88.48 (8.13) | **0.00005** (0/19,999) | 6/6 | all positive |

The pre-registered decision is **SUPPORTED** for ZL, and the same verdict holds
for IT. The permutation mean is not zero because even a random endpoint keeps
the within-line position gradient of `p f`; the test asks whether the actual
endpoint aligns with the `p f` positions better than a random one. The score is
not carried by a few lines: the top 10 lines give 17% of the total, and removing
the top 5 leaves 132.7 (ZL) and 124.4 (IT); 167 of 435 lines (75% of the 224
lines with contrast) contribute positively.

### Controls

| control | ZL | IT |
|---|---|---|
| displacement, previous paragraph end | S = 84.3, p = 0.92 | S = 72.4, p = 0.97 |
| displacement, next paragraph end | S = 76.5, p = 0.99 | S = 77.9, p = 0.90 |
| margin 0 / 2 / 4 / continuous | all p = 0.0002 (0/4,999) | all p = 0.0002 |
| quire 20 subset (f103-f116) | S = 124.1, p = 0.0001, 6/6 | S = 120.0, p = 0.0001, 6/6 |
| first lines identical in ZL and IT | S = 60.4, p = 0.0001 (165 pairs, 805 sites) | - |

The displacement controls sit at the permutation mean: an endpoint taken from a
neighbouring paragraph carries no information. Every margin and the continuous
version agree. The quire-20 subset - the population of study 146 - gives the
same answer, and so does the subset of first lines whose tokens are identical in
both editions.

### Simulation calibration (pre-registered)

Five hundred new replicates per condition, 999 common permutations, per-line
counts of `p f` held at their observed values (only their placement varies; the
dead zone uses the geometric mean of the two sides).

| condition | positive decisions | rate | required | verdict |
|---|---:|---:|---:|---|
| no effect | 1/500 | 0.2% | <= 2% | pass |
| odds x4 after the end | 492/500 | **98.4%** | >= 80% | pass |
| odds /4 after the end | 0/500 | 0.0% | <= 2% | pass |

The test detects the pre-registered effect with high power and does not fire
without it or with the opposite effect.

### Effect size and form composition (post hoc, not pre-registered)

- Mantel-Haenszel odds ratio, strata = line, `p f` after vs under: **3.60**
  [2.48, 5.05] in ZL, **3.34** [2.29, 4.66] in IT (page bootstrap).
- Raw shares in ZL: `p f` is 17.3% of `k t p f` under the line above, 35.7%
  after the end; over all P0 lines it is 8.3%. The first line is therefore
  enriched even under the previous line (a paragraph-start convention or word
  choice), and the endpoint-following is an additional effect. If the after
  sites had the under rate, the first-line share would be about 17%, so the
  endpoint mechanism accounts for roughly half of the first-line excess over
  the global rate (indicative decomposition only).
- The shift is not specific to one-legged forms: `t` among `k t` rises from
  34.1% under to 48.8% after (MH OR 1.33 [1.04, 1.70]), while the `p f` effect is
  much larger. This is consistent with a general preference for narrower forms
  in the cleared zone, not with an exclusively one-legged ornament.
- Excluding the first 1, 2 or 3 tokens of the line leaves the effect at
  p = 0.0002 each time (S = 146.4, 124.6, 98.3 in ZL; 138.0, 117.8, 90.6 in IT).
- Within-page correlation between E and the first-line width is 0.08 (ZL) /
  0.10 (IT); adjusting E by the pooled within-page slope leaves S = 145.0 (ZL) /
  135.9 (IT), both p = 0.0002.


# Q31 · Why `ee` and `dy` co-occur less than expected
## Results

### 1. Replication (exact)

| reading | groups | strata | informative | e_y | e_dy | ee_y | ee_dy | theta | 99% CI | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| IT | 1954 | 333 | 125 | 217 | 594 | 588 | 555 | **0.452** | 0.324-0.626 | 1.5e-10 |
| ZL | 1895 | 334 | 122 | 207 | 577 | 568 | 543 | **0.427** | 0.304-0.598 | 2.3e-11 |
| same | 1126 | 274 | 84 | 115 | 351 | 313 | 347 | **0.478** | 0.300-0.755 | 2.3e-05 |

Per context (IT): ok 0.390, ot 0.354, qok 0.474, qot 0.725; ZL: 0.339, 0.386, 0.444, 0.643. All raw odds ratios are below 1, and `e_y` is the smallest cell in all four contexts. Variety A is uninformative (144 targets, 79 strata, **one** informative stratum, theta = 0 to a CI ending at 39.8); the result is a Currier B statement (B: 0.457 IT). Decision R: **replicated**.

### 2. H - hand habits

| reading | hand 2 | hand 3 | hand 5 | homogeneity 2 vs 3 |
|---|---|---|---|---|
| IT | 0.470 (0.284-0.769), p = 6e-5, n = 867 | 0.447 (0.281-0.703), p = 3e-6, n = 897 | 0.481 (0.032-5.24), n = 50 | delta = 0.051, **p = 0.84** |
| ZL | 0.442 (0.263-0.732) | 0.435 (0.269-0.695) | 0.299 (0.022-2.50) | delta = 0.015, **p = 0.96** |
| same | 0.471 (0.235-0.918) | 0.493 (0.253-0.944) | 0.414 (0.001-29.3) | delta = -0.047, **p = 0.90** |

Hand 1 (128 targets) has one informative stratum and no power; hand 4 and unknown-hand pages are too small. Hands 2 and 3 carry 90% of the data and show the same association. Decision H: **hand habits do not explain**.

### 3. S - available space

| reading | N1 (R <= 10) | N2 (11-24) | N3 (R >= 25) | N1 vs N3 | length vs R |
|---|---|---|---|---|---|
| IT | 0.538 (0.210-1.299), n = 457 | 0.548 (0.284-1.039), n = 625 | **0.403 (0.234-0.681)**, p = 5e-6, n = 872 | p = 0.48 | rho = -0.004, p = 0.91 |
| ZL | 0.381 (0.134-0.984) | 0.527 (0.268-1.016) | **0.382 (0.222-0.645)**, p = 1e-6 | p = 1.00 | rho = -0.032, p = 0.28 |
| same | 0.510 (0.120-1.894) | 0.673 (0.268-1.658) | 0.474 (0.210-1.023) | p = 0.92 | rho = 0.033, p = 0.18 |

The association is present in every space bin and is significant where there is the most space left (N3), with no heterogeneity across bins and no coupling between word length and remaining space. Together with Q28's bound (at most 24-58% of the deficit could be boundary shortening), available space is not the origin. Decision S: **space does not explain**.

### 4. L - length

**L0.** Within the 2x2 table the interaction is exactly the second difference of the log length preference at L = 6, and any 2x2 table can be fitted by some preference. Length is therefore not identifiable from the sixteen forms alone.

**L1 curvature ladder** (99% CI):

| reading | kappa(5), start o | kappa(6), start qo | kappa(7), ee/eee at qo | spread |
|---|---|---|---|---|
| IT | -0.99 (-1.55, -0.45) | -0.68 (-1.10, -0.27) | -2.21 (-4.56, -0.61) | 1.53 |
| ZL | -1.02 (-1.60, -0.45) | -0.75 (-1.18, -0.33) | -2.20 (-4.56, -0.59) | 1.45 |
| same | -0.78 (-1.63, 0.05) | -0.72 (-1.29, -0.16) | -2.65 (-8.05, -0.31) | 1.93 |

The first two points are mutually consistent (a single curvature near -0.8 would reproduce the 0.45 odds ratio); the third is far more negative (7 `eee_dy` events; theta = 0.11, p = 1e-4). Decision L1: **refuted as a smooth (constant-curvature) preference** - spread > log 2 in all three readings.

**L2 external plausibility** (declared non-decisive in advance): the global word-length distribution has curvature -0.19 (IT) / -0.23 (ZL) at L = 6, well below the ~0.8 required; the k/t + y/dy family alone has -1.04 / -1.08. So the corpus does not show a global length preference of the required sharpness, while the relevant word family does - by construction partly through the effect itself.

### 5. G - context (descriptive)

For the whole k/t family, the e/ee count ratio varies from 0 (`ey`, 0/61) to 4.4 (`ol`, 149/34); `dy` is mid-range (594/555 = 1.07) and `y` is among the most `ee`-preferring (217/588 = 0.37); `ody` 2.5, `or` 2.1, `o` 0.5, `d` 0.46. The `ee`/`dy` association is thus one instance of a general ending-specific e/ee preference rather than an isolated anomaly of `dy`.

## Verdict

Pre-registered decisions: R replicated; H **do not explain**; S **do not explain**; L1 **refuted as a smooth preference**. By the pre-registered rule, Q31 is **CLOSED-NOT-EXPLAINED-BY-MECHANICS**: the association is a form-specific correspondence, not an artifact of available space, hand habits or a smooth length preference, and no value hypothesis is implied.

Caveat, stated in the report: kappa(7) rests on 7 events and may mix a different morpheme class, so the refutation covers the constant-curvature model only. A non-smooth length preference is not excluded. What is missing to fully close the length component: an independent measurement of the scribe's length preference (or a semantics-independent way to separate length from morphology), and variety A data (144 targets, one informative stratum, no statement possible).


# Q34 - Independently verifiable grouping rules for inflections - REPORT
## 4. Methods (summary)

Full definitions in `PRE-REGISTRATION.md`; code in `src/q34_analysis.py`.

- **Grouping rules** (surface form only): `suf1`, `suf2` (primary), `suf3` (last 1/2/3
  characters), `stem2` (word minus last two characters), `pref2` (first two characters),
  `edit1` (connected components of the edit-distance-1 graph), `suf2-short` (suffix on words
  of at most 8 characters). 12 most frequent classes + OTHER (K = 13), as in our G2 wave.
- **Coverage**: a face is covered by two disjoint axis lists if it contains a member of each
  list; in the wild version an unreadable place can repair at most one axis and at most two
  places are used (S129's protocol). **M22** is the maximum over all 2+2 lists (post-hoc choice
  allowed, exactly as S129 allows it); M11 and M33 are the one-class and three-class analogues
  ("combined notation", "several inflections").
- **Null**: random partition of the same word inventory into 13 blocks with the same block-size
  profile, 200 draws; p = (1 + #{null >= observed})/201.
- **Held-out protocol**: best lists on the 45 fit faces, coverage measured on the 50 check
  faces; null by 199 constant-rank redistributions of words across the 95 faces.
- **Post-hoc robustness** (not pre-registered, labelled as such): frequency-stratified null
  (words permuted among blocks only within frequency strata, preserving each block's token
  mass), and a coarseness sweep K = 6...50.

## 5. Results

### 5.1 Validation

My coverage function applied to S129's published witness for IT-strict/main
(axis 1 = chol, daiin; axis 2 = chor, shol) reproduces the per-face `covered` column of
`support.csv` exactly (95/95 faces) and totals **20/95** for both wild = 0 and wild = 1,
matching S129's published maximum. With the grouping removed (every word its own class) the
value is 20 by construction of the witness. One unreadable place in IT, and the IT sample has
690 word types, matching S129's `audit.json` (words = 690, maximum = 20).

### 5.2 Coverage of class groupings at K = 13

M22 wild = 0 (strict; observed / size-matched null mean / p):

| rule | IT-strict | ZL-strict | ZL-join | ZL-split |
|---|---|---|---|---|
| suf1 | 95 / 94.0 / .39 | 93 / 93.6 / .85 | 93 / 93.9 / .92 | 93 / 93.9 / .92 |
| suf2 | 92 / 92.9 / .89 | 87 / 91.5 / 1.0 | 89 / 92.7 / 1.0 | 88 / 92.4 / 1.0 |
| suf3 | 88 / 86.7 / .43 | 87 / 85.9 / .45 | 88 / 87.2 / .52 | 86 / 86.0 / .61 |
| stem2 | **65 / 37.8 / .005** | **63 / 32.3 / .005** | **63 / 31.8 / .005** | **64 / 38.2 / .005** |
| pref2 | 94 / 92.3 / .24 | 94 / 91.3 / .16 | 94 / 91.7 / .19 | 94 / 92.1 / .20 |
| edit1 | 86 / 94.1 / 1.0 | 84 / 93.8 / 1.0 | 89 / 94.6 / 1.0 | 83 / 93.8 / 1.0 |
| suf2-short | 91 / 91.8 / .81 | 88 / 90.6 / .95 | 90 / 91.4 / .85 | 89 / 91.5 / .97 |

Wild = 1 gives the same ordering (IT: 66 for stem2, p = .005; ZL-strict 86, p = .055; ZL-join
78, p = .005; ZL-split 79, p = .015; every other rule p >= .21 in IT and >= .61 in the three ZL
samples). M33 is saturated at 72-95 (95 for most rules), M11 at 43-94. Full table:
`data/q34_summary_M22.csv`.

**Every class rule covers at least 63/95 faces, i.e. every rule passes S129's threshold of 48.**
So the escape hatch "quality in a termination / several inflections" is formally open: a reader
willing to group forms can always cover the faces. The threshold alone therefore no longer
refutes anything.

### 5.3 Specificity: only stem2 exceeds its matched null, and only in-sample

Against the block-size-matched null, only `stem2` is specific at the pre-registered level
(p <= 0.01) in all four samples (wild = 0: 65 vs 37.8, 63 vs 32.3, 63 vs 31.8, 64 vs 38.2).
`suf1`, `suf2`, `suf3`, `pref2`, `suf2-short` are indistinguishable from random groupings
(p .16-1.0), and `edit1` is *below* its null (p = 1.0): edit-distance components are less
informative than a random partition with the same block sizes.

### 5.4 The threshold loses all power at grouping granularity

The null coverage is the decisive number: at K = 13, a *random* 13-block partition already
covers 92.9 faces on average in IT (suf2's block-size profile), 95.0 in ZL-strict, and 94-95
for M33. The exact matched null stays at 87-90 at **K = 50** (IT-strict, suf2, wild = 0, 5
draws: observed 89, null 87, 88, 87, 90, 90). Only at word level (K = 690) does the maximum
fall to 20. S129's threshold of 48 can therefore discriminate only for groupings with hundreds
of classes - at which point the grouping is no longer a rule but the original word-level test.
The power argument is independent of the manuscript: any grouping coarse enough to rescue the
formula makes the test pass by construction.

### 5.5 Held-out prediction: no rule predicts the check faces

Best 2+2 lists on the 45 fit faces, coverage of the 50 check faces, wild = 1
(fit max / check / null mean / p):

| rule | IT-strict | ZL-strict | ZL-join | ZL-split |
|---|---|---|---|---|
| suf1 | 45/38/39.9/.79 | 45/44/47.7/1.0 | 45/42/45.9/.96 | 45/47/45.8/.37 |
| suf2 | 45/39/38.5/.64 | 45/40/46.1/1.0 | 44/43/44.0/.66 | 45/43/43.9/.69 |
| suf3 | 42/32/36.2/.90 | 45/45/46.1/.79 | 44/42/44.5/.90 | 43/44/43.9/.59 |
| stem2 | 33/32/33.2/.72 | 43/43/46.0/.97 | 39/39/42.9/.98 | 39/39/42.7/.94 |
| pref2 | 44/41/40.7/.54 | 45/46/46.7/.70 | 45/45/46.0/.79 | 45/45/45.6/.73 |
| edit1 | 42/48/49.9/1.0 | 45/49/50.0/1.0 | 44/49/50.0/1.0 | 41/49/50.0/1.0 |
| suf2-short | 45/39/40.0/.74 | 45/40/46.1/1.0 | 44/43/44.7/.79 | 45/45/44.3/.54 |

No rule has a predictive positive: the smallest p is 0.37 (ZL-split suf1) and the stem2 rule,
the only in-sample specific one, has p = 0.71-0.98. The fit maxima are saturated (33-45 of 45)
and the check values are at the redistribution null.

### 5.6 Post-hoc: the stem2 specificity is explained by token mass

A frequency-stratified null keeps each block's token-frequency composition and permutes words
among blocks within frequency strata. Under it, stem2 falls to p = 0.085 (IT) and p = 0.68
(ZL-strict); suf2 p = 0.98, suf3 p = 0.70-0.98, edit1 p = 0.41-0.91. The apparent stem2 signal
in section 5.3 is therefore carried by the unequal token mass of the stem blocks, not by
morphological structure beyond frequency.

## 6. Decision outcomes (pre-registered rules)

- **H-escape empty** (every rule M22 < 48): **rejected** - every rule covers >= 63.
- **H-non-specific** (reaches 48 but p > 0.01 or check p > 0.01): **confirmed for every rule** -
  all rules except stem2 have size-matched p > 0.01; stem2 fails held-out prediction
  (p >= 0.71) and the frequency-stratified null (p >= 0.085).
- **H-specific** (p <= 0.01 and check p <= 0.01): **not confirmed for any rule**.

## 7. What we established instead, what is missing, and why text alone cannot progress

**Established.** (i) S129's escape hatches, operationalized as class groupings, are formally
open but evidentially empty: any grouping of K = 13-50 classes covers most faces, exactly like a
random grouping of the same granularity. (ii) The only in-sample specific rule (shared-prefix
stems) is explained by token frequency and does not predict held-out faces. (iii) The
held-out protocol of S129 gives no predictive positive for any grouping rule. (iv) M11 and
M33 ("combined notation", "several inflections") are even more saturated.

**Missing.** An external anchor that fixes the grouping before interpretation: a known-language
lexicon or paradigm inventory, a datable aligned gloss, a parallel text, or an accepted
decipherment whose grouped forms are then checked on passages not used to build it. S129's own
protocol says it explicitly: a predictive positive would demonstrate a recurring construction,
but *"une équivalence de sens requiert une preuve extérieure"*.

**Why no further progress from text alone.** A text-internal rule can only use distributional
regularities, and these are matched by non-morphological sources: a homophone repertoire
produces perfectly interchangeable "variants" (our Q57 wave measured context interchangeability
of near-variant pairs at 0.050 in ZL and 0.055 in IT, at the level of a calibrated
multi-spelling control, well above Latin/Italian 0.006-0.013); a template generator reproduces
suffix-class grammar (our G2 wave: the suffix transition matrix is indistinguishable from Latin
and Italian prose, while the battery is saturated and non-specific); and any
partition can be chosen post hoc. Conversely, a grouping fine enough to retain the test's power
(K near the word count) is the word-level test that S129 already refuted. There is no
intermediate granularity where the grouping both passes and is falsifiable, and no
text-internal statistic can separate "inflection" from "homophony" or "template" because all
three produce contextually interchangeable forms.

## 10. Conclusion

Q34 cannot be closed by exhibiting an independently verifiable grouping rule: no text-internal
rule of the tested families is specific, predictive and stable at once, and the S129 escape
hatches are only "open" at a granularity where the test has no power. It is closed as a
negative methodological result: any reading that supposes inflections must bring an external
anchor that fixes its grouping, otherwise the grouping is not distinguishable from an arbitrary
post-hoc partition. Files: `PRE-REGISTRATION.md`, `src/q34_analysis.py`,
`src/q34_sweep.py`, `src/q34_strat_null.py`, `src/q34_Kcurve_approx.py`, data in `data/`
(`q34_results.json`, `q34_summary_M22.csv`, `q34_predictive.csv`, `q34_sweep.json`,
`q34_strat_null.json`, `q34_K50_exact.json`, `q34_Kcurve.json`), S129 sources in `src/codex_*`.

# Q36 - The S127 hypothesis: can its constraints be stated and tested without the language?
## Results

### C1 - within-word exchangeability (T1)

200 within-word shuffles per corpus (seed 20261217), two-sided Monte Carlo p. C1 is rejected when at least two of the three statistics have p <= 0.01.

| corpus | h2 obs / ensemble | z | F7b obs / ensemble | z | F4 obs / ensemble | z | C1 |
|---|---|---|---|---|---|---|---|
| ZL | 2.249 / 3.562 | **-603** | 0.0248 / 0.0116 | **+25.9** | 0.2049 / 0.0349 | **+130** | rejected |
| IT | 2.260 / 3.564 | **-624** | 0.0265 / 0.0124 | **+26.4** | 0.1888 / 0.0322 | **+113** | rejected |
| GC | 2.256 / 2.982 | **-115** | 0.0308 / 0.0182 | **+8.6** | 0.1296 / 0.0605 | **+20.9** | rejected |
| LATIN | 3.138 / 3.927 | -504 | 0.0026 / 0.0014 | +6.2 | 0.0530 / 0.0201 | +25.5 | rejected |
| ITALIAN | 2.927 / 3.868 | -960 | 0.0005 / 0.0004 | +3.7 | 0.0592 / 0.0142 | +88.4 | rejected |
| HEBREW | 3.628 / 3.895 | -115 | 0.0170 / 0.0104 | +10.4 | 0.0872 / 0.0218 | +46.9 | rejected |

**Calibration control.** One extra shuffle per corpus - exactly an output of H - must NOT be rejected. Its p-values are ZL 0.35/0.84/0.72, IT 0.08/0.39/0.92, GC 0.10/0.85/0.60, LATIN 0.75/0.01/0.26, ITALIAN 0.69/0.91/0.87, HEBREW 0.20/0.32/0.51. No control is rejected (the Latin 0.01 is one statistic out of three, at the nominal rate for a single draw). The test is therefore exact for H's output and does not reject by construction.

Language controls are also rejected - as they must be, since they have real order structure. What matters is that H's output *cannot* be: H is rejected for ZL, IT and GC on all three statistics, with F4 and F7b z-scores larger than those of every natural-language control.

### C2a - the bag channel must carry the plaintext (T2)

Markov gain G (b8 5-fold cross-validated pipeline, reproduced: ZL surface G = 0.0455 +/- 0.0021 against b8's published 0.046). Full corpora:

| corpus | G surface | G bag | G(surface) - G(bag) |
|---|---:|---:|---:|
| ZL | 0.0455 +/- 0.0021 | **0.0378 +/- 0.0018** | 0.0077 |
| IT | 0.0323 +/- 0.0012 | **0.0251 +/- 0.0016** | 0.0073 |
| LATIN | 0.4427 +/- 0.0099 | 0.4405 +/- 0.0088 | 0.0022 |
| ITALIAN | 0.7011 +/- 0.0053 | 0.6674 +/- 0.0048 | 0.0337 |
| HEBREW | 0.8466 +/- 0.0220 | 0.7504 +/- 0.0200 | 0.0963 |

Size-matched check (first 15,000 words): ZL 0.0143 / 0.0018, IT 0.0000 / 0.0000, LATIN 0.3777 / 0.3783, HEBREW 0.8428 / 0.7503.

Under H, `G(bag)` *is* the plaintext's G: the bag is invariant to the shuffle by construction, so H's output from Hebrew has G(bag) = 0.75, from Latin 0.44, from Italian 0.67. The Voynich's bag channel has 0.038 (ZL) and 0.025 (IT), i.e. 12 to 20 times below the smallest language control (and 200-400 times at matched size). The pre-registered rule (reject if below half of the smallest control and that control >= 0.15) rejects C2a with a wide margin. The DPI ordering G(bag) <= G(surface) holds in every corpus, as a consistency check.

The pre-registered secondary raw-MI check is reported as inconclusive, not as support: plug-in word MI is dominated by vocabulary-size bias (ZL surface 5.65 / bag 5.15 bits vs Hebrew 7.02 / 6.35), so it cannot discriminate; G is the proper-scored primary.

### C2b - anagram identity (T3)

Bags with >= 60 tokens and >= 2 forms; pooled plug-in I(form; next word), 199 within-class permutations. In ZL, 47.9% of tokens are in multi-form bags (6,244 bags vs 8,002 distinct forms; the top form holds 83% of tokens in multi-form classes).

| corpus | classes / tokens | I observed | null mean +/- sd | z | C2b |
|---|---:|---:|---:|---:|---|
| ZL | 45 / 7,382 | 11.449 | 11.211 +/- 0.271 | 0.9 | not rejected |
| IT | 45 / 7,602 | 11.191 | 10.916 +/- 0.256 | 1.1 | not rejected |
| LATIN | 2 / 250 | 0.657 | 0.581 +/- 0.058 | 1.3 | not rejected (2 classes: no power) |
| HEBREW | 23 / 3,304 | 10.265 | 6.843 +/- 0.212 | **16.2** | rejected |

The constraint **survives** in ZL and IT: form within a bag does not predict the next word beyond chance. The Hebrew control shows the test can detect the effect; Latin is underpowered. I report this honestly: C2b does not discriminate H from a language in ZL because 83% of multi-form tokens belong to a single dominant form.

### C3 - uniform-permutation part of the shuffle mechanism

Conditional on the bag, every position is uniform over the multiset. Aggregate X^2 on the first sign of each word over bags with >= 30 tokens (E[X^2] = df under H):

| corpus | X^2/df first | X^2/df last | df first |
|---|---:|---:|---:|
| ZL | **74.2** | **79.6** | 642 |
| IT | **74.8** | **80.0** | 627 |
| LATIN | 46.6 | 42.2 | 250 |
| HEBREW | 49.1 | 44.6 | 233 |
| exact H output (ZL shuffled) | **1.03** | 0.98 | 642 |

The exact H output is calibrated at 1.0; the manuscript is at 74. This rejects the *uniform* shuffle, with strong positional grammar (e.g. bag {l|o}: `ol` 560 vs `lo` 20; {d|e|sh|y}: `shedy` 434 vs `dshey` 11). Natural languages are also far from uniform (47-49), so this test alone separates H from the data, not the data from a language.

### C4, C5 and C3 (homophones) - what cannot be tested

- **C3 (homophone exchangeability).** Without an independently justified key there is nothing to condition on: any pairing of signs can be chosen after the fact. S127's key search is the only operational version, and its key failed all three held-out predictions. A necessary condition *if* a key is proposed: swapping the two signs of a letter must leave the likelihood unchanged and the paired signs must have identical positional and contextual profiles. No such key exists in the public record, so this stays open.
- **C4 (direction).** H destroys all within-word order and the bag sequence is direction-free, so the reading direction is structurally unidentifiable from the text alone; S127's second program needed the reference lexicon to test it. Order itself is already covered by C2a.
- **C5.** The inventory count is compatible (31 signs can be split into <= 22 classes of size <= 2), and the mean lengths are compatible (Hebrew 3.78 letters + expected homophone extras vs ZL 4.48 units). This channel is too weak to test anything else without a key.

## Verdict on Q36

**Yes, the constraints can be stated, and the decisive one can be tested without knowing the language - and it refutes the hypothesis family.**

- C1 is rejected for ZL, IT and GC (three of three statistics each), while the exact H output passes calibration.
- C2a is rejected: H requires the bag channel to have the plaintext's dependence (>= 0.44 bits for every language tested, 0.75 for bagged Hebrew itself); the manuscript's bag has 0.038 (ZL) and 0.025 (IT), and even its *surface* is only 0.046. The closest attested language is 12 times above. This argument uses neither the key, nor the uniform-shuffle assumption, nor the number of homophones: it holds for every variant of "within-word rearrangement with 1-2 spellings per letter on the file's words".
- C2b survives (ZL z = 0.9) but has little power; C3 and C4 cannot be tested from text alone without external data.
- The uniform-shuffle mechanism is additionally rejected by the position-uniformity test (74 vs calibration 1.03).


# Q39 - Separating the length effect from sign repetition, per transcription - REPORT
## Results

### 1. Anchor - exact replication

RK-raw vs Hebrew: total 0.020213669872514904 vs published
0.020213669872514838 (difference 6.6e-17); length and within agree to 6e-17 and
3e-17. The original Perl driver run unmodified on the same inputs gives
0.0202136698725148. The implementation and the reference set are therefore the
published ones.

### 2. Main table, per transcription (Hebrew reference)

| reading | tokens | d_total | d_length | d_within | within share | equal | rank total | rank within | rank equal |
|---|---|---|---|---|---|---|---|---|---|
| RK-raw | 17,597 | 0.02021 | 0.01238 | 0.00783 | 38.7% | 0.00376 | 1 | 1 | 1 |
| RK-clear | 17,496 | 0.02008 | 0.01247 | 0.00761 | 37.9% | 0.00378 | 1 | 1 | 1 |
| ZL-char | 30,061 | 0.04016 | 0.02863 | 0.01153 | 28.7% | 0.00282 | 2 | 1 | 1 |
| ZL-unit | 30,061 | 0.03991 | 0.02030 | 0.01962 | 49.2% | 0.01644 | 2 | 47 | 39 |
| IT-char | 34,411 | 0.03727 | 0.02602 | 0.01124 | 30.2% | 0.00277 | 1 | 1 | 1 |
| IT-unit | 34,411 | 0.03769 | 0.02022 | 0.01746 | 46.3% | 0.01436 | 2 | 44 | 36 |
| GC-v101 | 31,953 | 0.03309 | 0.02492 | 0.00818 | 24.7% | 0.00640 | 2 | 8 | 9 |

Length is the larger component in every one of the seven readings (50-75% of the
distance; 61.3% for RK-raw, exactly the published ratio). A within-length
repetition residual remains everywhere (0.008-0.020 units).

### 3. Verdicts, by the pre-registered rules

| reading | LENGTH-DOMINATED (d_L >= d_W) | equal-length label |
|---|---|---|
| RK-raw | yes | REPETITION-SURVIVES (rank 1) |
| RK-clear | yes | REPETITION-SURVIVES (rank 1) |
| ZL-char | yes | REPETITION-SURVIVES (rank 1) |
| ZL-unit | yes (0.02030 vs 0.01962) | AMBIGUOUS (rank 39) |
| IT-char | yes | REPETITION-SURVIVES (rank 1) |
| IT-unit | yes (0.02022 vs 0.01746) | AMBIGUOUS (rank 36) |
| GC-v101 | yes | REPETITION-SURVIVES (rank 9) |

- **TRANSCRIPTION-SENSITIVE**: equal-length ranks span 1 to 39 (range 38 > 20).
- **Overall: PARTIAL** - not every reading is REPETITION-WEAK (so length does not
  fully explain the Hebrew affinity) and not every reading is
  REPETITION-SURVIVES (so it does not survive everywhere either).

The decisive fact is the split inside the table: the *same manuscript text*
read in characters keeps Hebrew at rank 1 (ZL, IT) or 9 (GC), while merging
composite EVA units - a pure spelling convention, ch, sh, ee as one sign -
pushes Hebrew to rank 36-39. The residual is not a property of the manuscript
that a transcription settles; it is a property of the unit convention.

### 4. What the residual is not - nearest languages at equal length

| reading | top-5 at equal length |
|---|---|
| RK-raw | heb 0.00376, kri 0.00552, ckb 0.00679, fra 0.00719, cnh 0.00783 |
| ZL-char | heb 0.00282, fra 0.00749, prv 0.00790, rmy 0.00796, ven 0.00845 |
| ZL-unit | bho 0.00270, hsb 0.00273, kea 0.00445, guj 0.00503, mar 0.00623 |
| IT-unit | hsb 0.00276, bho 0.00308, kea 0.00440, guj 0.00540, mag 0.00579 |
| GC-v101 | kri 0.00230, fra 0.00510, mag 0.00544, roh 0.00560, hsb 0.00561 |

Hebrew is one of a cluster, not a unique match: Krio, Bhojpuri, Upper Sorbian,
Kabuverdianu, French, Romani appear as often as Hebrew. The profile cannot see
*which* sign repeats (C1), so these are similarities of word-shape statistics,
not of language.

### 5. Controls

| control | result |
|---|---|
| C1 sign-substitution invariance | max absolute difference 0.0 - passes |
| C2 within-word shuffle (pre-registered) | **vacuous**: every shuffle has the same profile (mean = p05 = min = observed). The profile is a multiset of multiplicities, preserved by any within-word permutation |
| C3a Hebrew shuffled within words | d_length ~ 1e-16, d_within ~ -2e-16 - vacuous for the same reason |
| C3b Hebrew + one novel sign per word | d_length 0.0791 > 0, d_within 0.0415 (descriptive only) |
| C4 English / Latin controls | Hebrew is 3.4-10x closer than English or Latin in every reading (e.g. RK-raw 0.0202 vs 0.1476 and 0.1938; equal-length 0.0038 vs 0.0189 and 0.0351) |

C2 and C3a were designed wrongly: a within-word shuffle cannot change a
multiset of multiplicities. This negative is reported as such. The question C2
meant to ask was answered by a corrected, clearly **exploratory** control (not
pre-registered): signs are reallocated across word boundaries, preserving every
word length and the global sign frequencies but destroying within-word
repetition.


# Q42 - The exact 2016 Hebrew entry and anagram-free prediction - REPORT
## Conclusion

Q42 is **closed negatively for the prediction requirement** and **answered for
the 2016 entry**: the entry is identified, the discrepancy is one letter plus a
mirrored presentation, and the letter is best explained as a correction, not
as a second reading. A one-letter correction does not produce a predictive
key, as the Codex study anticipated and as the pre-registered test confirms.


# B1 corpus: normalized ZL/IT token dataset and transcription disagreement analysis
## Results

### Alignment

225 shared pages; 5,214 paired lines. 10 lines exist only in ZL and 1 only in IT (`f89v2.26`). Eight pages have differing line sets; the extra loci are isolated labels or fragments, and neighbouring line numbers still match token-for-token, so line numbers correspond 1:1.

### Agreement

- Exact token-list agreement: **2,479 / 5,214 = 47.5%**.
- Lenient agreement (differences explained by markup or `?`): **52.6%**.
- Token-level Dice disagreement: **14.0%**.
- Control: permuted agreement **2.05% +/- 0.16%** (min 1.7%, max 2.4%) vs observed 47.5%, **z ~ 292**. Line-number alignment carries real signal; Voynich repetition alone cannot explain the agreement.

### Line status (5,214 paired lines)

| status | n | share |
|---|---|---|
| identical | 2,053 | 39.4% |
| separator variant only (same tokens) | 426 | 8.2% |
| `?`-only difference | 20 | 0.4% |
| markup-only difference (alt/ligature/high-ascii) | 241 | 4.6% |
| substitution (same count, unexplained) | 1,192 | 22.9% |
| token-count difference | 1,282 | 24.6% |

### Token-count differences

1,282 lines differ in token count: ZL has more tokens on 841 lines, IT on 441. **673 of them (52.5%) are pure segmentation**: joining the tokens gives the identical string, i.e. the same characters are grouped differently. ZL's uncertain-space commas are the main driver: at aligned separator positions, ZL `,` vs IT `.` accounts for **489** cases (next: `<->` vs `.` 10, `.` vs `<->` 8, `<~>` vs `<->` 1). Merging ZL across all commas lowers agreement to 39.9%, so commas are not simply over-splitting - the two transcribers split in both directions.

### Token-level operations (difflib alignment)

equal 32,855; replace 4,441; ZL-only tokens 1,165; IT-only tokens 622.

Replace subtypes: plain substitution 3,799 (85.5%), ZL alternative reading matches IT 215, ZL ligature 213, ZL high-ascii glyph 99, `?`-compatible 91, ZL apostrophe 24.

Most frequent character confusions inside substitutions: a->o 341, o->a 149, r->s 110, s->r 99, ee->ch 92, i deletion 84, k->t 69, e insertion 61, y insertion 60, y->o 58. Most frequent token pairs: ar/or 22, s/saiin 16, o/ol 11, qokaiin/qokain 9, or/ar 9, dar/dor 8.

### Top 10 pages by disagreement rate (pre-registered rule)

| page | text pairs | disagree rate | token disagree rate |
|---|---|---|---|
| f101r | 10 | 1.000 | 0.243 |
| f41r | 11 | 0.909 | 0.221 |
| f90v1 | 11 | 0.909 | 0.219 |
| f57r | 11 | 0.909 | 0.195 |
| f31v | 11 | 0.909 | 0.183 |
| f67v2 | 20 | 0.900 | 0.554 |
| f55r | 13 | 0.846 | 0.169 |
| f68v1 | 10 | 0.800 | 0.223 |
| f116r | 50 | 0.800 | 0.145 |
| f86v6 | 45 | 0.778 | 0.135 |

Median page rate 0.545 (range 0 to 1). The pre-registered top-10 is dominated by short pages (six have 10-13 lines). A clearly labelled post-hoc ranking restricted to pages with >= 30 text pairs puts f116r (0.80), f86v6 (0.78), f58v (0.74), f85r1 (0.71), f105r (0.70), f106v (0.70), f113v (0.67), f103v (0.65), f113r (0.65), f72v3 (0.64) on top. f67v2 (0.55) and f72v3 (0.57) are extreme in token-level disagreement: on these foldout pages the two transcriptions are substantially different texts, not just different spacing.

### Outputs

`data/tokens_zl.jsonl`, `data/tokens_it.jsonl`, `data/tokens_gc.jsonl`, `data/disagreements.csv` (page, line, ZL tokens, IT tokens; only lines where token lists differ, 2,746 rows incl. 11 unpaired), `data/line_status.csv`, `data/page_stats.csv`, `data/top10_pages.csv`, `data/alignment_summary.json`, `data/parse_summary.json`.

Reproduce with `python3 src/build_dataset.py && python3 src/analyze.py`.


# B2 - Zodiac section (f70v2-f73v): month labels, token recurrence and positional correspondence
## 4. Results

### 4.1 Month names in the transcription

**The month names are not encoded as text in either transcription.** They are
non-Voynich text and were not entered as loci.

- ZL documents only **3 of the 10 months**, in editorial comments:
  - f70v2 (Pisces): "Mars" ("Mars is French for March")
  - f70v1 (Aries dark): "Abril" ("Abril is Spanish for April")
  - f71v (Taurus light): "May" ("the word May in the Roman alphabet")
- IT2a contains **no comments** and **no month words** at all.
- A direct check of 21 candidate spellings (mars, abril, may, mayo, junio, julio,
  augusto, septembre, ottobre, novembre, decembre, ...) among all EVA tokens of
  the zodiac section gives **zero hits in both ZL and IT**.
- The other month-like Latin words on the pages are therefore outside the
  transcription and cannot be aligned with Voynich tokens; only the three ZL
  comments give any month-word evidence.

### 4.2 Page inventory

| page | sign | month (sign-derived) | month word in ZL | ZL loci | ZL tokens | ZL label toks | IT loci | IT tokens | IT label toks |
|---|---|---|---|---|---|---|---|---|---|
| f70v2 | Pisces | March | Mars (March) | 32 | 129 | 34 | 33 | 139 | 37 |
| f70v1 | Aries | April | Abril (April) | 17 | 85 | 25 | 17 | 86 | 26 |
| f71r | Aries | April | - | 18 | 90 | 17 | 18 | 91 | 19 |
| f71v | Taurus | May | May | 18 | 99 | 22 | 18 | 99 | 22 |
| f72r1 | Taurus | May | - | 18 | 104 | 23 | 18 | 105 | 24 |
| f72r2 | Gemini | June | - | 32 | 113 | 31 | 32 | 110 | 32 |
| f72r3 | Cancer | July | - | 34 | 162 | 40 | 34 | 163 | 47 |
| f72v3 | Leo | August | - | 33 | 115 | 34 | 31 | 111 | 34 |
| f72v2 | Virgo | September | - | 33 | 106 | 31 | 33 | 105 | 32 |
| f72v1 | Libra | October | - | 31 | 100 | 28 | 33 | 99 | 30 |
| f73r | Scorpius | November | - | 33 | 95 | 30 | 32 | 94 | 29 |
| f73v | Sagittarius | December | - | 32 | 98 | 30 | 33 | 97 | 31 |

Totals: ZL 1,296 tokens (345 label tokens), IT 1,299 tokens (363 label tokens).
Every token is in `data/tokens_zl.csv` / `data/tokens_it.csv` with page, locus,
tag and clock position.

### 4.3 T1 - recurrence across diagrams

| corpus | variant | R observed | p (one-sided) | max diagrams M | p(M) |
|---|---|---|---|---|---|
| ZL | labels | 49 | 0.990 | 4 | 1.000 |
| IT | labels | 55 | 0.986 | 5 | 0.948 |
| ZL | all text | 359 | 0.994 | 12 | 0.530 |
| IT | all text | 341 | 0.9995 | 10 | 1.000 |

**No excess recurrence.** Tokens do recur (e.g. in ZL labels 'ar', 'okeey',
'oky', 'otal', 'otaly' each appear in 4 diagrams; in IT labels 'otal' in 5),
but the observed recurrence is *lower* than under the permutation null in every
variant (upper-tail p ~ 0.99, i.e. the observed value sits in the lower tail).
The honest reading: the zodiac vocabulary is more page-specific than a
homogeneous-vocabulary null, not less. No token is a cross-diagram "key".

### 4.4 T2 - paired diagrams of the same month (the month-label test)

| corpus | variant | J observed | p | rank among 66 pairs | J(f70v1,f71r) | J(f71v, f72r1) |
|---|---|---|---|---|---|---|
| ZL | labels | 0.0385 | 0.115 | 14 | 0.0000 | 0.0769 |
| IT | labels | 0.0598 | **0.0088** | 5 | 0.0465 | 0.0732 |
| ZL | all text | 0.0799 | 0.498 | 32 | 0.0552 | 0.1046 |
| IT | all text | 0.0935 | 0.0746 | 13 | 0.0709 | 0.1161 |

The only nominally significant value is IT labels (p = 0.0088, below the
Bonferroni threshold 0.0167 for three registered tests). It **does not
replicate**: ZL labels gives p = 0.115 (and J = 0 for the Aries pair), and the
all-text variants are p = 0.50 / 0.075. With 5 effective p-values across
corpora and variants, this is best described as suggestive, not established.

### 4.5 T3 - clock-position consistency (ZL only; IT has no clocks)

C observed = 0.662, p = 0.702, 8 eligible tokens ('am', 'ar', 'okal', 'okeey',
'okeody', 'oky', 'otal', 'otaly'). **No evidence** that recurring tokens keep a
fixed clock position across diagrams.

Recurring ZL label tokens and their clock positions:

| token | diagrams | clock positions |
|---|---|---|

# C1 Naibbe: obtaining the specification and a verified implementation
## Results

### P1: round trip (pass)

| quantity | value |
|---|---|
| non-empty lines | 305 |
| lines recovered exactly | 305 / 305 |
| ciphertext tokens | 11,554 (5,495 unigrams, 6,059 bigrams) |
| EVA characters | 61,022 |
| ambiguous or failed tokens | 0 |
| ambiguity retries | 449 |
| retry-limit hits | 0 |

### P2: decoder equivalence (pass)

- Gallic example: my output and the reference decoder's output are byte-identical (`diff` empty).
- My ciphertext: my output and the reference decoder's output are byte-identical.
- Reference decoder's Gallic output equals the author's published `gallic_decrypted.txt`.

### P3: gross statistics (pass)

| text | tokens | EVA chars | H1 | H2 (cond.) | mean length |
|---|---|---|---|---|---|
| VM ZL3b (all text) | 31,860 | 168,246 | 3.8594 | 2.0849 | 5.28 |
| Naibbe: Caesar (this work) | 11,554 | 61,022 | 3.8702 | 2.0222 | 5.28 |
| Naibbe: Pliny (Greshko) | 34,764 | 181,966 | 3.8678 | 2.0012 | 5.23 |

|H1(mine) - H1(Greshko)| = 0.0024 bit < 0.05, so P3 passes. Against the VM,
|H1 difference| = 0.0108 bit. This is a gross-statistics sanity check, not
evidence of decipherment.

### Secondary control: full published Pliny ciphertext (mixed/negative)

Decrypting Greshko's published `nathist_output_ciphertext.txt` (34,764
tokens, 1,640 lines) against `nathist_book16.txt` recovers 1,419/1,640 lines
exactly (86.5%). There are 247 ambiguous tokens; all line discrepancies are
shortfalls (-2 letters: 196 lines, -4: 24, -6: 1), consistent with the
published file having been produced by the non-unambiguous encoder variant
(or the CV/VC-reuse variant), where the basic decoder must choose among
multiple readings. This is a property of that ciphertext, not a disagreement
between my decoder and the reference decoder (P2 is exact on the same file).


# Q53 - Message-or-generator test in Italian and other languages

# Q56 · Free paths between pages and context-dependent abbreviations
## 4. Results

### 4.1 Part A - written order wins under every unit and model order

| Condition | TRAIN / TEST lines | Grids accepted (of 22) | Best grid gain (bits/transition) [99% CI] |
|---|---|---|---|
| ZL-U1-M1 | 1,930 / 2,042 | **0** | -4.191 [-4.228, -4.149] |
| ZL-U1-M2 | 1,930 / 2,042 | **0** | -5.427 [-5.468, -5.385] |
| ZL-U2-M1 | 1,842 / 1,984 | **0** | -3.773 [-3.819, -3.729] |
| IT-U1-M1 | 1,933 / 2,034 | **0** | -4.143 [-4.181, -4.101] |
| IT-U1-M2 | 1,933 / 2,034 | **0** | -5.354 [-5.392, -5.314] |
| IT-U2-M1 | 1,849 / 1,981 | **0** | -3.719 [-3.764, -3.673] |

Calibration: **22/22 imposed grids recovered** on Latin for both unitizations (U1 and U2), and **0 grids
accepted** on natural Latin and on natural Timm lines (U1 and U2). The reader has full power at these line
lengths; no grid comes within 3.7 bits of written order on the manuscript.

This replicates the Codex conclusion with independent code and extends it to the two open caveats that
are testable in text: the standard grapheme unit (A2) and a context-dependent order-2 predictor (A3).
Written order wins in ZL and IT in all three conditions.

### 4.2 Context gain - no sign of unusually context-dependent expansion

Order-2 minus order-1 held-out log-loss on the same positions (bits/transition, 99% CI over lines):

| Corpus | gain of order-2 | 99% CI | lines |
|---|---|---|---|
| ZL | **0.195** | [0.187, 0.202] | 2,042 |
| IT | **0.193** | [0.186, 0.202] | 2,034 |
| Latin (Caesar) | **0.420** | [0.407, 0.434] | 1,576 |
| Timm generator | 0.110 | [0.097, 0.121] | 2,641 |

The Voynich text is *less* dependent on a second predecessor than Latin prose, and more than the Timm
generator. A mechanism of context-dependent abbreviation would predict an unusually large context gain;
the measured gain is ordinary. This cannot distinguish an abbreviation from a language either way, but
it removes the anomaly: the context-dependence of the Voynich text at order 2 is within the range of
ordinary sequential texts, and the grid verdict does not change under an order-2 model.

### 4.3 Part B - page paths: no thread to test

Page-boundary structure (ZL, 207 pages; IT identical): **205 pages start with a new paragraph** (`@`),
1 with a continuation (`+`), 1 with a paragraph end (`=`); the last lines are 203 `+`, 4 `=`.
Boundary types: 200 (`+` -> `@`), 4 (`=` -> `@`), **1 (`+` -> `+`)**, 1 (`+` -> `=`). Exactly one page
boundary in the whole manuscript interrupts a paragraph (same in IT). The written-page pair test
therefore has **n = 1**.

| Corpus / control | W pairs | W delta | I pairs | I delta [99% CI] | I delta, local null |
|---|---|---|---|---|---|
| ZL | 1 | -3.94 | 2,940 | -0.097 [-0.196, -0.002] | -0.057 [-0.150, 0.030] |
| IT | 1 | -4.08 | 2,941 | -0.080 [-0.175, 0.013] | -0.052 [-0.145, 0.034] |
| Latin, written (control) | 186 | **+1.27 [0.92, 1.64]** | 2,269 | -0.020 [-0.139, 0.088] | - |
| Latin, synthetic interleave K=4 | 184 | +0.21 [-0.11, 0.55] | 2,279 | **+0.83 [0.71, 0.95]** | - |
| Latin, synthetic interleave K=2 | 186 | +0.25 [-0.12, 0.59] | 2,269 | **+0.52 [0.40, 0.63]** | - |
| Latin, shuffled pages | 183 | -0.29 [-0.71, 0.17] | 1,329 | -0.080 [-0.216, 0.056] | - |
| ZL, synthetic interleave K=4 (exploratory) | 1 | +2.41 | 2,940 | -0.026 [-0.137, 0.074] | +0.011 [-0.093, 0.109] |

The method works on Latin (written +1.27 bits; a known interleave +0.83 and +0.52 bits; shuffled ~0).
But the **exploratory Voynich-based positive control fails**: when the ZL text itself is written
row-major so that the interleave is the true path, the estimator returns ~0 (-0.026 global, +0.011 local).
The reason is visible in B6/G1: line-initial and line-final signs are strongly specialised in this text,
so a model trained on within-line transitions cannot recognise a true line-boundary continuation. The
pre-registered Latin power gate passes, but that power does not transfer to Voynich-like text.

Pre-registered verdict: **INCONCLUSIVE** (W CI lower bound is not positive; I CI lower bound is not
positive). No free path is supported, and no written path is supported either: the test has no power on
this text.

### 4.4 Part D - line-varying rules and post-hoc inflation

Per line, the best of the 23 columnar orders (chosen after seeing the data) gains on average
**2.1e-06 bits/transition** on ZL (90th percentile 0) versus 0.0068 on Timm. The average columnar grid is
-4.60 bits on ZL (Timm -1.09). Within the columnar family, choosing the rule per line buys nothing. A
general rule that may apply an arbitrary permutation per line has n! choices per line and can reproduce
any text: it is unfalsifiable from text alone, by construction.

## 5. Verdict on Q56

| Clause | Verdict | Basis |
|---|---|---|
| Unit ("the unit to move differs from the grouped sign") | **Closed** | A2: written order wins for standard graphemes in ZL and IT, with 22/22 calibration. |
| Context-dependent abbreviations ("rules that change from line to line" / context expansion) | **Closed up to order 2** | A3: written order wins under an order-2 model; order-2 gain 0.195 bits, below Latin's 0.420. Context dependence beyond order 2 is not excluded (Section 6). |
| Free paths between pages | **Not decidable from text alone** | Paragraphs are page-bounded (1 mid-paragraph page boundary in 207 pages); the interleave estimator has no power on Voynich-like text (demonstrated by a synthetic control). |
| Line-varying rules | **Not decidable in principle from text alone** | Post-hoc inflation measured; arbitrary per-line permutations are unfalsifiable. |

Q56 is therefore **closed for the unit clause and for context up to order 2**, and **closed as not
decidable from text alone** for page paths and line-varying rules. It is not closed in the sense of a
positive answer about a free path; no data available in text can give one.


# REPORT - Q58: content without order, and text without message

# Q62 - Whole-set re-read before another gesture (fabrication procedure)

# REPORT - Q69 decisive progress
## Results

### 1. Audit of the project's rule families

| rule family | where | held-out reading? | variants/copy errors? | grammar over passages? | external confirmation? | verdict |
|---|---|---|---|---|---|---|
| Suffix-class transition grammar | G2 (wave7) | no: in-corpus matrix only | no | partial: structure measured in sample; HSG adds the held-out test | no | not a reading |
| Position-class grammar | G1, G3, H1, H2 (wave7-8) | no: position is refuted as the explanation (residual 0.196 bits, share 1.05; observed 0.1728 vs positional generator -0.0030); packing and length also refuted | no | no | no | no rule |
| HMM sequential gain | p-hmm-gain (wave10) | held-out yes, but the word-level estimator fails its known-answer controls; at glyph level the Voynich (+1.65 bits/letter) matches Naibbe (+1.70), not Latin/Italian | no | partial | no | no reading |
| Position-key solver | p-position-key-retry (wave12) | held-out yes: G = 34.87 vs null median 58.58 (p = 0.851), held-out gain 1.18e-4 bits/letter | no | no | no | no key |
| Super-unicity transducer | p-super-unicity (wave12) | bounded only: no validated candidate; 57.8 % of ZL types ambiguous under the Naibbe family (median 2 decodings) | no | no | no | no reading |
| MZ semantic information | p-mz-test (wave10) | no | no | no | no | not meaning: a synthetic topic model with no language reaches 0.208 vs Voynich 0.257 |
| Unsupervised solver | c2-solver (wave2) | no: NOT VALIDATED against its pre-registered criteria; C3 never ran | no | no | no | no reading |
| Ring direction rule (study 159) | re-examined in Q06 (wave15) | yes: learned on prose, applied to 41 rings, 32/41-38/41 | no | partial | images only | fails decoy refusal: 1,000/1,000 no-message decoys accepted |
| Historical corpus nulls | p-historical-nulls (wave12) | no | no | no | no | constraints only: h2 lowest of 12 historical corpora; within-line MI above all |

**No workstream of this project has produced a candidate reading.** The rules we
have are statistical detectors of structure; the two that were tested out of sample
(HMM gain, position key) either fail their controls or give a negative gain; the
solver that would have to crack a known cipher first was never validated. Clause 1's
strong form is therefore not merely unmet - it has no candidate to test.

### 2. HSG: does a short grammar read held-out pages?

| corpus | Delta (bits/token) | SE | passages with Delta > 0 | MDL penalty |
|---|---:|---:|---:|---:|
| LATIN | +0.0367 | 0.0029 | 173/215 = 0.805 | 0.0990 |
| ITALIAN | +0.0351 | 0.0007 | 1872/2194 = 0.853 | 0.0110 |
| NAIBBE | -0.0157 | 0.0062 | 4/31 = 0.129 | 0.1652 |
| TIMM | +0.1411 | 0.0047 | 455/493 = 0.923 | 0.0579 |
| SHUF_V | +0.0125 | 0.0024 | 259/413 = 0.627 | 0.0625 |
| **ZL** | **+0.0394** | **0.0036** | **318/413 = 0.770** | **0.0625** |
| **IT** | **+0.0356** | **0.0036** | **312/412 = 0.757** | **0.0633** |

Pre-registered verdicts, read literally:

- **Validity: FAILED.** The positive controls were required to reach 0.10
  bits/token; LATIN and ITALIAN reach 0.037 and 0.035. At 13 coarse classes the
  test is too weak for the threshold I fixed.
- **Null witness: FAILED.** SHUF_V gives +0.0125, 5.2 SE from zero, where I
  required |Delta| <= 2 SE. A within-line shuffle keeps each line's word multiset,
  so the bigram can learn the finite-population depletion of classes inside a line -
  a real predictive effect that is not grammar.
- **Q69-G (short stable grammar): NOT SUPPORTED.** ZL's 0.0394 is below the
  pre-registered 0.05, below its MDL penalty 0.0625, and the half-to-half matrix
  distance TV = 0.078 exceeds the stability bound 0.019. (TV also exceeds the bound
  for LATIN 0.077 vs 0.019 and ITALIAN 0.025 vs 0.003: the bootstrap bound measures
  sampling error around a fixed half, not the genuine heterogeneity between halves,
  so this sub-criterion is non-discriminating.)
- **Q69-D (discriminates a reading from a generator): NOT SUPPORTED.** TIMM, a
  self-citation generator with no message, reaches 0.1411 - 3.6x ZL. Held-out
  grammar gain is a property of generated text too, and a meaningless generator can
  beat every natural language on it.
- **Q69-L (language-like): descriptively just outside.** ZL 0.0394 lies marginally
  above the [0.0351, 0.0367] interval of the two natural languages.

Because the validity gate failed, the run cannot deliver a Q69 verdict under my own
rules; the numbers are descriptive. What survives any reading of them:

1. Net of the SHUF_V artifact, ZL's sequential gain is 0.027 bits/token, close to
   LATIN's 0.024 and ITALIAN's 0.023 - the Voynich has language-level short-range
   predictability - while TIMM is 0.129, five times higher.
2. The MDL penalty of a 156-parameter bigram exceeds its held-out gain on ZL and on
   LATIN: at this granularity the grammar is not *short enough* to pay for itself.
3. The prefix-class sensitivity (exploratory) goes further: first-two-character
   grammar gives ZL +0.0392 vs LATIN +0.0034, SHUF_V +0.0036, TIMM +0.1108. On
   word onsets the manuscript is far more constrained than Latin prose and closer
   to the generator.

So a held-out class grammar does not separate a reading from a constrained
generator; it only shows that the Voynich's local combinatorics are real and
generator-reproducible. This is exactly Q69-D in the negative.

### 3. Variants and copy errors: what a rule would have to explain

From `wave12/q65-palaeography` (read-only): 4,572 matched ZL/IT lines, 34,129
aligned word tokens, 30,679 identical (89.9 %) and 3,450 different (10.1 %);
5,964 candidate loci (17.5 %); 1,881 substitution events in the supported set; six
glyphs cover 80 % of substitutions. The dominant pairs are almost symmetric:
a:o 334 vs o:a 156, s:r 119 vs r:s 116, k:t 53 vs t:k 47, e:ch 78 vs ch:e 50,
g:m 45 (one direction only in the top list). GC adds a third

# C2 solver - calibration on Naibbe
## Results

Held-out eval split (194 lines), identical configuration:

| run | char accuracy | token accuracy | LM score |
|---|---|---|---|
| **solver (3 restarts)** | **0.228** | **0.035** | -30,580 |
| control: random mapping | 0.123 | 0.014 | - |
| control: marginal-frequency mapping (no LM) | 0.126 | 0.021 | - |

Dev split, for reference: char accuracy 0.245, token accuracy 0.063.

**Verdict against the pre-registered criteria: NOT VALIDATED.**
Token accuracy 0.035 < 0.60 and character accuracy 0.228 < 0.80. The
descriptive "partial signal" flag (char accuracy >= 0.33) is not met either.
Per the pre-registration, the solver is **not** applied to ZL3b-n.txt; a
negative calibration is reported instead.


# E3 replication: three findings attributed to alxbouchard/voynich-research
## Results

### Finding 1 - line-final `-dy`: NOT REPLICATED (as stated)

| corpus | final `dy` | final other | non-final `dy` | non-final other | OR | Fisher p |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 609 | 3,273 | 5,467 | 24,624 | **0.838** | 1.3e-4 |
| IT | 608 | 3,273 | 5,469 | 24,102 | **0.819** | 1.4e-5 |

The effect is significant but in the **opposite direction**: `-dy` words are *depleted* at
line ends. The within-line permutation null has median OR 0.939 (ZL; q99.9 = 1.068) and 0.933
(IT; q99.9 = 1.064); the observed values sit at the 0.4th and 0.05th percentile - more depleted
than a random within-line position. Merging `=` loci into the previous line (IVTFF Table 8)
leaves the conclusion unchanged (ZL OR 0.841, p = 1.9e-4; IT OR 0.823, p = 2.6e-5).

The method is not blind to line-final effects: the fixed suffix control gives, in ZL,
`-am` **OR 23.5** (p ~ 1e-299), `-al` 1.14, `-dain` 1.08, `-y` 0.92, `-aiin` 0.88,
`-dy` 0.84, `-or` 0.44, `-ol` 0.43, `-edy` 0.42, `-ey` 0.32. `-am` is the only massive
line-final excess, matching the repository's own `m`-form observation (see comparison below).

**Secondary, pre-registered stratification - a real excess exists, but only in Currier A:**

| corpus / pages | OR | Fisher p |
|---|---:|---:|
| ZL, Currier A pages (1,522 lines) | **2.186** | 4.3e-16 |
| ZL, Currier B pages (2,325 lines) | **0.695** | 3.1e-11 |
| IT, Currier A pages (ZL labels, 1,522 lines) | **2.142** | 2.4e-15 |
| IT, Currier B pages (ZL labels, 2,324 lines) | **0.680** | 1.5e-12 |

So "line-final `-dy` excess" is true on A pages and false on B pages; the pooled claim is
rejected. This is a page-level association with the Currier group, not a causal account.

**Junction affinity (exploratory, no gate).** When a line ends in a `dy` word, the next line
starts with a `dy` word more often than expected: ZL 99 vs 72.8 expected (OR 1.56, p = 6.0e-4),
IT 97 vs 73.3 (OR 1.49, p = 1.7e-3). Among suffix-2 matches at junctions the leading suffixes
are `in` (112) and `dy` (89) in ZL. So `dy` participates in a *pairing* excess at line
junctions even though its marginal frequency at line ends is low.

### Finding 2 - within-line neighbour MI vs across line breaks: REPLICATED

Token MI (vocabulary 259 types + RARE in ZL, 264 in IT):

| corpus | MI within (bits) | MI across (bits) | D | null D median | null D q99 | p_perm |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 0.872 | 0.863 | **+0.0093** | -0.885 | -0.814 | 1e-4 |
| IT | 0.879 | 0.893 | **-0.0138** | -0.873 | -0.804 | 1e-4 |

Caveat: the plug-in MI estimator is heavily biased upward at these sample sizes, which is why
the null D is strongly negative and why the raw within-vs-across difference is small (and even
negative in IT). What is robust in both transcriptions is that the observed MI at line breaks
is far below what random within-page pairing produces (0th percentile of its null in both).

The pre-registered character-level control (last character of word i vs first character of
word i+1) avoids most of that bias: ZL MI within 0.198 vs across 0.0615 bits, D = 0.1366
(null q99 = -0.0266, p = 1e-4); IT 0.1815 vs 0.0494, D = 0.1321 (p = 1e-4).

Re-running the original implementation's own diagnostic (boundary sandhi MI with matched-N
debiasing, from the audit code of the marceloadryao fork) gives, for Currier B pages:
ZL intra excess 0.2416 bits vs cross 0.0080 (drop ratio **0.033**), IT 0.2245 vs 0.0122
(drop ratio **0.054**). Cross-line dependence is 3-5 % of within-line dependence.

### Finding 3 - Currier A/B suffix discriminant: REPLICATED

197 labelled pages (114 A, 83 B), ZL:

| evaluation | pages | accuracy | AUC | permutation p |
|---|---:|---:|---:|---:|
| main (all labelled pages) | 197 | **0.843** | **0.992** | 1e-4 |
| pages with >= 20 suffix tokens | 84 | 0.750 | 1.000 | 1e-4 |
| IT tokens, ZL labels | 195 | 0.846 | 0.991 | 1e-4 |
| control: `qo-` initial fraction | 197 | 0.416 | 0.733 | 1e-4 |

Page means: Currier A has 0.20 `-edy` and 11.2 `-aiin` tokens per page; Currier B has 46.3
`-edy` and 27.0 `-aiin`. The discriminant is essentially an `-edy` detector: `-edy` is nearly
absent in A and very common in B. The `qo-` control also reaches significance but with a much
lower AUC, so the A/B split is not merely "any frequency feature separates pages".


# REPORT - A3 Marginalia philology
## Results

### (a) f66r note

**Where.** voynich.nu q08 (folio description) and writing.html put it in the
lower left corner of f66r, next to a drawing of a reclining person. origin.html
says 'f66v', and ZL's '# Has extraneous writing' sits in the f66v block - a
documented inconsistency, not resolved here.

**Exact transcription (competing readings).** ZL transcribes only Voynich-script
material on the page (e.g. f66r.82 'otcheo,daiin.chty.ykees,cheg' above the
figure); the German words are not transcribed by ZL.
- Salomon: **der musdel** (voynich.nu q08: "a term related to German inheritance laws")
- Zandbergen: **der musmel** (q08: "a type of flour from which a porridge used to be made")
- origin.html table: 'der Musdel'.
RZ notes the characters appear overwritten and are very hard to read.

**Candidate languages (form alone, before dictionaries).**
1. German (incl. Middle High German and modern dialects): 'der' is the German
   definite article; '-el' is a productive German diminutive.
2. Dutch / Middle Dutch: 'der' is an article/genitive.
3. Latin: 'mus' = mouse; no -del suffix.
4. Romance: 'del' = 'of the' in Occitan/Galician; 'der' would then be a
   misread 'des/del'.
5. Gibberish or a personal mark (null hypothesis).

**Dictionary checks.**
- Wiktionary: 'musdel' NO ENTRY; 'musmel' NO ENTRY; 'der' = German definite
  article (also Dutch genitive), verified.
- DWDS: 'Musdel' 404, 'Musmel' 404; 'Mus' (pulp/porridge) exists; 'Bocksleber'
  also has no DWDS entry.
- No standard-language headword matches either reading.

**What it implies.** Only the article 'der' is secure; that is enough for
**German** as the language of the note, but the content word is unattested in
the dictionaries consulted. 'Musmel' (= 'Mus' + -el) is a plausible German
formation, but it remains Zandbergen's conjecture, not a dictionary fact. No
regional form is identifiable, so origin is **not determined**.

**Verdict.** Language German: SUPPORTED (on 'der'). Meaning: UNDETERMINED
(no attested headword; two rival readings, der musdel / der musmel).

### (b) Zodiac month names, f70v2-f73v

**Exact transcription.** 12 labels in a later hand in the centre of the zodiac
diagrams. Readings by source (data/month-names-sources.csv):

| Folio | Sign | voynich.nu (Zandbergen) | Palmer 2004 | 2012 analysis |
|---|---|---|---|---|
| f70v2 | Pisces | mars | Marc | mars |
| f70v1 | Aries | aberil | Aberil/Aberil | aberil |
| f71r | Aries | aberil | Aberil/Aberil | aberil |
| f71v | Taurus | may | May | may |
| f72r1 | Taurus | may | May | may |
| f72r2 | Gemini | jong | Yuny (or Yony?) | jong |
| f72r3 | Cancer | iollet | Jollet? | iollet |
| f72v3 | Leo | augst | Augst | augst |
| f72v2 | Virgo | septe(m)b(r) | Septembr?? | septe(m)b(r) |
| f72v1 | Libra | octe(m)bre | Octembre | octe(m)bre |
| f73r | Scorpius | nove(m)bre | Novembre | nove(m)bre |
| f73v | Sagittarius | decebre | Decembre?? | decebre |

Stolfi (via Palmer) reads the first four as Mars, Abril, May, Yony and warns
that f70v1/f71r could be 'abcril'/'ab'rab'/'abirib'. Palmer also calls RZ's
'Abril' a "clear misread". So at least 4 of 12 labels have materially
different published readings; 'aberil' and 'jong/iollet' are the weak points.

**Candidate languages (form alone, before dictionaries).**
1. Latin (the ultimate source of all month names).
2. French / Old French and its dialects (Picard, Walloon, Anglo-Norman).
3. Occitan / Provençal.
4. Catalan.
5. Spanish and Italian.
6. German (archaic 'Augst' = August).
7. Dutch (decoy: 'jong' = young, not a month).
8. No-language (random labels) - null hypothesis.

**Dictionary checks (Wiktionary wikitext; month senses only).**
- French: 'mars' = March; 'mai' = May; 'juillet' = July; 'septembre',
  'octobre', 'novembre' = the months. Old French 'aoust' = August,
  'decembre' = December.
## Verdicts summary

| String | Language verdict | Origin implication |
|---|---|---|
| (a) f66r note | German SUPPORTED on 'der'; meaning UNDETERMINED | none determinable |
| (b) zodiac months | Northern French POSSIBLE (best of 5 candidates) | northern France / Belgium border zone, later annotator |
| (c) f116v | German SUPPORTED; Latin pseudo-Latin; dialect UNDETERMINED | German-speaking scribe, region unknown |

**Overall.** The marginalia do not come from one vernacular hand. Two strings
(f66r, f116v) are German; the zodiac month labels are best explained as
northern French and are a later hand. So "the writer's vernacular" is only
answerable per string: German for the two notes, northern French for the month
annotator. Any single-origin story for all marginalia is contradicted by the
language split (though a bilingual owner remains possible).


# B3 - Label catalog and repetition test
## Results

### Catalog

`data/labels.csv` (columns label, page, section, count,
transcription; 1121 rows across ZL and IT), `data/label_loci.csv`
(every label locus, 557 ZL + 547 IT), `data/section_pages.csv`.

ZL label loci / tokens / unique types per section (IT in brackets):

| Section | Pages with labels | Label loci | Tokens | Unique types |
|---|---|---|---|---|
| Herbal | 8 [5] | 87 [83] | 87 [87] | 51 [43] |
| Astronomical | 20 [20] | 120 [118] | 141 [137] | 131 [129] |
| Balneological | 12 [12] | 115 [115] | 125 [127] | 107 [108] |
| Cosmological | 0 [0] | 0 [0] | 0 [0] | 0 [0] |
| Pharmaceutical | 15 [15] | 234 [231] | 247 [252] | 234 [232] |
| Text | 1 [0] | 1 [0] | 2 [0] | 2 [0] |

Observations:

- The cosmological section (f85-f86) contains **no** label loci in
  either transcription; its text is recorded as circular (C) loci.
- The pharmaceutical section holds the most label loci (234 ZL), but
  almost every token there is unique (234 types for 247 tokens).
  The astronomical section is similarly diverse (131 types / 141
  tokens), while the herbal labels are the most repetitive
  (51 types / 87 tokens).
- Only 56 pages (ZL) / 52 pages (IT) carry labels at all.
- Most frequent repeated label texts (ZL): `o` (6 pages, 12
  occurrences), `s` (6, 11), `y` (5, 12), `am` (5, 5), `okol`
  (5, 5), `otedy` (5, 5). IT shows a similar list (`s`, `o`, `am`,
  `otedy`, `otol`, `otoldy`). All repeats are short, common
  strings; no long label repeats many times.
- Duplicate occurrences: ZL 135 (39 same-page, 96 across pages); IT
  142 (45 same-page, 97 across pages). 407/467 ZL types are singletons.

### Shuffle test

`data/shuffle_results.csv` / `.json`. Primary rows:

| Transcription | R observed | R null mean [2.5%, 97.5%] | p (greater) | E observed | E null mean [2.5%, 97.5%] | p (greater) |
|---|---|---|---|---|---|---|
| ZL | 55 | 58.88 [56, 60] | 0.9993 | 96 | 123.88 [118, 129] | 1.0000 |
| IT | 54 | 58.91 [57, 60] | 1.0000 | 97 | 129.99 [124, 136] | 1.0000 |

Sensitivities (R / E, p greater):

| Variant | ZL | IT |
|---|---|---|
| S1 multi-character | 45 vs 46.96, p=0.981 / 68 vs 70.49, p=0.943 | 44 vs 45.98, p=0.984 / 72 vs 73.92, p=0.895 |
| S2 no '?' | 55 vs 58.88, p=0.9995 / 96 vs 123.86, p=1.0 | 53 vs 57.91, p=0.9999 / 96 vs 123.86, p=1.0 |
| S3 within-section | 55 vs 57.66, p=0.987 / 96 vs 107.57, p=1.0 | 54 vs 57.10, p=0.988 / 97 vs 105.78, p=0.9992 |

**Answer to the pre-registered question: No.** Repeated labels are
not more common than token-frequency chance. In both transcriptions
the observed values sit at or below the 2.5th percentile of the null
for R and E (e.g. ZL R 55 < 56; IT R 54 < 57; E 96 < 118 and 97 <
124). A two-sided reading would indicate *fewer* cross-page repeats
than chance, especially in E - but that direction was not
pre-registered, so it is reported as exploratory, not as a claim. No
positive claim survives the pre-registered rule (p < 0.025 in both
transcriptions was not approached in the "greater" direction).

The depletion is largely a single-character effect: after removing
single-character labels (S1), E moves to 68 vs 70.5 (ZL) and 72 vs
73.9 (IT), i.e. near chance. Those single-character labels come
mostly from key-like sequences (f49v, f57v, f69r). For multi-character
label texts, cross-page repetition is statistically indistinguishable
from chance.

### Controls

- i.i.d. corpus: 0/20 seeds gave p < 0.05 (p-values are conservative
  because R is a discrete statistic with many ties).
- Planted cross-page reuse: E rejects in 5/5 seeds (p = 0.0005, the
  permutation floor); R has no power there by construction.
- Page-specific corpus: R p = 1.0 in 5/5 seeds (depletion detected).

So the test machinery is calibrated: no false positives, power in the
E statistic for genuine reuse, and correct behaviour in the depletion

# B5 - Section vocabulary profiles
## Results

### Section inventory

Table 1. Pages and tokens per section (S1 map). Types = distinct kept tokens.

| section | pages (S1) | ZL pages | ZL tokens | ZL types | IT pages | IT tokens | IT types |
|---|---|---|---|---|---|---|---|
| herbal | f1v-f56v, f57r, f65r-f65v, f66v, f87r-v, f90r1-f90v1, f93r-f96v | 129 | 11,467 | 3,315 | 129 | 11,365 | 3,354 |
| astronomical | f67r1-f68v2 (no f67v2, f68v3), f68v1, f70v2, f70v1, f71r-f73v | 20 | 2,158 | 1,218 | 20 | 2,136 | 1,268 |
| cosmological | f57v, f67v2, f68v3, f69r-f70r2, f85r2, f86v4, f86v3, fRos | 11 | 2,193 | 1,078 | 10 | 1,673 | 878 |
| biological | f75r-f84v except f76r | 19 | 6,351 | 1,445 | 19 | 6,356 | 1,452 |
| pharmaceutical | f88r-f89v1, f99r-f102v1 | 16 | 2,543 | 1,114 | 16 | 2,529 | 1,113 |
| recipes | f103r-f116r | 23 | 10,820 | 3,043 | 23 | 10,673 | 3,093 |

### Which words are section-specific

Table 2. Pre-registered significance summary. `frac p<0.01` is the share of tested
pairs with permutation p < 0.01 (expected 1% under the null). over/under = sign of
delta among significant words.

| section | tested ZL | significant ZL | over | under | frac p<0.01 ZL | tested IT | significant IT |
|---|---|---|---|---|---|---|---|
| herbal | 188 | 66 | 41 | 25 | 0.378 | 180 | 58 |
| astronomical | 58 | 6 | 6 | 0 | 0.138 | 56 | 6 |
| cosmological | 66 | 3 | 3 | 0 | 0.121 | 52 | 0 |
| biological | 144 | 50 | 43 | 7 | 0.382 | 144 | 53 |
| pharmaceutical | 81 | 16 | 16 | 0 | 0.235 | 79 | 14 |
| recipes | 197 | 64 | 42 | 22 | 0.345 | 194 | 57 |
| all | 834 | 205 | 148 distinct | | | 705 | 188 |

Every section has far more tested pairs at p < 0.01 than the 1% expected under the
page-shuffle null (12%-38% observed), and BH keeps the expected false-discovery
proportion among declared words at or below 5%. All six sections therefore show
section-linked vocabulary; the effect is weakest in the small cosmological section.

Table 3. Top six ZL-significant words per section by delta, with the IT outcome for
the same string in the same section (count_section/count_total, delta, IT q).

| section | word | ZL count/total | ZL delta | IT delta | IT q | replicated in IT |
|---|---|---|---|---|---|---|
| herbal | cthor | 40/43 | 3.01 | 2.78 | 0.004 | yes |
| herbal | cthy | 92/99 | 3.00 | 2.83 | 0.004 | yes |
| herbal | kchy | 32/35 | 2.83 | 3.45 | 0.004 | yes |
| herbal | otchol | 25/28 | 2.63 | 2.54 | 0.004 | yes |
| herbal | tchy | 24/27 | 2.60 | | | not tested |
| herbal | ckhy | 29/34 | 2.33 | 2.39 | 0.004 | yes |
| astronomical | oteos | 14/25 | 2.62 | 2.79 | 0.0112 | yes |
| astronomical | oteody | 15/38 | 1.99 | 2.06 | 0.0112 | yes |
| astronomical | otey | 14/54 | 1.40 | 1.27 | 0.0112 | yes |
| astronomical | okeody | 8/33 | 1.32 | 1.30 | 0.0186 | yes |
| astronomical | oteey | 28/141 | 1.09 | 1.03 | 0.0112 | yes |
| astronomical | air | 13/76 | 0.92 | 0.54 | 0.324 | no (q>=0.05) |
| cosmological | otody | 12/26 | 2.23 | | | not tested |
| cosmological | aiir | 9/28 | 1.67 | | | not tested |
| cosmological | ar | 51/339 | 0.78 | 0.78 | 0.0519 | no (q>=0.05) |
| biological | olkain | 26/34 | 2.52 | 2.58 | 0.00389 | yes |
| biological | qol | 104/138 | 2.48 | 2.48 | 0.00389 | yes |
| biological | olchedy | 22/35 | 1.91 | 2.09 | 0.00389 | yes |
| biological | sheckhy | 20/33 | 1.82 | 1.89 | 0.00389 | yes |
| biological | qokedy | 158/265 | 1.80 | 1.79 | 0.00389 | yes |
| biological | lol | 21/35 | 1.80 | 1.48 | 0.00389 | yes |
| pharmaceutical | qokeody | 16/29 | 2.46 | 2.25 | 0.00717 | yes |
| pharmaceutical | qokeol | 25/48 | 2.35 | 2.25 | 0.00717 | yes |
| pharmaceutical | okeol | 31/64 | 2.21 | 2.13 | 0.00717 | yes |
| pharmaceutical | ckhey | 11/25 | 2.03 | 2.05 | 0.00717 | yes |
| pharmaceutical | okol | 21/76 | 1.36 | 1.37 | 0.00717 | yes |
| pharmaceutical | okor | 9/33 | 1.34 | 1.32 | 0.00717 | yes |
| recipes | lkaiin | 39/44 | 2.66 | 2.84 | 0.00808 | yes |
| recipes | lkeedy | 30/34 | 2.62 | 2.50 | 0.0179 | yes |
| recipes | lkar | 22/25 | 2.60 | | | not tested |
| recipes | lkain | 28/32 | 2.57 | 2.58 | 0.0179 | yes |
| recipes | lkeey | 34/39 | 2.54 | 2.58 | 0.0114 | yes |
| recipes | qopchedy | 21/27 | 1.95 | 1.98 | 0.00808 | yes |

The profile is dominated by a few word families, consistent with a stylistic or
register split (the known Currier A/B difference) rather than with identifiable
topics; this design cannot separate the two: `cth-`/`tch-` forms in
herbal, `ote-` forms in astronomical, `qo-` forms in biological, `qo...e-`/`oke-` in
pharmaceutical, `lk-` forms in recipes. Under-representation is also informative:
herbal is depleted of `qokain`, `qokeedy`, `qokal`; biological is depleted of

# C5 Schwartz - REPORT
## Results

### Calibration (5 final seeds)

| corpus | words | types | TTR | mean glyph length |
|---|---|---|---|---|
| ZL (target) | 38,718 | 8,089 | **4.7865** | **4.4788** |
| GEN seeds, mean | 38,718 | 7,925 | 4.8856 | 4.4799 |
| GEN range | - | 7,875-7,987 | 4.848-4.917 | 4.448-4.495 |

Mean TTR is 0.099 from target (registered tolerance 0.10 - **passes on the mean**); mean length is 0.001 from target
(tolerance 0.05 - passes). Per seed, 3 of 5 TTRs are within 0.10 and all lengths are within 0.05. The generator is
therefore calibrated on the two registered targets, at the edge of the TTR tolerance.

### Outcome statistics (999 permutations; Delta in bits)

| corpus | words | types | S_edge | S_dep | hapax rate |
|---|---|---|---|---|---|
| **ZL** | 38,718 | 8,089 | **0.2400** | **0.1800** | **0.6927** |
| IT (replication) | 37,759 | 8,026 | 0.2347 | 0.1657 | 0.6886 |
| LATIN (control) | 20,547 | 5,687 | 0.5802 | 0.0318 | 0.6075 |
| TIMM (control) | 38,000 | 13,128 | 0.2040 | 0.0055 | 0.5846 |
| SHUF (control) | 38,718 | 7,891 | 0.2480 | -0.0036 | 0.5404 |
| **GEN mean (5 seeds)** | 38,718 | 7,925 | **0.2452** | **-0.0030** | **0.5319** |
| GEN SD | - | - | 0.0118 | 0.0008 | 0.0075 |
| GEN range | - | - | 0.2243-0.2534 | -0.0034 to -0.0015 | 0.5224-0.5404 |

All permutation p-values are 0.001, except S_dep for GEN and SHUF where the observed MI is at or below the permutation
mean (p = 0.96-1.0). Magnitudes carry the information (as in E1).

### Pre-registered decision rules applied

| rule | threshold | observed | verdict |
|---|---|---|---|
| 1. S_dep reproduced | \|Delta - 0.1800\| <= 0.010 | mean -0.0030 (diff 0.183) | **NOT reproduced** (5/5 seeds < 0.05) |
| 2. S_edge reproduced | \|Delta - 0.2400\| <= 0.010 | mean 0.2452 (diff 0.0052) | mean passes, but **only 2/5 seeds** within 0.010 -> fails rule 4 |
| 3. Hapax reproduced | \|h - h_ZL\| <= 0.030 | mean 0.5319 (diff 0.1608) | **NOT reproduced** (0/5 seeds) |
| 5. Overall | rules 1 and 3 | - | **the Schwartz procedure does NOT reproduce the residual anomalies** |

**Answer: No.** At the Voynich token/type ratio and mean word length, the Schwartz procedure has essentially *zero*
within-line word dependency (-0.0030 bits, indistinguishable from the within-line shuffled control at -0.0036 and 60x
below ZL's 0.1800), and a much lighter vocabulary tail (hapax 0.532 vs 0.693). Edge-glyph coupling matches ZL on the
mean (0.245 vs 0.240) but with a seed spread 10x the permutation null SD, and E1 already showed edge coupling is
generic (Latin 0.580, Naibbe 0.279), so it is not evidence for this procedure specifically.

The failure is mechanistically expected: with a 10-token copy window and 15% copy share, only ~1.5% of adjacent pairs
are direct copies, so the last glyph of w_i has almost no channel to the first glyph of w_{i+1}. This is consistent
with Schwartz's own admitted failure of the word-to-word link and with VEILLE's summary of it.

Predictions registered: S_dep not reproduced - **confirmed**; S_edge reproduced/overshoot - mean confirmed but not
stable across seeds; hapax "no strong prior" - not reproduced.


# B4 - Label registers: token overlap and label repetition
## Results

### Register inventory (primary cells)

Token occurrences in the 8 primary cells (ZL / IT):

| cell | ZL tokens (types) | IT tokens (types) |
|---|---|---|
| star, alone | 79 (78) | 75 (74) |
| star, inline | 7 (7) | 7 (7) |
| baigneuse, alone | 31 (30) | 32 (32) |
| baigneuse, inline | 34 (33) | 36 (35) |
| herbal, alone | 23 (23) | 15 (15) |
| herbal, inline | 64 (30) | 72 (30) |
| pharma, alone | 242 (229) | 246 (227) |
| pharma, inline | 5 (5) | 6 (6) |
| **total** | **485 (401)** | **489 (398)** |

485/489 occurrences over 35/32 pages; 54/60 are single-character tokens;
10/16 contain '?'. The imbalance is part of the result: the
pharmaceutical register is almost entirely standalone (242 vs 5), the
herbal register is mostly inline, and the herbal "inline" cell is
dominated by non-illustration text (f66r list: 50 loci; f49v key-like
sequence: 26; f57v ring: 5). Only 6 ZL loci in the herbal section come
from ordinary plant pages (5 standalone, 1 inline on f11v).

### Q1 - token overlap across registers

| statistic | ZL obs vs null mean [2.5, 97.5] | p(low) | IT obs vs null | p(low) |
|---|---|---|---|---|
| **O_within (primary)** | **4 vs 13.62 [9, 18]** | **0.0001** | **7 vs 12.51 [8, 17]** | **0.0092** |
| O_all | 39 vs 50.67 [45, 56] | 0.0002 | 31 vs 36.11 [31, 41] | 0.037 |
| O_T | 39 vs 47.19 [42, 52] | 0.0011 | 31 vs 33.69 [29, 38] | 0.168 |

The primary statistic passes the pre-registered rule in both
transcriptions: overlap between the alone and inline registers of the
same section is far lower than chance. The overlap that is observed is
tiny and entirely in two sections: ZL balneological 2 shared types
(`otedy`, `otoly`), ZL herbal 2 (`f`, `y`), ZL astronomical and
pharmaceutical 0. IT: balneological 4 (`dal`, `okar`, `otedy`, `otoly`),
herbal 2 (`f`, `y`), pharmaceutical 1 (`dy`), astronomical 0. The
type-set version `O_T` is not significant in IT.

### Q2 - repeated labels within vs across registers

| statistic | ZL obs vs null mean [2.5, 97.5] | p(high) | IT obs vs null | p(high) |
|---|---|---|---|---|
| **W (primary)** | **111 vs 81.67 [70, 97]** | **0.0001** | **147 vs 122.19 [107, 139]** | **0.0015** |
| W_pages | 55 vs 45.42 [37, 54] | 0.0247 | 75 vs 67.35 [57, 77] | 0.080 |

Of ZL's 190 occurrence pairs of repeated types, 111 are same-cell and
79 cross-cell (47 repeated types, 30 spanning more than one cell); IT:
208 pairs, 147 same-cell, 61 cross-cell (48 types, 25 spanning). The
primary statistic passes the rule in both transcriptions, but the
cross-page version does not: it is suggestive in ZL only (p = 0.0247)
and not significant in IT (p = 0.080). The W excess comes from
same-page pairs: ZL same-page 56 observed vs 36.25 expected, IT 72 vs
54.85. It is also driven by very short frequent tokens: ZL `y` (11
occurrences, 4 cells, 28 same-cell pairs of 55) and `o` (9 occurrences,
2 cells, 28 of 36).

### Sensitivities (pre-declared unless marked)

Observed vs null mean, one-sided p (Q1 O_within / Q2 W):

| variant | ZL | IT |
|---|---|---|
| S2 multi-character tokens only | 2 vs 3.15, p=.31 / 21 vs 19.6, p=.30 | 5 vs 3.76, p=.89 / 27 vs 28.2, p=.82 |
| S3 tokens without '?' | 4 vs 13.4, p=.0001 / 111 vs 81.9, p=.0004 | 7 vs 11.6, p=.024 / 119 vs 100.2, p=.008 |
| S4 without diagram/key-like pages f49v f57v f66r f69r | 2 vs 2.63, p=.47 / 20 vs 19.2, p=.45 | 5 vs 3.26, p=.96 / 26 vs 27.7, p=.89 |
| S5 strict b3 subset | 4 vs 13.66, p=.0001 / 111 vs 81.5, p=.0004 | 6 vs 12.03, p=.003 / 147 vs 121.6, p=.0016 |
| S6 comment-based sections | 2 vs 6.81, p=.004 / 36 vs 25.4, p=.001 | 5 vs 6.72, p=.23 / 54 vs 46.1, p=.022 |
| S8 full qualifier taxonomy | 24 vs 55.3, p=.0001 / 279 vs 211.3, p=.0001 | 20 vs 53.3, p=.0001 / 326 vs 251.3, p=.0001 |
| POST-HOC page-level null (mode shuffled within page) | 4 vs 7.38, p=.049 / 111 vs 103.4, p=.15 | 7 vs 6.94, p=.64 / 147 vs 144.0, p=.35 |

Reading: the two primary claims survive only S3 (tokens without '?')
and S5 (strict b3). They **vanish** when single-character tokens are
removed (S2), when the key-like/diagram pages are removed (S4), and
under the stricter page-level null (post-hoc). S8 stays strong, but it
is the taxonomy that is most sensitive to format effects (it separates
zodiac/short labels from names). The effect is therefore carried by

# C6 - Transcription robustness of the three strongest text findings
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


# D4 - Scribe attribution from text features
## Method (summary; full detail in PRE-REGISTRATION.md)

Per page: 40 suffix-class frequencies (top 20 two-character and top 20
three-character word endings), h2 (conditional character entropy), TTR,
Herdan C, mean and sd word length, short (<=3) and long (>=8) token fractions
= **47 features**, z-scored. (The pre-registration text says 46 dimensions;
that was an arithmetic slip - the listed feature set is 40 + 7 = 47. The
feature list, not the count, governed the analysis.)

- k-means, k = 2..10, 200 restarts, seed 0; k chosen by silhouette.
- Diagonal-covariance GMM, k = 1..10, 20 restarts, seed 0; k chosen by BIC.
- Agreement with Currier A/B: adjusted Rand index (ARI), normalised mutual
  information (NMI), Hungarian best-match accuracy.
- Controls: permutation null (1000 shuffles), token-resampling null (100
  structureless corpora with the same page sizes and unigram pool, whole
  pipeline rerun), split-half reliability (odd/even lines), and
  cross-transcription replication.

## Results

### 1. The dominant, reliable structure is 2 groups, and it is Currier A/B

| GMM k | BIC | ARI vs Currier |
|---|---|---|
| 1 | 25701.6 | 0.000 |
| **2** | 22213.1 | **0.857** |
| 3 | 21576.9 | 0.592 |
| 4 | 20801.4 | 0.439 |
| 5 | 20177.0 | 0.343 |
| **6** | **20126.6** | 0.294 |
| 7 | 20210.5 | 0.252 |

- k = 2: ARI 0.857, NMI 0.806, best-match accuracy 0.963, permutation
  p = 0.001. k-means gives ARI 0.837 at k = 2.
- Contingency at k = 2: one cluster = 102 A pages + 0 B; the other = 7 A + 80 B.
- Silhouette: k = 3 0.1463 vs k = 2 0.1462 (a tie), k = 5 0.128; the
  Calinski-Harabasz index is maximal at k = 2 (33.5, decreasing afterwards).
- PCA-10 + full-covariance GMM (67% variance retained): BIC minimum at
  **k = 2**, ARI 0.937.

### 2. BIC prefers 5-7 groups, but that structure is shallow and unstable

The BIC minimum is k = 6, but the curve is almost flat from 5 to 7
(20177.0 / 20126.6 / 20210.5; the k5-k6 gap is 50 BIC units, ~1.4% of the
3488-unit gain from k = 1 to k = 2).

- ARI vs Currier at k = 5 is 0.343 and at k = 6 is 0.294 (permutation
  p = 0.001, but see the resampling control below).
- Split-half ARI: **k = 2: 0.896; k = 6: 0.441** (pre-registered k*);
  post hoc k = 5: 0.480. Pre-registered reliability threshold 0.50 -> the
  k = 6 solution is not reliable, and k = 5 is borderline below it.
- Cross-transcription ARI (ZL vs IT): k = 2: 0.979; k = 5: 0.890;
  k = 6: 0.665. The BIC-best k differs between transcriptions
  (ZL 6, IT 5, suffix-only features 7): the exact k > 2 is not stable.
- Composition: k = 2 is essentially Currier; k = 5/6 split mostly Currier A
  into 3-4 groups and B into 2-3. NMI with Currier falls from 0.806 (k = 2)
  to 0.561 (k = 5) / 0.528 (k = 6), while NMI with the manuscript section
  rises from 0.285 (k = 2) to 0.404 (k = 5) / 0.423 (k = 6). At k = 6 one
  cluster contains all 19 pages of the "B" balneological section (plus 10
  star-section and 1 text-only page).

### 3. Controls

**Permutation null (1000 shuffles of Currier labels).** k = 2 observed 0.857,
null 95th percentile 0.012, p = 0.001; k = 5: 0.343 vs 0.013, p = 0.001;
k = 6: 0.294 vs 0.010, p = 0.001.

**Token-resampling null (100 structureless corpora, same page sizes and
unigram pool).**

| Statistic | Null mean | Null 95th pct | Observed |
|---|---|---|---|
| max silhouette | 0.081 | 0.096 | 0.146 |
| BIC gain over k = 1 | 1393 | 1601 | 5575 |
| ARI(k = 2, Currier) | 0.063 | 0.136 | 0.857 |
| ARI(BIC-best k, Currier) | 0.288 | 0.365 | 0.294 |

Null BIC-best k was 2 in 53, 3 in 36 and 4 in 11 of 100 runs; null
silhouette-best k was 2 in 96. So: real page-level structure exists far
beyond sampling noise, and the k = 2 solution's Currier agreement is far
beyond the null; but the BIC-best solution's Currier agreement (0.294) sits
at the 47th percentile of the null - completely ordinary for a 6-cluster
partition of structureless data. The BIC-best k = 6 exceeds the null range
(2-4), which points to real non-Gaussian/section structure, not to a scribal
partition.

### 4. Feature ablation and robustness sets

- Suffix-only (40 dims): silhouette best k = 2 (0.156), BIC best 7,
  ARI at k = 2 = 0.876. Suffix classes alone carry the A/B signal.
- All pages (n = 192, including 3 without Currier): ARI on the A/B subset at
  k = 2 = 0.876.
- IT replication: BIC best k = 5, ARI at k = 2 = 0.877. Currier labels are
  identical in ZL and IT (ARI 1.0) - they are not independent evidence.

## Verdict against the pre-registered decision rules

- **2-structure supported** required BIC-best k in {2, 3} AND ARI(k = 2) >=
  0.30 with p <= 0.01. The alignment clause passes (0.857, p = 0.001); the
  BIC-k clause fails (k* = 6). **Not literally supported.**
- **5-structure supported** required BIC-best k in {4, 5, 6} AND split-half
  ARI >= 0.50 AND ARI(k = 5) < 0.30. The first passes, the second fails
  (0.441) and the third fails (0.343). **Not supported.**
- Literal outcome: **other structure (BIC k = 6) with no reliable structure
  beyond k = 2**.

Substantively, the evidence is consistent and one-sided: text features
robustly recover **2 groups that are Currier A/B** (ARI 0.86, split-half
0.90, cross-transcription 0.98, far outside every null). There is **no
reliable evidence for about 5 groups** at page level: the k = 5-7 solutions
are BIC-favoured but unstable across half-pages and transcriptions, and they
track manuscript sections rather than a stable 5-way partition. This does not
refute Davis's five hands; it says page-level text statistics do not
recover them.


# B9 paragraph chaining: does a paragraph's initial word depend on the previous paragraph's final word?
## Results

### 1. The paragraph chain shows no dependence

CHAIN pairs, ZL (N = 533), Null W:

| statistic | observed | null mean | null 95th pct | excess | NMI excess | p |
|---|---|---|---|---|---|---|
| **M_letter** | 0.1375 | 0.1250 | 0.1499 | +0.0125 | +0.0047 | **0.230** |
| M_first | 0.1491 | 0.1576 | 0.1837 | -0.0085 | - | 0.679 |
| OR_G (two-sided) | 1.345 | 1.388 | 2.823 | -0.043 | - | 0.629 |
| M_type | 7.769 | 7.813 | 7.884 | -0.0435 | - | 0.841 |
| dLL | -0.313 | -0.287 | -0.247 | -0.0262 | - | 0.875 |
| EQ | 0.000 | 0.0003 | 0.0019 | -0.0003 | - | 1.000 |
| R2 | 0 | 0.62 | 2 | -0.62 | - | 1.000 |

The smallest p in the confirmatory family is 0.230, so no test is significant
after Holm (all adjusted p = 1.0). The pre-registered NMI effect threshold
(0.02) is missed by a factor of four. No exact final-to-initial word repetition
occurs (EQ = 0; the null expects 0.14 on average) and no pair type repeats
(R2 = 0 vs 0.62).

- Section-level shuffle (Null S): ZL observed 0.1113 vs null 0.1106
  [95th pct 0.1382], p = 0.464.
- Line-adjacent chain only (CHAIN_ADJ): excess +0.0045 bits, NMI excess
  +0.0020, p = 0.379.

### 2. IT replication

IT CHAIN (N = 566): M_letter 0.1142 vs null 0.1161 [0.1400], excess -0.0019,
NMI excess -0.0011, p = 0.544; M_first p = 0.440; OR_G 2.113 vs 1.160
[2.551], p = 0.126; M_type p = 0.987; dLL p = 0.998. Null S p = 0.645. Nothing
replicates, nothing is nominally significant.

### 3. First-to-first and last-to-last

M_letter between consecutive paragraph initials (FF): ZL +0.0085 bits,
p = 0.276; IT +0.0041, p = 0.370. Between consecutive paragraph finals (LL):
ZL -0.0062, p = 0.638; IT +0.0074, p = 0.282. Neither direction chains.

### 4. Effect size against within-paragraph dependence

Same statistic (M_letter), same sample size (N = 533 pairs, 200 subsamples,
exchange null within page), NMI excess:

| pair set | ZL | IT | detection rate at p <= 0.05 (ZL) |
|---|---|---|---|
| CHAIN (between paragraphs) | +0.0003 | -0.0024 | 0.00 |
| WI (initial vs final, same paragraph) | +0.0089 | +0.0036 | 0.32 |
| LINE (line boundary, same paragraph) | -0.0003 | -0.0001 | 0.04 |
| ADJ (adjacent words) | +0.0596 | +0.0557 | 1.00 |

At full N the picture is the same: WI +0.0244 bits (p = 0.037, not confirmed:
IT p = 0.220), LINE -0.0026 (p = 0.766), ADJ +0.1668 (p = 0.001, NMI excess
0.0672). Chaining is about 30 times weaker than within-paragraph
initial-to-final dependence and about 200 times weaker than adjacent-word
dependence; line boundaries show no dependence either. The only within-paragraph
dependence that is clearly present is local word-to-word.

### 5. Latin control: the test does detect chaining in real prose

Caesar (N = 457): CHAIN M_letter 0.2536 vs null 0.2180 [0.2537], excess
+0.0356 bits, NMI excess 0.0200, p = 0.052 (CHAIN_ADJ p = 0.041); LINE
+0.0271 (p = 0.001), ADJ +0.0349 (p = 0.001). Augustine (N = 1,104): CHAIN
+0.0183 bits, NMI excess 0.0050, p = 0.114; FF p = 0.023; LL +0.1106
(p = 0.001); LINE and ADJ p = 0.001. At the matched N = 533 the Caesar chain
has NMI excess 0.0206 with 68% detection, the Augustine chain 0.0063 with 22%.
Real Latin prose at this sample size produces the chain effect that is absent
in the Voynich.

### 6. Generator control

The TIMM self-citation text on the ZL skeleton has CHAIN M_letter 0.3963 vs
null 0.3424 [0.3849], excess +0.0539 bits, NMI excess 0.0148, p = 0.016
(LINE p = 0.086, ADJ p = 0.001, WI p = 0.944). A known generator does produce
detectable final-to-initial dependence across paragraph boundaries, stronger
than the Voynich's.

### 7. Power check

Copy mechanism (successor copies predecessor with probability q): detection

# D2 - Ink, pigment and page anomalies in the Yale scans of MS 408
## Results

### 1. Scan-level statistics (40 pages)

| quantity | min | median | max |
|---|---|---|---|
| paper L* (bg_L) | 68.7 | 73.0 | 77.6 |
| Otsu ink threshold | 36.5 | 40.4 | 51.8 |
| ink 5th percentile L* | 1.5 | 2.6 | 3.7 |
| contrast (bg_L - ink L5) | 66.2 | 70.6 | 75.8 |
| ink coverage | 0.071 | 0.104 | 0.222 |
| stroke radius proxy (px) | 1.0 | 1.0 | 16.0 |

- **Dark cores are saturated near-black** (L5 = 1.5-3.7) on every page. Their median chroma is therefore not a pigment measure: `ink_b` lies within 0.001 of -0.951 on 25 of 40 pages (a JPEG near-black plateau) and its cross-page MAD is 4.7e-8.
- **Stroke-width proxy is degenerate at 1600 px width**: median ridge distance is exactly 1.0 px on 39/40 pages (strokes are ~2 px wide at this scale); only 68r, a dark astronomical diagram with large filled discs, gives 16.0 px. This metric needs full-resolution derivatives to be informative.
- Background L* spans 9 L* units between pages and the top-minus-bottom paper gradient spans -18.2 (58v) to +14.9 L* (73r). Illumination/capture differences are large and must be assumed in every between-page comparison.

### 2. Stage-1 pre-registered calls

- **A1 page outliers: 17 calls, of which 15 are retracted.** 15 were on `ink_b` with z between 2.8e6 and 1.9e8 - numerically meaningless because the reference MAD is 4.7e-8 (see above). The 2 remaining calls are `coverage` on 40v (0.222, z=3.98) and 95v (0.221, z=3.97) against a median of 0.104 with a noise floor of 0.006. Their stage-2 deep fraction is the lowest of all pages (0.38 and 0.36), i.e. their ink mask is dominated by mid-tone wash/illustration rather than deep strokes; high coverage there is expected and is not evidence of retouching.
- **A2 section pigment: 2 sections called (balneological, recipes) on `ink_a` and `ink_b`, both retracted** for the same near-zero-MAD degeneracy. Section medians of median ink chroma are not interpretable.
- **A3 retouching: 1 hit (40v: dark tail 0.275, BC 0.845, valley depth 0.557), but the synthetic positive control was NOT flagged** (BC 0.926 but no valley). Per the pre-registration A3 is insensitive and the 40v hit is not trusted.
- **A4 tile anomalies: 13/40 pages flagged** (3r, 75v, 77v, 79r, 80v, 82v, 84r, 95v, 104r, 106r, 108r, 114r, 116r; 6-22 tiles each). The internal half-page control flagged **13/80 halves at |z| > 4** against ~0 expected under a normal model, so the tile-contrast distribution inside a page is not unimodal (text vs drawing regions differ systematically). A4 is not specific and its flags are not interpreted as ink anomalies.

### 3. Stage-2 pre-registered calls (fixed contrast, L < bg_L - 25)

- **S2-A1 page outliers: none.** Noise floor from repeat derivatives: wash_b 0.60, deep_frac 0.006, stroke radius 0.0, coverage 0.002, bg tile SD 0.16.
- **S2-A2 section pigment: none.** Robust z of `wash_db` (wash b* minus paper b*) was 0.13 herbal, -0.68 astronomical, -0.76 balneological, 0.35 pharmaceutical, -0.28 recipes; all |z| < 2.5. Descriptive medians (not significant): pharmaceutical +3.13, herbal +2.76, zodiac +2.54, recipes +2.08, astronomical +1.42, balneological +1.29, Rosettes -0.34. The repeat noise floor (0.60) is of the same order as these differences, so no pigment claim is made.
- **S2-A3 two-layer evidence: none, and the test is non-diagnostic.** The synthetic retouch gave dBIC = 3.0e5 but valley25 = False and deep fraction 0.684 below the 0.777 threshold, so it was not flagged (insensitive, as in stage 1). Worse, the paper-region negative control failed: `dBIC_paper` is 2.8e4 in median (1.6e4 - 7.9e4) and > 10 on all 40 pages, i.e. the BIC prefers two Gaussians even for blank parchment. The BIC test therefore cannot distinguish two inks from ordinary non-Gaussian intensity structure.
- **S2-A4 background anomalies: none** (tile paper SD 1.6-5.7, all robust |z| < 3.5).
- Illumination check: corr(deep_frac, bg_L) = -0.24, no strong confounding of that metric; but paper gradients of +-18 L* across a page remain.

### 4. Retouching, pigment by section, two ink layers - summary

- **Retouching**: no page shows a signature that survives its control. The two candidate pages (40v, 95v) are explained by dense illustrations, and every pre-registered retouch test failed its positive control, so the honest statement is *no evidence, with low sensitivity*, not *no retouching*.
- **Pigment by section**: no significant difference (stage 2); descriptive wash hue differences are within the repeatability noise.
- **Two ink layers**: no evidence, and the only pre-registered detector (BIC) is invalidated by its paper negative control.


# B10 meter: line lengths, syllable proxy and line-final constraints in the Voynich text
## Results

### 1. Line-length distributions

| corpus | lines | words/line mean (CV) | syllables/line mean (CV) | N_eff | top-3 share | mode |
|---|---|---|---|---|---|---|
| ZL | 4,077 | 8.49 (0.353) | 10.91 (0.410) | 17.64 | 0.237 | 14 |
| IT | 4,084 | 8.41 (0.346) | 10.95 (0.408) | 17.66 | 0.234 | 14 |
| Caesar, fixed wrap | 2,741 | 7.20 (0.153) | 16.87 (0.088) | 6.14 | 0.701 | 17 |
| Sallust, fixed wrap | 2,978 | 7.31 (0.140) | 17.14 (0.087) | 6.11 | 0.684 | 17 |
| Caesar, ragged wrap | - | - | - (0.384) | 23.83 | - | - |
| Sallust, ragged wrap | - | - | - (0.383) | 24.13 | - | - |
| Aeneid | 9,792 | 6.45 (0.150) | 14.50 (0.082) | 4.70 | 0.794 | 14 |
| Georgics | 2,167 | 6.48 (0.144) | 14.53 (0.074) | 4.45 | 0.808 | 14 |

The Voynich syllable distribution is broad: its most common length (14) holds
only about 8% of lines, and the top three lengths hold 23.7%. Hexameter puts
79-81% of lines on three lengths. Even Latin prose wrapped at the same width
puts 68-70% on three lengths.

### 2. Regularity (pre-registered S1)

CV of syllables per line is 0.410 (ZL) and 0.408 (IT), against 0.088 for
fixed-width prose and 0.080 for hexameter. Under the pre-registered formula,
S1 is **inconclusive**: the rule required CV(prose) >= CV(verse) + 0.01, and
0.088 vs 0.080+0.01 just fails. The raw numbers are not ambiguous in substance,
though: the Voynich is about five times more variable than either control (4.7x prose, 5.1x verse). When prose
is wrapped ragged-right with the actual Voynich line-width distribution, its CV
is 0.384 (Caesar) and 0.383 (Sallust), i.e. the Voynich (0.410) is slightly
*more* variable than manuscript-like prose and five times more variable than
hexameter. There is no excess regularity.

### 3. Preferred lengths (pre-registered S2)

N_eff of syllable counts: ZL 17.64, IT 17.66, hexameter 4.66, prose 6.16,
layout null 8.11 (tight greedy wrap of the Voynich word stream at width 53).
The pre-registered ratio is 17.64/8.11 = **2.18**, far above the 0.95
prose-like threshold and nowhere near the verse-like requirement
(N_eff <= 1.25 x 4.66 = 5.83). Verdict: **prose-like**, in the sense of no
preferred-length structure.

A layout-preserving null (same multiset of line character lengths, shuffled
assignment, breaks at word boundaries) gives 17.05 [16.86, 17.24] for ZL and
17.02 [16.83, 17.21] for IT. The observed N_eff is *above* this null, i.e. the
real lines are slightly less peaked than pure character fitting predicts. For
calibration, the same null gives 6.58 for the Aeneid against an observed 4.70,
and 7.30 for Caesar against 6.14: the metric does detect the metrical
compression of verse (29% below the character null), while the Voynich goes the
other way (+3.4%).

### 4. Line-final constraint (pre-registered S3)

| corpus | V (syllables) | V (char length) | V (last 2 chars) | final syll mean | middle | penultimate | r(final, rest) |
|---|---|---|---|---|---|---|---|
| ZL | 0.079 | 0.109 | 0.341 | 1.27 | 1.29 | 1.28 | +0.067 |
| IT | 0.084 | 0.124 | 0.346 | 1.25 | 1.32 | 1.30 | +0.065 |
| Caesar | 0.055 | 0.068 | 0.045 | 2.36 | 2.22 | 2.32 | -0.533 |
| Sallust | 0.049 | 0.055 | 0.034 | 2.35 | 2.25 | 2.33 | -0.471 |
| Aeneid | 0.314 | 0.298 | 0.209 | 2.37 | 2.04 | 2.80 | -0.340 |
| Georgics | 0.300 | 0.277 | 0.200 | 2.33 | 2.07 | 2.84 | -0.328 |

By syllable count, the Voynich final word is not special: V = 0.079 (ZL),
bootstrap CI [0.063, 0.095], against prose 0.049 and hexameter 0.311. The
pre-registered score is r = (0.079-0.049)/(0.311-0.049) = **0.11**: prose-like.
The position profile is flat (first 1.33, second 1.24, middle 1.29, penult 1.28,
last 1.27 syllables). Hexameter shows the expected cadence instead: the
penultimate word averages 2.80 syllables versus 2.04 in the middle (+37%), and
98% of its final words are 2-3 syllables.

The picture changes for ending identity: the final-vs-middle V on the last two
characters is 0.341 (ZL) and 0.346 (IT), p ~ 0, versus 0.045/0.034 in prose and
0.209/0.200 in hexameter. So the Voynich line end is a strongly constrained
*morphological* slot (corroborating B6's line-final suffix grammar, V = 0.113
there), but it is not a constrained *metrical* slot: the final word does not
occupy a fixed length or syllable position. Cross-language V magnitudes on
different ending inventories are indicative only; the within-corpus
final-vs-middle contrast is the valid part.

Compensation tells the same story. Fixed-width prose has r(final, rest) = -0.53
because a long final word forces a shorter rest (a layout artifact; ragged
prose gives -0.15 to -0.08). Hexameter gives -0.34 because the final foot is
## Verdict

**Not metrical.** The Voynich line behaves like ragged-right prose in every
length statistic: CV of syllables per line around 0.41 (prose 0.09-0.38
depending on layout model, hexameter 0.08), no preferred lengths (N_eff 17.6
vs 4.7 in hexameter), and no metrical specialization of the final word
(V = 0.08 by syllables, flat position profile, zero compensation). The one
strong line-position effect is morphological: line-final words have distinctive
endings (V = 0.34 on the last two characters), stronger than in hexameter, but
without the fixed metrical slot that defines verse finals. The honest summary
is: a decorated line end, not a measured line.


# D6 - Full-resolution audit of the D2 ink anomaly analysis
## Results

### 1. Scan statistics at full resolution (12 pages)

| quantity | min | median | max |
|---|---|---|---|
| paper L* (bg_L) | 69.0 | 72.6 | 76.1 |
| Otsu ink threshold | 36.9 | 42.8 | 51.8 |
| ink 5th percentile L* | 1.5 | 2.6 | 3.2 |
| contrast (bg_L - ink_L5) | 66.4 | 69.9 | 73.1 |
| ink coverage | 0.080 | 0.116 | 0.222 |
| stroke radius proxy (px) | 1.0 | 1.0 | 1.0 |
| local paper field range (L*) | 17.2 | 28.2 | 32.6 |
| local field gradient, top-bottom (L*) | -0.9 | +2.4 | +6.4 |

The Otsu threshold spans the same 15 L* as at 1600, and the dark cores are still saturated near-black (ink_L5 1.5-3.2), so median core chroma remains a JPEG artifact, not a pigment measure. **ink_b is numerically unchanged by resolution**: 40v 12.684 vs 12.684, 95v 12.20 vs 12.03, 3r -0.951 vs -0.951 (all within 0.18). 5/12 pages still sit on the near-black plateau (-0.951).

### 2. Stage-1 calls at full resolution

- **A1 page outliers: 6 calls.** 40v coverage z=5.21 and ink_b z=11.48; 95v coverage z=5.20 and ink_b z=11.05; 75v ink_b z=5.65; 68r ink_L5 z=-4.50. The ink_b calls are not pigment evidence (ink_b tracks illustration/wash content, and its cross-page MAD at 1600 was 4.7e-8); the coverage calls are the same illustration-dense pages as in D2; 68r ink_L5 is z=-2.68 against D2's 40-page reference, i.e. reference-set-driven, not resolution-driven.
- **A2: descriptive only** (n=2 per section). Section medians of ink_a/ink_b differ (balneological ink_a z=4.76 descriptive; herbal and pharmaceutical ink_b z=5.4-5.5 descriptive), but with 2 pages per section these are not calls and are dominated by illustration content.
- **A3 retouching: 1 hit (40v)**, exactly as at 1600 (dark tail 0.275, BC 0.843, valley depth 0.588), **but neither full-resolution synthetic control was flagged** (plain: F=0.000, BC=0.924, valley no; halo: same). A3 is insensitive at full resolution too, so the 40v hit is not trusted.
- **A4 tile anomalies: 6/12 pages** (67r, 75v, 93v, 95v, 104r, 116r). The internal half-page control flags **6/24 halves at |z|>4** (normal expectation ~0), so the tile-contrast distribution is not unimodal and A4 remains non-specific.

### 3. Stage-2 calls at full resolution

- **S2-A1 page outliers: 2 calls.** 68r bg_tile_sd z=4.17 (5.92 vs median 3.5) and 95v cov25 z=3.83 (0.212). Against D2's 40-page reference these are z=2.23 and 2.87, below threshold: the calls come from the 12-page reference MAD, not from resolution (R1 z-drift for both metrics <= 1.43).
- **S2-A2: descriptive only.** wash_db section medians: astronomical 0.38, balneological 2.33, herbal 3.36, pharmaceutical 3.53, recipes 0.54, zodiac 2.25 (global 2.59); no call is possible with n=2.
- **S2-A3 two-layer evidence: none, and again non-diagnostic.** Both synthetic controls give huge dBIC (2.98e5, 3.03e5) but valley25 = False and deep_frac 0.684/0.713 below the 0.777 threshold, so they are not flagged. The paper-region negative control fails on all 12 pages (dBIC_paper 1.0e4-3.2e4, median 2.1e4): the BIC prefers two Gaussians even for blank parchment.
- **S2-A4 background anomaly: 1 call** (68r, same bg_tile_sd as S2-A1; z=2.23 against the D2 40-page reference).

### 4. Controls

| control | result |
|---|---|
| C1 repeat fetch 3r | byte-identical (md5 match); repeat noise floor 0 |
| C1 codec (q90 re-encode) | ink_L5 0, contrast 0.003, stroke_radius 0, coverage 0, ink_b 0; wash_b 0.004, deep_frac 0.0001, cov25 0, bg_tile_sd 0.001 |
| C2 synthetic retouch, full res | **NOT flagged** by A3 or S2-A3 (both variants) |
| C3 paper dBIC <= 10 | **fails on 12/12 pages** (1.0e4-3.2e4) |
| C4 halves | 6/24 flagged at |z|>4 (non-specific) |
| C5 half-width 67r | coverage 0.1161 vs 0.1168, ink_L5 identical (2.647), Otsu identical (41.99), stroke radius 1.0 vs 1.0 |

The codec noise floor is essentially zero for most metrics, so the D2 '3x noise floor' clause is nearly vacuous at full resolution - the calls are governed almost entirely by |z| > 3.5.

Why the synthetic retouch is not detected: the ink it darkens is already near-black (band ink median 1.8 L*, MAD 0.8). Darkening by 25% moves the band median to 1.3 L*, a shift of 0.5 L* - below one MAD - and leaves the global dark-tail fraction at 0. The control construction is a near-no-op on saturated ink, so it cannot establish sensitivity of any percentile-based retouch test. This is a limitation of the control as much as of the detector.

### 5. Does resolution change any verdict? (R1, R2)

**R1 metric drift** (full-res minus 1600, in D2 40-page MAD units):

| stage | metric | max abs(z_delta) | median abs(z_delta) | resolution-sensitive? |
|---|---|---|---|---|
| 1 | ink_L5 | 0.61 | 0.09 | no |
| 1 | contrast | 0.29 | 0.06 | no |
| 1 | coverage | 0.14 | 0.03 | no |
| 1 | ink_b | 3.6e6 | 1.1e3 | flagged, but values are unchanged (<= 0.18); the 1600 MAD is 4.7e-8 |
| 1 | stroke_radius | - | - | ratio 1.0 on 11/12 pages; 68r 16.0 -> 1.0 |
| 2 | wash_b | 0.82 | 0.14 | no |
| 2 | deep_frac | 0.53 | 0.03 | no |
| 2 | cov25 | 0.37 | 0.03 | no |
| 2 | bg_tile_sd | 1.43 | 0.14 | no |
| 2 | stroke_radius25 | - | - | ratio 1.0 on 12/12 pages |

**R2 call sets** (D2 at 1600 restricted to the same 12 pages vs D6 at full res): every family whose raw set differs is explained by a known non-diagnostic metric or by the reference population:

- A1 differs: D2 called ink_b on 7 pages plus coverage on 40v and 95v; D6 calls ink_b on 3 pages plus coverage on 40v and 95v plus 68r ink_L5. The ink_b sets are uninterpretable at both scales; 68r ink_L5 is z=-2.68 against the 40-page reference. The two coverage calls are identical.
- A3 identical (40v only, untrusted at both scales).
- A4 differs in membership (3r and 82v drop, 67r and 93v appear) but is non-specific at both scales (half control 6/24 at full res, 13/80 at 1600).
- S2-A1 differs (2 new calls), both z < 3 against the D2 reference. S2-A4 differs by the same 68r call. S2-A3 identical (empty).

**Verdict: resolution changes no D2 verdict that rests on an interpretable metric.** The only R1-flagged metric (ink_b) is numerically unchanged and was already declared non-diagnostic; stroke radius remains degenerate at full resolution (median 1.0 px on 12/12 pages; on 3r the ridge distance distribution is p50 1, p90 2, p95 5.4, p99 101, max 215 - the 'ridge' set mixes 1-px antialiasing with the interiors of large filled illustration areas, so it is not a stroke-width measure at any scale).

### 6. Illumination-gradient handling (explicit)

- **Between pages:** paper L* spans 7 units (69.0-76.1). **Within a page:** the 16x16 local paper field spans 17-33 L* and its top-bottom gradient runs from -0.9 to +6.4 L*. Illumination variation is of the same order as, or larger than, the ink contrasts being tested; no flat-field targets exist in these scans.
- **Inherited metric bug:** D2's `bg_grad` (and my exact replication) computes the top tile row minus the right tile column, not top minus bottom, because of the index expression `tmed[7::8]`. It is not used by any call; the corrected gradient is `bg_field_grad_topbot` in `metrics2_full.csv`.
- **Effect on calls:** the 40v coverage call is illumination/threshold-driven: z 5.21 falls to 0.76 under flat-field Otsu (coverage 0.222 -> 0.147). 95v is attenuated (z 5.20 -> 1.95, coverage 0.222 -> 0.190). Both disappear, so by the pre-registered rule both are illumination-explained. In the opposite direction, the flat-field variant produces new stage-1 calls on 67r (ink_L5_flat z=-4.58, contrast_flat z=3.88) and 68r (ink_L5_flat z=-3.56), and the local-contrast stage-2 variant produces 67r wash_db_loc z=-5.02, 68r deep_frac_loc z=4.92 and 73v deep_frac_loc z=3.84. The local field also lowers cov25 (by up to 0.048) and raises deep_frac (by up to 0.17) on several pages.
- **Correlation check:** corr(deep_frac, bg_L) = -0.46 across the 12 pages, below the |r| > 0.5 confounding rule but not negligible; deep_frac is not strongly confounded with overall page brightness, yet the within-page gradient effects above remain.
- **Interpretation:** with a strong gradient, the global threshold makes ink masks mean different things in different page regions. Correcting with a local field moves individual pages across the |z|>3.5 line in both directions. There is no external truth in these scans to say which field is right (the paper mask includes tinted parchment and illustration shading), so fixed-contrast calls at the page level remain conditional on the illumination model. The pre-registered primary calls use the global bg_L for comparability with D2; the local variants are reported as sensitivity, not as verdicts.

## Summary - status of each D2 verdict

| D2 family | D2 (1600) | D6 (full res) | Verdict changed? |
|---|---|---|---|
| A1 page outlier | no trusted call | no trusted call (same coverage pages; ink_b non-diagnostic; extra call reference-driven) | no |
| A2 section pigment | calls retracted | not testable (n=2/section), descriptive only | no |
| A3 retouching | hit untrusted, control insensitive | hit untrusted, control insensitive | no |
| A4 tile anomaly | non-specific | non-specific | no |
| S2-A1 | none | 2 calls, reference-driven (z 2.2-2.9 vs D2 ref) | no |
| S2-A2 | none | not testable, descriptive only | no |
| S2-A3 two layers | none, BIC invalidated | none, BIC invalidated again | no |
| S2-A4 | none | 68r, reference-driven | no |


# X1 - Is a refill always visible?
## 4. Results

All twelve pre-registered predictions pass (`src/check.js`, outputs `data/results.json`, `data/cases.csv`, `data/profiles.csv`).

| ID | What it tests | Outcome | Numbers |
|---|---|---|---|
| P1 | identical histories (control) | pass | same-path diff 0; analytic vs RK4 `1.03×10^-13 q0` |
| P2 | volume conservation, 18 runs | pass | worst residual `1.86×10^-15 C` |
| P3 | L0, refill mid-stroke, V > 0 | **not identifiable** | max diff 0; `V_end = 0.4667C` in both |
| P4 | L0, exhaustion, 1 refill vs 2 | **event yes, split no** | restart at 8 mm both; 66 mm inked both; refill counts 1 vs 2; diff 0 |
| P5 | L0, recovery vs refill | **not identifiable** | diff 0; hidden `M_end` 0.400C vs 0.800C; `V_end` equal |
| P6 | L1, speed matching, 200 bins | **not identifiable** | max diff `2.06×10^-13 q0`; `v_B` 2.5055-3.1187 mm/s; deposit 0.137430 uL both |
| P7 | L1, speed known = 5 | **identifiable** | consistency residual exactly `0.2 q0` after the refill; control `2.5×10^-15 q0` |
| P8 | L1, upward jump ratio 3 | **ambiguous** | max diff `5.15×10^-14 q0`; `v_B` 1.0491-5.0 mm/s |
| P9 | L1, upward jump ratio 8 | **input proven** | `8 > q(1)/q(10) = 5.39855`; required `v = 0.653` mm/s < 1 |
| P10 | L1, recovery vs refill | **not identifiable** | diff 0; `M_end` 0.8199C vs 1.0699C; `V_end` equal |
| P11 | L15, refill while saturated | **not identifiable** | diff 0; `V_end = 0.3667C` both (>= knee 0.15C) |
| P12 | L1, third stroke, 30 mm | **distinguishable** | 0.136686 vs 0.082611 uL; ratio 0.604388 = `2 - e^{1/3}` |

Control required by the task: two identical reserves must give identical profiles. Explicit check C1: reserve 0.4C with hidden total ink 0.4C versus 0.9C gives max diff exactly 0. The same follows from P5, P10 and P11, where the two histories have equal `V_end` and equal profiles although `M` differs.

### 4.1 The counterexamples

- **Refill invisible under L0 (P3).** With a constant supply rate the deposit is `q(v)` whenever `V > 0`, independent of how much ink remains. A pen starting at 0.8C and a pen starting at 0.3C refilled by 0.5C at mid-stroke deposit exactly the same profile; both end at 0.4667C.

- **Only the restart is visible (P4).** After a dry gap the profile restarting at 8 mm proves that ink entered. But one refill of C and two refills of C/2 (the second during a still-wet segment) give the same 66 inked millimetres: the decomposition is not identifiable, only the total.

- **Recovery mimics a refill (P5, P10).** A pause with `lambda = 0.5` raises `V` exactly as a refill of `lambda (M - V)` would. The profiles are identical, while the total ink after the pause differs (P5: 0.400C vs 0.800C; P10: 0.8199C vs 1.0699C). `M` is invisible until another recovery occurs.

- **Speed-reserve degeneracy (P6, P8).** Since `D = q(v) g(V)` is one equation in the two unknowns `v` and `V`, the deposit determines only their product. For any smooth positive target profile, `V_B(s) = V_B(0) - int D` is fixed and `v_B(s) = q^{-1}(K D/V_B)` is computable. P6 reproduces the parallel project's pair: a refilled pen at 5 mm/s is matched by an unreplenished pen slowing from 3.1187 to 2.5055 mm/s, with max bin difference `2.06×10^-13 q0` over 200 bins. P8 shows that even a discontinuous upward jump by a factor 3 is matched by a speed jump, with `v_B` staying in `[1.049, 5]`.

- **Saturation (P11).** While `V >= K`, a refill changes nothing; it is exactly equivalent to having started with a larger reserve. Two histories ending with the same `V` produce the same profile.

### 4.2 The positive case and the threshold

If the speed is known (`v = 5` constant), L1 makes the reserve reconstructible from the profile: `V_hat(s) = V0 - int_0^s D` must satisfy `D = q0 V_hat/C`. A hidden refill of 0.2C breaks this by exactly `0.2 q0`, while the control without refill stays at `2.5×10^-15 q0` (P7). With `v` unknown this test disappears.

A discontinuity can still prove an ink input when it is large enough. At fixed `V`, a speed change in `[1, 10]` mm/s can change `q` by at most `q(1)/q(10) = 5.39855`. An upward jump of ratio 8 therefore requires a jump of `V`, hence ink entering (P9). A jump of ratio 3 does not (P8). This threshold uses the numerical speed window of the parallel project, not a historical range.

### 4.3 Continuation

After the P6 pair, a common 30 mm stroke at 5 mm/s deposits 0.136686 uL on the refilled pen and 0.082611 uL on the other (ratio 0.604388). The third stroke thus distinguishes the reserves that the first 40 mm did not. This confirms SUITE.md and shows that the information exists beyond the original profile, but it requires controlling the future stroke, which a historical page cannot provide.

### 4.4 Numerical verification

The independent RK4 solver (8 substeps per bin) agrees with the analytic profiles to `2×10^-13 q0` on the P6 matching, four orders below the pre-registered `10^-9`. A convergence check with 4, 8, 16 and 32 substeps gives `1.37, 2.06, 2.75, 2.75 ×10^-13 q0`: the residual is at the floating-point floor rather than a resolvable discretization slope. One implementation note: a first version evaluated the speed only at substep midpoints, which limits the solver to O(h^2) and gave `1.28×10^-9 q0`; evaluating `v` at the RK stage times restores the fourth order. This is a solver correction, not a model change.


# G2 suffix-class transition grammar - REPORT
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


# G3 positional null - REPORT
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

# H1 line-filling - REPORT
## Pre-registered predictions and outcome

| # | prediction | outcome |
|---|---|---|
| P1 | register V above the shuffle floor but below observed; pattern PARTIAL at best | V = 0.0171 vs floor 0.0164 (nominally above, practically at floor); pattern rho -0.09 NOT. Confirmed as a negative |
| P2 | every LF variant UNDER-EXPLAINED on S_dep | confirmed (all variants <= 0 bits) |
| P3 | position NMI open between REPRODUCED and UNDER | UNDER-EXPLAINED |
| P4 | h2 REPRODUCED for every variant | confirmed for LF-CUT/OVER/UNI, **refuted** for LF-LEN (OVERSHOOT +0.71) |

## Results

Code: `src/h1lib.py`, `src/analyze.py`, `src/summary.py`; numbers in
`data/results.json`, tables in `data/summary.md`, log `data/analyze.log`.
R = 200 replicates per generator, 99 within-line permutations per replicate
(999 for observed texts).

### 0. Implementation, controls and validation

- The observed register reproduces B6 exactly: ZL Cramer V = **0.1127** (B6 0.1127),
  NMI = **0.0117** (B6 0.0117); IT V = **0.1214** (B6 0.1214), NMI 0.0134 (B6 0.0134).
  Last-vs-middle V = 0.2276 (ZL) / 0.2489 (IT).
- The observed boundary MI is consistent with E1/G1: S_dep = **0.1862** bits ZL
  (E1 0.1800, G1 0.1857), **0.1698** IT (E1 0.1658, G1 0.1690), p = 0.001 (999 permutations).
- The observed h2 = **2.2047** ZL / **2.2152** IT (C4/G3 report 2.22-2.23 on 20k subsamples).
- **Negative control (UNI, no packing)**: register V = 0.0164, indistinguishable from
  the analytic null floor sqrt((r-1)(c-1)/(N*min(r-1,c-1))) = 0.0164; S_dep = -0.0019;
  position NMI = 0.0001. The independence control sits at the noise floor.
- **Positive control (SYN-LINK)**: when 50% of next words are drawn conditioned on
  their first glyph matching the previous word's last glyph, S_dep = **0.894** bits
  [0.878, 0.905]. The estimator detects boundary dependence when it exists.
- Sampler check: top-100 types total-variation distance 0.0027 (ZL) / 0.0025 (IT)
  (full-vocabulary TV 0.024 is the multinomial noise of a 7k-type lexicon).
- The width rule holds on every generated line of every replicate (LF-CUT, LF-LEN).
  LF-CUT yields 8.15 words/line against 8.49 observed; LF-OVER 8.98.

### 1. Line-final register is not reproduced

| corpus | observed V | LF-CUT | LF-OVER | LF-LEN | UNI |
|---|---|---|---|---|---|
| ZL | **0.1127** | 0.0171 [0.0132, 0.0212] | 0.0260 [0.0217, 0.0304] | 0.0172 [0.0137, 0.0211] | 0.0164 [0.0130, 0.0197] |
| IT | **0.1214** | 0.0172 [0.0138, 0.0211] | 0.0252 [0.0205, 0.0296] | 0.0173 [0.0136, 0.0220] | 0.0165 [0.0132, 0.0202] |

Primary decision (ZL, LF-CUT): **UNDER-EXPLAINED**, diff = -0.0956 against a margin
of 0.02 (the observed V is five times the generated mean). Relative to the no-packing
floor, LF-CUT explains (0.0171-0.0164)/(0.1127-0.0164) = **0.8%** of the observed
register; LF-OVER, the most generous packing variant, explains 10%.

Last-vs-middle V: observed 0.2276 (ZL) / 0.2489 (IT); LF-CUT 0.0205 / 0.0209,
LF-OVER 0.0528 / 0.0507. Register NMI: observed 0.0117 / 0.0134; LF-CUT 0.0003 /
0.0003.

Per-suffix odds ratios (last vs middle, ZL): observed -ey 0.28, -ol 0.42, -edy 0.42,
-or 0.51, -ar 0.67, -in 0.82, -aiin 0.87, -al 1.09, -dy 1.60, other 2.87. Generated
means stay in 0.98-1.02 (LF-CUT) and 0.85-1.26 (LF-OVER). Spearman rho of log ORs
against observed: LF-CUT **-0.09**, LF-OVER -0.20, LF-LEN -0.24, UNI +0.29 - all below
the 0.4 threshold, i.e. no pattern reproduction. The observed register depletes
-ey (mean word length 5.48), -ol (4.29), -or (4.31) and -edy (6.09) at line end and
enriches other (4.41) and -dy (5.52) - no single length direction. Packing, where it
does anything, enriches -edy and -aiin (LF-OVER 1.26 / 1.22), the opposite of
observed for those.

Mean word length by position (ZL): observed first **5.44**, middle 4.95, last **4.74**.
LF-CUT first 4.95, last 4.97; LF-OVER first 5.01, last **5.48**. Neither pre-registered
packing rule produces the observed combination (long first words, short last words):
cut is flat, overshoot is long at the end.

### 2. Within-line MI is not reproduced

| corpus | observed S_dep | LF-CUT | LF-OVER | LF-LEN | UNI |
|---|---|---|---|---|---|
| ZL | **0.1862** | -0.0021 [-0.0033, -0.0008] | -0.0019 [-0.0030, -0.0007] | -0.0027 [-0.0041, -0.0010] | -0.0019 [-0.0030, -0.0008] |
| IT | **0.1698** | -0.0019 [-0.0033, -0.0004] | -0.0016 [-0.0026, -0.0003] | -0.0016 [-0.0030, -0.0002] | -0.0018 [-0.0029, -0.0006] |

Primary decision (ZL, LF-CUT): **UNDER-EXPLAINED**, diff = -0.1883 bits, nineteen
times the 0.01 margin. Every packing variant is at or below zero (the slight negative
values are the pooled-marginal permutation bias already seen in G3). Packing couples
neighbouring words only through lengths, and that coupling is invisible at the glyph
boundary. The whole 0.18-bit anomaly survives.

### 3. Position NMI is not reproduced

3-class NMI: observed **0.0106** ZL / **0.0119** IT; LF-CUT 0.0001, LF-OVER 0.0005,
LF-LEN 0.0002, UNI 0.0001 -> every variant **UNDER-EXPLAINED** by about 0.010, i.e.
more than three margins. 5-class register NMI behaves identically (0.0117 observed vs 0.0003).

### 4. h2 is reproduced - trivially, and only for lexicon-preserving generators

| corpus | observed h2 | LF-CUT | LF-OVER | LF-LEN | UNI |
|---|---|---|---|---|---|
| ZL | 2.2047 | 2.2025 [2.193, 2.212] | 2.2022 [2.194, 2.212] | **2.9124** [2.904, 2.921] | 2.2030 [2.194, 2.213] |

# H2 length control - REPORT
## Results

### 0. The motivating numbers replicate

| corpus | S_dep here (Delta_dep) | E1 / G1 | word Delta_MI here | G1 / B8 |
|---|---|---|---|---|
| ZL | 0.1996 (0.1857) | 0.1800 / 0.1857 | 0.1164 | 0.1162 / 0.110 |
| IT | 0.1822 (0.1690) | 0.1658 / 0.1690 | 0.0889 | 0.0888 / 0.088 |
| LATIN | 0.0515 (0.0360) | 0.0318 / 0.0359 | 0.2908 | 0.2911 / 0.291 |

The glyph statistic reproduces G1 exactly (0.1857) and E1 within the token-filter
difference. The anomaly to be explained is the ZL glyph-boundary dependence.

### 1. Main test - length does NOT explain the 0.18-bit anomaly (pre-registered rule)

Glyph level, A = last glyph of word i, B = first glyph of word i+1:

| corpus | S_dep | Delta_dep | CMI exact | cell null | Delta_CMI | r | share explained | p |
|---|---|---|---|---|---|---|---|---|
| ZL | 0.1996 | 0.1857 | 0.3020 | 0.1425 | 0.1595 | **0.859** | **14.1%** | 0.005 |
| IT | 0.1822 | 0.1690 | 0.2846 | 0.1346 | 0.1500 | 0.887 | 11.3% | 0.005 |
| LATIN | 0.0515 | 0.0360 | 0.6001 | 0.4527 | 0.1474 | 4.094 | -309% (suppression) | 0.005 |
| ITALIAN | 0.0880 | 0.0844 | 0.2666 | 0.0473 | 0.2193 | 2.600 | -160% (suppression) | 0.010 |
| NAIBBE | 0.0153 | 0.0053 | 0.2674 | 0.2571 | 0.0104 | 1.940 | n/a (Delta_dep ~ 0) | 0.005 |
| TIMM | 0.0183 | 0.0076 | 0.4860 | 0.4360 | 0.0500 | 6.566 | n/a (Delta_dep ~ 0) | 0.005 |

Coarse-class sensitivity: ZL r = 0.928 (7.2% explained), IT r = 0.936.

Pre-registered verdict, ZL: **NOT LENGTH-MEDIATED**. Conditioning on exact lengths leaves
0.1595 bits (r = 0.859), against the 0.02-bit / 0.20-share thresholds; IT replicates
(r = 0.887). Length explains at most 14% of the anomaly, not most of it.

In Latin and Italian the residual is *larger* than the original dependence (r > 1): exact
length is a suppressor there, not an explanation. Naibbe and Timm have essentially no
boundary dependence to explain (Delta_dep 0.005-0.008), so their shares are not
interpretable and are not used.

### 2. Word-identity level - same answer

X = word i, Y = word i+1, pooled vocabulary:

| corpus | Delta_MI | CMI coarse null | Delta_CMI coarse | r coarse | CMI exact null | Delta_CMI exact | r exact |
|---|---|---|---|---|---|---|---|
| ZL | 0.1164 | 1.8912 | 0.1322 | 1.136 | 1.7785 | 0.1159 | **0.996** |
| IT | 0.0889 | 1.9198 | 0.1208 | 1.360 | 1.8158 | 0.1096 | 1.234 |
| LATIN | 0.2908 | 1.6471 | 0.2675 | 0.920 | 1.4380 | 0.2340 | 0.805 |
| ITALIAN | 0.8686 | 1.7337 | 0.8523 | 0.981 | 1.5524 | 0.7435 | 0.856 |
| NAIBBE | 0.0450 | 1.0879 | 0.0305 | 0.678 | 1.0267 | 0.0280 | 0.623 |
| TIMM | 0.2605 | 2.5101 | 0.2058 | 0.790 | 2.3040 | 0.1891 | 0.726 |

ZL: r = 0.996 (exact) / 1.136 (coarse) - length explains about nothing of the word-level
dependence; the verdict is NOT LENGTH-MEDIATED, replicated in IT. Values of r above 1 are
finite-sample noise or suppression (the same as G1's ZL 0.95 and IT 1.16).

### 3. Why - adjacent lengths are only weakly dependent, and length carries little at the boundary

| corpus | H(L) | I(L_i; L_i+1) | shuffle null | Delta |
|---|---|---|---|---|
| ZL | 2.834 | 0.0259 | 0.0065 | 0.0194 |
| IT | 2.772 | 0.0244 | 0.0064 | 0.0180 |
| LATIN | 3.202 | 0.0101 | 0.0039 | 0.0062 |
| ITALIAN | 3.172 | 0.0607 | 0.0012 | 0.0595 |
| NAIBBE | 2.719 | 0.0056 | 0.0052 | 0.0003 |
| TIMM | 3.157 | 0.1588 | 0.0168 | 0.1420 |

ZL lengths are mildly chained (Delta 0.019 bits, about 3x Latin's 0.006, far below the
Timm generator's 0.142). A data-processing bound says the rest: since
I(A;B) - I(A;B|L) = I(A;L) - I(A;L|B) <= I(A;L), no length conditioning can remove more
than I(A;Lx) of the boundary dependence. For ZL, I(A;Lx) has Delta = 0.1777 bits and
I(B;Ly) Delta = 0.2567, so even an ideal length explanation caps at 0.1777/0.1857 = 96%
of the anomaly - but the realised reduction is 14%, an order of magnitude below that
ceiling. (Exploratory, not pre-registered.)

### 4. Length vs suffix class - real in ZL, but weaker than Latin

Slots (n >= 5), S2 = last two characters, 499 label permutations:

| corpus | H(L) | I(L;S2) | null mean | Delta | NMI = MI/H(S2) |
|---|---|---|---|---|---|
| ZL | 2.848 | 0.4636 | 0.0292 | 0.4344 | 0.1116 |
| IT | 2.792 | 0.3747 | 0.0274 | 0.3472 | 0.0918 |
## Verdict

**No - the within-line dependency is not a byproduct of word lengths.** At the
glyph-boundary level, conditioning on the exact lengths of the two adjacent words
leaves 0.1595 of the 0.1857 bits in ZL (r = 0.859, p = 0.005): length explains only
14% (7% with coarse classes). The pre-registered thresholds (Delta_CMI <= 0.02 bits
and r <= 0.20) are far from met, IT replicates, and the same holds at the word-identity
level (r = 0.996). The length-suffix association in ZL is real (0.43 bits) but weaker
than in Latin, and adjacent lengths are only weakly chained, so there is neither a
strong channel nor a strong carrier for a length artifact.


