# H2 length control - REPORT

Workstream H2 (length control), wave 8, Voynich assault, 2026-12-16.
Folder: `wave8/h2-length/`. Pre-registration: `PRE-REGISTRATION.md`, written
before any statistic of this workstream was computed. No word is assigned a meaning.

## Question

Is the within-line dependency between adjacent words a byproduct of word lengths?

- E1 formalised the anomaly as the glyph-boundary statistic S_dep = I(A; B) with
  A = last glyph of word i, B = first glyph of word i+1: 0.180 bits in ZL
  (bias-corrected) against 0.032 in Latin prose. There is also a word-identity
  dependence: Delta_MI = 0.116 bits in ZL (B8/G1 convention) against 0.291 in Latin.
- This workstream asks: does conditioning on the lengths of the two adjacent words
  remove most of that dependency? The pre-registered oracle: if conditioning on length
  removes most of the 0.18 bits, the anomaly is a length artifact.
- Second question: how strongly is word length tied to the suffix class, and is that
  tie stronger than in Latin?

## Data

Read-only sources copied into `data/`; same cleaning for every corpus (lowercase, tokens
`^[a-z]{1,20}$`). ZL/IT: paragraph (P) lines of the IVTFF files (B6/B8/E1/G1 convention).
Latin: Caesar, Gutenberg #218. Italian (Manzoni), Naibbe and Timm: cleaned line lists from
`wave3/c4-battery/data/corpora_full.json`. GC2a (v101) is not analysed (non-EVA alphabet,
as in B6/B8/E1/G1).

| corpus | source | lines | adjacent pairs (n>=5) | V pooled | mean length | H(L) |
|---|---|---|---|---|---|---|
| ZL | ZL3b-n.txt (EVA-) | 4,130 | 29,421 | 895 | 4.97 | 2.848 |
| IT | IT2a-n.txt (EVA-T) | 4,118 | 29,157 | 907 | 5.05 | 2.792 |
| LATIN | Gutenberg #218 | 2,152 | 18,294 | 721 | 5.85 | 3.200 |
| ITALIAN | Gutenberg #45334 | 21,968 | 215,567 | 4,279 | 4.53 | 3.177 |
| NAIBBE | homophonic cipher of the Latin | 305 | 11,249 | 323 | 5.28 | 2.716 |
| TIMM | self-citation generator | 5,282 | 31,316 | 1,866 | 5.33 | 3.157 |

L = number of characters of the cleaned token, capped at 10. NAIBBE/TIMM are controls
of opportunity from E1, not matched in size; Latin and Naibbe share one underlying text.

## Method

Full definitions in `PRE-REGISTRATION.md`. In short:

- **Word level**: X = word i, Y = word i+1 (vocabulary pooled at count >= 5, rarer = UNK).
  **Glyph level** (E1): A = last character of word i, B = first character of word i+1.
- **Length conditioning**: C = (Lx, Ly), the length pair of the two words. Primary:
  coarse classes (1-3, 4-5, 6-7, 8+) at the word level, exact lengths at the glyph level;
  the other variant is reported as sensitivity. Statistic CMI = I(.;. | C).
- **Nulls**: Delta_MI = MI - mean(499 within-line word shuffles) (B8/E1 convention);
  Delta_CMI = CMI - mean(199 within-cell permutations of Y), which preserves each
  length cell's marginals and sets I(X;Y|C) = 0 in population (the matched null G1
  validated; G1's position-only surrogate was mis-calibrated and is not reused).
- **Share**: residual share r = Delta_CMI / Delta_MI (G1 definition); share explained
  by length = 1 - r. Pre-registered rule: LENGTH ARTIFACT if Delta_CMI <= 0.02 bits and
  r <= 0.20; PARTIAL if r <= 0.50; NOT LENGTH-MEDIATED if r > 0.50.
- **Known-answer validation** (`src/validate.py`): synthetic corpora built from ZL's own line
  structure and lengths where the answer is known by construction - SYN-LEN (words
  i.i.d. from P(W|length), lengths i.i.d.), SYN-POS-LEN (lengths from a fitted
  first-order Markov chain, words from P(W|length)), SYN-COPY (10% copy of the
  previous word).
- Seed 20261216. Code: `src/h2lib.py`, `src/analyze.py`, `src/secondary.py`, `src/validate.py`,
  `src/summary.py`; numbers in `data/summary.md`, `data/secondary_5.json`,
  `data/validate.json`, `data/res_<corpus>_5.json`.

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
| LATIN | 3.200 | 1.0208 | 0.0454 | 0.9754 | 0.1802 |
| ITALIAN | 3.177 | 1.3544 | 0.0055 | 1.3489 | 0.2261 |
| NAIBBE | 2.716 | 0.3503 | 0.0487 | 0.3016 | 0.0872 |
| TIMM | 3.157 | 0.6093 | 0.0694 | 0.5399 | 0.0973 |

