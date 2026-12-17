# G1 position-mediated - REPORT

Workstream G1 (position-mediated dependence), wave 7, Voynich assault, 2026-12-16.
Folder: `wave7/g1-position-dependence/`. Pre-registration:
`PRE-REGISTRATION.md` (written before any statistic of this workstream was
computed).

## Question

Is the within-line dependence between adjacent words - and between the last
glyph of a word and the first glyph of the next, E1's `S_dep` = 0.180 bits in ZL
against 0.032 in Latin prose - explained by position in line? If conditioning on
position class (first, second, middle, penultimate, last) drives the dependence
to near zero, the dependency is position-mediated (line mechanics), not syntax.
The reverse direction is also measured: how much do position classes predict the
word class?

## Data

Read-only sources copied into `data/`; tokens filtered to `^[a-z]{1,20}$`
(dropped tokens keep their position slot). ZL/IT use paragraph-type IVTFF lines
only (B6 convention); GC2a (v101) is excluded as in B6/B8/E1 because its alphabet
is not EVA-comparable.

| corpus | source | lines | clean slots (n>=5) | adjacent pairs (n>=5) | V (count>=5) |
|---|---|---|---|---|---|
| ZL | ZL3b-n.txt (EVA-) | 4,130 | 33,243 | 29,421 | 894 |
| IT | IT2a-n.txt (EVA-T) | 4,118 | 32,844 | 29,157 | 906 |
| LATIN | Caesar, Gutenberg #218 | 2,152 | 20,373 | 18,294 | 720 |
| NAIBBE | Naibbe ciphertext of the Latin (secondary control) | 2,152 | - | 79,234 | 2,854 |
| TIMM | Timm/Schinner-style self-citation (secondary control) | 5,282 | - | 31,316 | 1,865 |

The Latin, Naibbe and Timm texts come from wave2/e1-bounds. Latin and Naibbe
share one underlying text and are not independent samples.

## Method

Full definitions and the pre-registered thresholds are in
`PRE-REGISTRATION.md`. Summary:

- **Position classes** (B6 scheme): first (i=0), second (i=1), last (i=n-1),
  penultimate (i=n-2), else middle. Primary line set n >= 5 (all classes
  distinct); robustness n >= 2. A pair is conditioned on C = (class of i,
  class of i+1), 5 x 5 at most (only 5 cells occur: first-second,
  second-middle, middle-middle, middle-penultimate, penultimate-last).
- **Statistics** (bits, plug-in): word level `MI = I(X;Y)`,
  `CMI = I(X;Y|C)` with X, Y the pooled word identities (vocabulary count >= 5,
  else UNK). Glyph level (E1's statistic): A = last glyph of word i,
  B = first glyph of word i+1, `S_dep = I(A;B)`, `CMI_dep = I(A;B|C)`.
- **Calibrations.**
  1. Within-line shuffle (499 draws): `Delta_MI = MI_obs - mean(MI_shuf)`,
     `Delta_dep = S_dep_obs - mean(S_dep_shuf)` (B8/E1 convention).
  2. Position-only surrogate (199 draws, pre-registered): draw each slot's word
     i.i.d. from the empirical P(W|position), which preserves the position-word
     association and sets `I(X;Y|C) = 0` in population. `Delta_CMI_surr =
     CMI_obs - mean(CMI_surr)`.
  3. Within-position-cell permutation of Y (199 draws; added after the
     surrogate proved internally inconsistent, see Results 3): preserves the
     joint marginals of each cell exactly and sets `I(X;Y|C) = 0` in
     population. `Delta_CMI = CMI_obs - mean(CMI_cell)`; p from the 199 draws.
- **Decision rule** (pre-registered, applied to the word level): POSITION-MEDIATED
  if `Delta_CMI <= 0.02` bits and `share = Delta_CMI/Delta_MI <= 0.20`;
  PARTIALLY if share <= 0.50; NOT if share > 0.50. The same rule is applied to
  the glyph level and to every control.
- **Reverse direction**: over all clean slots, `I(Pos; S)` with S = word class
  (last two characters; for ZL also the B6 EVA suffix classes) and
  `I(Pos; W)` for word identity, with 199 within-line position-label shuffles.
- **Known-answer validation** (`src/validate.py`): SYN-POS draws words i.i.d.
  from the real ZL P(W|position) (dependence is position-mediated by
  construction); SYN-COPY adds a 10% copy of the previous word. The method must
  return POSITION-MEDIATED for SYN-POS and a share clearly above 0.5 for SYN-COPY.

Code: `src/g1lib.py`, `src/analyze.py`, `src/percell.py`, `src/summary.py`,
`src/validate.py`; numbers in `data/results.json`, `data/summary.md`,
`data/percell_cmi.csv`, `data/validate.log`, seed 20261216.

## Results

### 0. The motivating numbers replicate

| corpus | S_dep here | E1 S_dep | word Delta_MI here | B8 Delta_1 |
|---|---|---|---|---|
| ZL | 0.1857 | 0.1800 | 0.1162 | 0.110 |
| IT | 0.1690 | 0.1658 | 0.0888 | 0.088 |
| LATIN | 0.0359 | 0.0318 | 0.2911 | 0.291 |
| NAIBBE | 0.0033 | 0.0043 | 0.1914 | 0.192 |
| TIMM | 0.0077 | 0.0055 | 0.2606 | 0.256 |

Small differences come from the token filter and the permutation count. Note
the direction split: at the word-boundary glyph level ZL is 5.2x Latin, at the
word-identity level Latin is 2.5x ZL. The "0.18 vs 0.032" anomaly is specific to
the glyph-boundary statistic.

### 1. Word level: position explains about 5% of ZL's dependence, 31% of Latin's

Pooled vocabulary (count >= 5), C = position-class pair.

| corpus | pairs | V | Delta_MI | CMI | cell-null | Delta_CMI | share | p |
|---|---|---|---|---|---|---|---|---|
| ZL | 29,421 | 894 | 0.1162 | 2.8949 | 2.7847 | 0.1102 | **0.95** | 0.005 |
| IT | 29,157 | 906 | 0.0888 | 2.9093 | 2.8058 | 0.1034 | 1.16 | 0.005 |
| LATIN | 18,294 | 720 | 0.2911 | 2.6834 | 2.4839 | 0.1995 | **0.69** | 0.005 |
| LATIN re-wrapped to ZL line lengths | 17,060 | 720 | 0.2675 | 2.7661 | 2.5907 | 0.1755 | 0.66 | 0.005 |
| NAIBBE | 79,234 | 2,854 | 0.1914 | 3.4778 | 3.3193 | 0.1585 | 0.83 | 0.005 |
| TIMM | 31,316 | 1,865 | 0.2606 | 3.3431 | 3.0742 | 0.2689 | 1.03 | 0.005 |

Pre-registered decision for every corpus: **NOT POSITION-MEDIATED** (share >
0.50 and Delta_CMI far above 0.02). ZL's within-line word dependence does not
drop at all when position classes are conditioned out (share 0.95; IT 1.16).
Latin, the natural-language control, loses about a third of its word-level
dependence under the same conditioning - the coherent outcome for prose with
real syntax plus line-edge effects. Re-wrapping Latin to ZL line lengths does
not change that (share 0.66), so the Latin/ZL contrast is not a line-length
artefact.

### 2. Glyph-boundary level (E1's S_dep): position explains none of it

| corpus | S_dep | Delta_dep | CMI | cell-null | Delta_CMI | share | p |
|---|---|---|---|---|---|---|---|
| ZL | 0.1996 | 0.1857 | 0.2188 | 0.0233 | 0.1956 | **1.05** | 0.005 |
| IT | 0.1822 | 0.1690 | 0.2016 | 0.0220 | 0.1796 | 1.06 | 0.005 |
| LATIN | 0.0515 | 0.0359 | 0.1021 | 0.0616 | 0.0405 | 1.13 | 0.005 |
| LATIN re-wrapped | 0.0529 | 0.0350 | 0.1023 | 0.0676 | 0.0347 | 0.99 | 0.005 |
| NAIBBE | 0.0048 | 0.0033 | 0.0090 | 0.0061 | 0.0029 | n/a | 0.005 |
| TIMM | 0.0183 | 0.0077 | 0.0490 | 0.0417 | 0.0074 | n/a | 0.005 |

The 0.18-bit ZL anomaly is *not* a line-edge effect: conditioning on the position
pair leaves 0.196 bits, i.e. slightly more than the unconditioned estimate (share
1.05, within estimator noise). The same holds for IT, for Latin (share 1.13) and
for the re-wrapped Latin control. If the dependence were carried by line
boundaries, the first-second and penultimate-last cells would lose their MI
after conditioning; they do not (Results 4).

### 3. Why the pre-registered surrogate was not used for the decision

The pre-registered position-only surrogate gives `Delta_CMI_surr` = 0.2101
(ZL word), share 1.81; Latin 0.3339, share 1.15; glyph ZL 0.1960, share 1.06.
Its diagnostic is broken: the estimated position-induced MI
`mean(MI_surr) - mean(MI_shuf)` is **negative in every corpus** (ZL -0.083,
IT -0.092, Latin -0.072, Naibbe -0.040, Timm -0.048 bits), which is impossible in
population (MI of the surrogate distribution is >= 0). The reason is that the
surrogate re-draws words i.i.d. per position, which changes the concentration of
the joint table and therefore the plug-in bias relative to the shuffle; the two
plug-in estimates are not comparable at the 0.01-0.1 bit scale. The matched
within-cell null does not have this defect (same marginals, same joint support),
and it agrees with the surrogate on the verdict (not position-mediated) while
giving a smaller and stable residual. Both are reported; the matched null is
used wherever a number is quoted as the residual.

### 4. Per-cell residuals: the dependence is not concentrated at line edges

Bias-corrected MI per position-class pair (within-cell permutation, 99 draws),
`data/percell_cmi.csv`:

| corpus | first-second | second-middle | middle-middle | middle-penult | penult-last |
|---|---|---|---|---|---|
| ZL n | 3,579 | 3,615 | 15,054 | 3,597 | 3,576 |
| ZL delta (weighted) | 0.098 (0.012) | 0.095 (0.012) | **0.137 (0.070)** | 0.055 (0.007) | 0.075 (0.009) |
| IT delta (weighted) | 0.077 (0.010) | 0.093 (0.012) | **0.124 (0.062)** | 0.073 (0.009) | 0.087 (0.011) |
| LATIN delta (weighted) | 0.116 (0.013) | 0.132 (0.015) | **0.275 (0.150)** | 0.023 (0.003) | 0.155 (0.018) |

Every cell keeps a positive residual in ZL; the middle-middle cell (half of all
pairs) carries 0.070 of the 0.110 total. In Latin the edge cells are smaller and
the middle-middle cell dominates even more. Conditioning on position removes
very little because the dependence lives everywhere, not only at edges.

### 5. Finer position conditioning (exploratory)

Conditioning on (distance from line start, distance from line end), each capped
at 8 (66 cells), instead of five classes:

| corpus | cells | CMI | cell-null | Delta_CMI | p |
|---|---|---|---|---|---|
| ZL | 66 | 4.1676 | 4.1168 | 0.0508 | 0.005 |
| IT | 66 | 4.1470 | 4.0950 | 0.0520 | 0.005 |
| LATIN | 64 | 3.2181 | 3.1535 | 0.0645 | 0.005 |
| LATIN re-wrapped | 65 | 3.2525 | 3.1986 | 0.0539 | 0.005 |

Finer conditioning roughly halves ZL's residual (0.110 to 0.051) and cuts
Latin's by two thirds (0.200 to 0.065), but a significant residual remains in
both. Cells are ~5x smaller here, so the residual is less precisely estimated;
this is exploratory and does not enter the decision.

### 6. Reverse direction: position predicts word class much more strongly in ZL

Over all clean slots (n >= 5), 199 within-line position-label shuffles:

| corpus | class | classes | MI | H(class) | NMI | shuffle mean | Delta |
|---|---|---|---|---|---|---|---|
| ZL | EVA suffix (B6) | 10 | 0.0364 | 3.1003 | 0.0117 | 0.0011 | 0.0353 |
| ZL | last two chars | 190 | 0.1104 | 4.1539 | 0.0266 | 0.0164 | **0.0940** |
| ZL | word identity | 895 | 0.2604 | 7.3113 | 0.0356 | 0.0885 | **0.1719** |
| IT | last two chars | 179 | 0.1135 | 4.0797 | 0.0278 | 0.0158 | 0.0977 |
| IT | word identity | 907 | 0.2675 | 7.3028 | 0.0366 | 0.0910 | 0.1764 |
| LATIN | last two chars | 150 | 0.0270 | 5.6659 | 0.0048 | 0.0209 | 0.0061 |
| LATIN | word identity | 721 | 0.1307 | 6.3995 | 0.0204 | 0.1150 | 0.0157 |
| LATIN re-wrapped | last two chars | 151 | 0.0198 | 5.6613 | 0.0035 | 0.0224 | -0.0026 |
| LATIN re-wrapped | word identity | 721 | 0.1195 | 6.3842 | 0.0187 | 0.1219 | -0.0023 |

The EVA-suffix row reproduces B6 exactly (MI 0.0364 bits, NMI 0.0117). Bias-
corrected, ZL's position-word association is 15x Latin's for last-two-character
classes and 11x for word identity; in re-wrapped Latin it vanishes. So the
Voynich text does have a strong position grammar at the word level - and yet
that grammar accounts for almost none of the adjacent-word dependence
(share 0.95 above). Strong marginal position structure does not imply
position-mediated adjacency dependence.

### 7. Known-answer validation

| synthetic corpus | level | Delta | Delta_CMI (cell) | share | expected verdict | got |
|---|---|---|---|---|---|---|
| SYN-POS (pure position) | word | -0.031 | -0.003 | undefined | POSITION-MEDIATED | POSITION-MEDIATED (p = 0.69) |
| SYN-POS | glyph | -0.000 | -0.001 | undefined | POSITION-MEDIATED | POSITION-MEDIATED |
| SYN-COPY (10% copy) | word | 0.194 | 0.182 | 0.94 | NOT POSITION-MEDIATED | NOT POSITION-MEDIATED (p = 0.01) |

This shows the residual test has power when dependence is not positional, and
returns ~0 when it is. It also shows the Delta_MI bias problem: in SYN-POS the
true dependence is entirely position-induced, yet the shuffle-calibrated
Delta_MI is -0.031 bits.

## Verdict

**Position in line does not explain the within-line dependence of the Voynich
text.** At the glyph-boundary level (E1's 0.18-bit anomaly) the bias-corrected
residual after conditioning on position-class pairs is 0.196 bits (share 1.05,
p = 0.005); at the word-identity level it is 0.110 bits (share 0.95). Both are
far above the pre-registered 0.02-bit / 0.20-share thresholds, and the IT
transcription replicates. The same holds for Latin at the glyph level, while
Latin at the word level loses about a third of its dependence - the expected
behaviour of prose. The Voynich text's strong position grammar (reverse MI
0.172 bits for word identity, 15x Latin) is real but is not the source of the
adjacent-pair dependence: the 0.18-bit anomaly is not line mechanics.

## Limitations

- Position classes are coarse (five classes; the pair table has five cells). The
  exploratory fine-position conditioning (66 cells) leaves a smaller but still
  significant residual (ZL 0.051); it is less precisely estimated and not
  decisive. A dependence carried by exact distances would need a much larger
  corpus to test.
- Delta_MI is a difference of heavily biased plug-in estimates at V ~ 900. Its
  bias is about 0.03-0.05 bits even under a pure position model (validation),
  so shares are noisy and can exceed 1. The matched within-cell null for CMI is
  far better behaved, and the verdict rests on it.
- The pre-registered position-only surrogate turned out to be mis-calibrated
  (negative position-induced MI in all corpora); it is reported but not used.
- Cell-wise permutation preserves each cell's marginals but not the pair-level
  roles (a word keeps its position class, not its exact slot).
- Lines are treated as independent; cross-line dependence is not modelled.
- Latin is typographic prose (Gutenberg), half the Voynich size; the re-wrap
  control addresses line lengths, not register. Verse Latin might behave
  differently.
- The Naibbe and Timm corpora are controls of opportunity from E1, not matched
  in size; GC2a is not analysed.
- No word meaning is assumed anywhere; "syntax" here means dependence beyond
  what position classes predict.

## Next test

1. Condition on exact position pair and word length jointly, with a
   size-matched Latin/Italian reference, to see whether any positional variable
   at all can absorb more of the residual.
2. Decompose the residual by mechanism: is it suffix-class chaining (B8's class
   model), repeated words at short range (copying), or something else? Fit
   `P(Y | X, C)` with X collapsed to stem/suffix and compare.
3. Run the same position-conditioned analysis on Currier A vs B and on
   paragraph-initial vs continuation lines, where B6 found different edge
   behaviour.
4. If a paragraph-structure effect is suspected, add a paragraph-level position
   variable (line index within paragraph, first/last line) - B7's territory.

## Reproduction

```bash
cd wave7/g1-position-dependence
python3 src/analyze.py      # data/results.json (about 2 minutes)
python3 src/percell.py      # data/percell_cmi.csv
python3 src/validate.py     # data/validate.log
python3 src/summary.py > data/summary.md
```