B6 EVA suffix classes: ZL I(L;S_B6) = 0.2645 bits (Delta 0.2627, NMI 0.0853);
IT 0.2357 (Delta 0.2339, NMI 0.0755).

Length and suffix are strongly associated in ZL (0.43 bits above the permutation null:
-dy and -in words are long, -ol/-ar/-or short), but the association is **weaker than in
Latin** (0.98) and Italian (1.35), whether measured in bits or normalised. The same holds
at the word edges: I(L; first glyph) is 0.2496 in ZL vs 0.4102 in Latin; I(L; last glyph)
0.1680 vs 0.3978. Length constrains the word form in the Voynich, just less than in
inflected Latin prose. H(word|L)/H(word) is 0.697 (ZL) vs 0.648 (Latin) - comparable
reduction of the vocabulary distribution.

### 5. Known-answer validation (required before the verdicts are trusted)

| synthetic | expected | word Delta_MI | word Delta_CMI c / e | r c / e | glyph Delta_dep | glyph Delta_CMI e |
|---|---|---|---|---|---|---|
| SYN-LEN | LENGTH ARTIFACT | 0.0103 | -0.0012 / -0.0041 | -0.117 / -0.401 | -0.0001 | -0.0057 |
| SYN-POS-LEN | LENGTH ARTIFACT | 0.0033 | -0.0029 / -0.0035 | -0.900 / -1.079 | -0.0004 | -0.0008 |
| SYN-COPY | NOT LENGTH-MEDIATED | 0.2044 | 0.2407 / 0.2267 | 1.178 / 1.109 | 0.0003 | 0.0188 |

When the dependence is length-mediated by construction, the residual is 0 (Delta_CMI
between -0.006 and 0.000, r <= 0) at both levels; when it is a copy process, r > 1. The
method has the required power and specificity. (Shares are undefined when Delta_MI ~ 0;
the absolute Delta_CMI clause of the rule handles that case.)

### 6. Robustness

- Line set n >= 2 (all pairs in any line): ZL 30,485 pairs, glyph r exact 0.864, word
  r exact 1.009; IT 30,244 pairs, glyph r 0.897, word r 1.241. Same verdicts.
- ZL and IT agree throughout (differences <= 0.03 in r at the glyph level).

## Verdict

**No - the within-line dependency is not a byproduct of word lengths.** At the
glyph-boundary level, conditioning on the exact lengths of the two adjacent words
leaves 0.1595 of the 0.1857 bits in ZL (r = 0.859, p = 0.005): length explains only
14% (7% with coarse classes). The pre-registered thresholds (Delta_CMI <= 0.02 bits
and r <= 0.20) are far from met, IT replicates, and the same holds at the word-identity
level (r = 0.996). The length-suffix association in ZL is real (0.43 bits) but weaker
than in Latin, and adjacent lengths are only weakly chained, so there is neither a
strong channel nor a strong carrier for a length artifact.

## Limitations

- Glyph edges are single characters; EVA multigraphs (ch, sh, ...) are not merged, as
  in G1 (which reproduced E1 the same way). A merged-glyph alphabet could shift the
  absolute numbers, not the conclusion.
- Plug-in entropies are biased; the matched cell null corrects the CMI, but r can
  exceed 1 (suppression or residual bias), and shares are unstable when Delta_MI is
  small (Latin, Naibbe, Timm). The verdict rests on ZL/IT, where Delta_MI is large.
- Conditioning on exact lengths gives up to 100 cells at the word level; cells are
  small and the matched null, not the raw CMI, is the reference.
- The within-cell null preserves cell marginals but not the exact slot roles of words.
- Length is character count, not ink or space; line breaks are respected, cross-line
  dependence is not modelled.
- Italian uses 99 draws (size); Latin is prose, not verse; Naibbe/Timm are not matched
  in size; GC2a (v101) is excluded.
- The data-processing bound in Results 3 is exploratory and post hoc.

## Next test

1. Per-cell residuals: which (Lx, Ly) cells carry the surviving 0.16 bits? A residual
   concentrated in one cell (e.g. short-short) would be a narrower anomaly than a
   uniform one.
2. Condition jointly on (length pair, suffix classes of both words) - B8's class model -
   to find what does carry the dependency, and compare with Latin at matched size.
3. Repeat at matched size: subsample Italian and Latin to ZL's 29k pairs and re-run the
   share, so the cross-corpus comparison is not size-driven.
4. Merge EVA multigraphs into single glyph units and re-run the glyph-level test.

## Reproduction

```bash
cd wave8/h2-length
python3 src/analyze.py ZL 5 499 199 data/res_ZL_5.json      # ~8 s; likewise IT, LATIN, NAIBBE, TIMM
python3 src/analyze.py ITALIAN 5 99 99 data/res_ITALIAN_5.json
python3 src/analyze.py ZL 2 499 199 data/res_ZL_2.json      # robustness
python3 src/secondary.py 5 data/secondary_5.json
python3 src/validate.py
python3 src/summary.py
```
