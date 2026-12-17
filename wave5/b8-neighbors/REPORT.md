# B8 neighbor structure - REPORT

Workstream B8 (neighbor dependence), wave 5, Voynich assault, 2026-12-16.
Folder: `wave5/b8-neighbors/`. Pre-registration: `PRE-REGISTRATION.md` (written before any statistic of this workstream was computed). Controls with a known answer: Latin prose, Naibbe ciphertext, Timm/Schinner-style self-citation text.

## Question

How strong is word-to-word dependence in the Voynich text, what carries it (word identity or suffix class), does it show up as formulaic word pairs, and is it confined to adjacent words or extends to lags 2 and 3? The same pipeline is applied to three controls so the Voynich numbers can be placed on a scale.

## Data

Read-only sources; tokens filtered to `^[a-z]+$` (EVA letters); every line is an independent sequence.

| corpus | source | tokens | lines | alphabet V (types count >= 5, plus UNK) |
|---|---|---|---|---|
| ZL | ZL3b-n.txt via wave1/b1-corpus tokens_zl.jsonl | 38,623 | 5,348 | 990 |
| IT | IT2a-n.txt via wave1/b1-corpus tokens_it.jsonl | 37,759 | 5,193 | 989 |
| LATIN | Caesar, Gutenberg #218 (wave2/e1-bounds) | 20,547 | 2,152 | 721 |
| TIMM | self-citation caricature, seed 20261216 (wave2/e1-bounds) | 38,000 | 5,282 | 1,866 |
| NAIBBE | Naibbe homophonic ciphertext of the Latin (wave2/e1-bounds) | 81,395 | 2,152 | 2,855 |

GC (v101) is excluded because its alphabet is not EVA-comparable (same exclusion as E1). The Latin and Naibbe corpora are the same underlying text, so they are not independent samples.

## Method

Full definitions and decision rules are in `PRE-REGISTRATION.md`. Summary:

- **Experiment 1 (Markov vs class vs shuffled).** 5-fold cross-validation over lines. Vocabulary from the training fold (count >= 2), all other tokens -> UNK. Interpolated models: unigram M0, word-bigram M1, suffix-class bigram M2 (class = last two EVA glyph units of the previous word), order-2 word trigram M4. Interpolation weights tuned on an inner 20% validation slice. Shuffled baseline S1 = the same pipeline after within-line shuffling. Metric: per-word test log-loss in bits (perplexity = 2^bits). Markov gain `G = M0 - M1`; class capture `C = (M0 - M2) / G`; order-2 gain `G2 = M1 - M4` on the common target set.
- **Experiment 2 (PMI).** Adjacent within-line pairs; words with count >= 20, pairs with count >= 10. `PMI = log2(N n_xy / (n_x n_y))` with marginals from the same pair stream. Top-50 pairs inspected for class PMI (same formula on suffix classes) and for dominant-context concentration.
- **Experiment 3 (lag structure).** Words with count >= 5, else UNK. `I_k = I(W_i; W_{i+k})`, k = 1, 2, 3, with 499 within-line permutations; `Delta_k = I_obs - mean(I_perm)`. Secondary: `CMI_2 = I(W_i; W_{i+2} | W_{i+1})` against first-order Markov surrogates.

Code: `src/b8lib.py`, `src/exp1.py`, `src/exp1_summary.py`, `src/exp2.py`, `src/exp2b_pmi_null.py` (exploratory), `src/exp3.py`, `src/exp3b.py` (exploratory). Raw numbers: `data/*.json`, tables `data/exp2_top_*.csv`, logs `data/*.log`.

## Results

### Experiment 1 - cross-validated perplexity (bits/word; perplexity in parentheses)

| corpus | M0 unigram | M1 word bigram | M2 suffix class | M4 order-2 | G | p(G) | C | G2 | p(G2) | G shuffled |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL | 8.052 (265.5) | 8.007 (257.2) | **7.931 (244.1)** | 7.998 (255.7) | 0.046 | 1.3e-5 | **2.66** | 0.000 | n/a | 0.000 |
| IT | 8.062 (267.2) | 8.030 (261.3) | **7.957 (248.5)** | 8.020 (259.7) | 0.032 | 5.1e-6 | **3.25** | 0.000 | n/a | 0.000 |
| LATIN | 7.553 (187.8) | 7.110 (138.2) | 7.239 (151.1) | 7.083 (135.6) | 0.443 | 7.5e-7 | 0.71 | 0.031 | 0.0015 | 0.000 |
| TIMM | 8.681 (410.3) | 8.532 (370.2) | 8.606 (389.6) | 8.524 (368.2) | 0.148 | 3.3e-6 | 0.51 | 0.000 | n/a | 0.000 |
| NAIBBE | 9.604 (778.3) | 9.558 (753.8) | 9.583 (766.7) | 9.558 (753.9) | 0.046 | 8.9e-6 | 0.47 | 0.000 | n/a | 0.000 |
| SYN2 (validation) | 8.605 | 8.605 | 8.605 | 8.582 | 0.000 | n/a | n/a | 0.035 | 0.0009 | 0.055 |

SYN2 is a post-hoc validation corpus (pure order-2 copy process, p = 0.3, ZL line lengths): it shows the M4 test can detect pure lag-2 structure, and the shuffled baseline shows the small residual gain that within-line shuffling itself induces (sampling without replacement).

Cross-corpus differences in G (Welch two-sided):

| comparison | difference | p |
|---|---|---|
| ZL - NAIBBE | -0.0005 | 0.87 |
| ZL - TIMM | -0.103 | 3.1e-6 |
| ZL - LATIN | -0.397 | 1e-6 |
| IT - NAIBBE | -0.014 | 0.0006 |
| IT - TIMM | -0.116 | 7.7e-6 |
| IT - LATIN | -0.410 | 1.6e-6 |

Pre-registered decisions: **D1** adjacent dependence is real - PASS for both ZL and IT (G > 0, p < 0.01). **D2** class-driven - PASS (C >= 0.5; ZL 2.66, IT 3.25; the suffix-class model actually beats the word-type model). **D3** shuffled control valid - PASS (G = 0.000 bits for ZL). **D4** closest control - NAIBBE for both (difference 0.0005 bits at p = 0.87 for ZL; 0.014 bits at p = 0.0006 for IT, below the 0.02 materiality threshold); clearly distinct from LATIN and TIMM in both.

### Experiment 2 - PMI of adjacent word pairs

Pair sets are small at this corpus size: ZL 65 pairs, IT 56, LATIN 20, TIMM 9, NAIBBE 365 (after the pre-registered count filters). Top-50 medians:

| corpus | median PMI | median classPMI/PMI | dominant-context share (obs / shuffled) | top-50 self-pairs | exact-permutation Bonferroni survivors |
|---|---|---|---|---|---|
| ZL | 3.25 | 0.39 | 0.156 / 0.091 | 4 | **0 / 65** |
| IT | 2.66 | 0.18 | 0.156 / 0.154 | 6 | **0 / 56** |
| LATIN | 3.01 | 1.00 | 0.171 / 0.083 | 0 | **17 / 20** |
| TIMM | 2.80 | 1.00 | 0.23 / 0.18 | 5 | **9 / 9** |
| NAIBBE | 4.42 | 0.02 | 0.15 / 0.10 | 1 | **0 / 365** |

Example top pairs (ZL): `o l` (n=26, PMI 5.26), `aiin okal` (10, 5.06), `qokain chckhy` (10, 4.79), `shey qokain` (17, 4.44), `dar ar` (10, 4.21), `otar ar` (12, 4.21), `okar ar` (12, 4.21), `ar al` (18, 4.18), `chol chol` (24, 4.13). IT repeats most of these: `okar ar` (13, 5.18), `aiin al`, `qokain chckhy`, `shey qokain`, `qokar shedy`, `chol chol`, `qokeedy qokeedy`. 35 of the ZL and IT top-50 pairs are shared, with Spearman 0.88 between their PMI values.

Pre-registered classification: **not formulaic** - the median dominant-context share is far below 0.5 (0.156 in both ZL and IT); a matched shuffled baseline gives 0.091 (ZL) and 0.154 (IT), so only ZL shows a mild excess. **Class-driven verdict at the pair level**: ZL is "partly class-driven" (ratio 0.39, in the 0.2-0.5 band) and IT is "type-specific" (0.18 < 0.2) - note this is weaker than the sequence-level result of Experiment 1, where suffix classes dominated.

Calibration is the decisive part (exploratory, `src/exp2b_pmi_null.py`, because the pre-registered global 99th-percentile floor is count-mismatched): against an exact pair-specific within-line permutation null (499 shuffles, matching both marginals and within-line burstiness), ZL and IT have no pair that survives Bonferroni correction, while Latin has 17/20 and the Timm text 9/9. A Poisson null with the same marginals would call 50/50 ZL pairs significant, and a pooled count-matched null calls none: the Poisson null is overconfident because word occurrences are bursty, which is exactly why the exact permutation null is the right one. So the Voynich top pairs are reproducible across transcriptions but individually not distinguishable from noise.

### Experiment 3 - lag structure

`Delta_k = I_obs - mean(I_perm)` in bits, 499 within-line permutations:

| corpus | Delta_1 | p | Delta_2 | p | Delta_3 | p | Delta_2/Delta_1 |
|---|---|---|---|---|---|---|---|
| ZL | 0.110 | 0.002 | -0.001 | 0.588 | -0.021 | 0.994 | -0.01 |
| IT | 0.088 | 0.002 | -0.003 | 0.650 | -0.024 | 0.996 | -0.03 |
| LATIN | 0.291 | 0.002 | 0.056 | 0.002 | 0.005 | 0.338 | 0.19 |
| TIMM | 0.256 | 0.002 | 0.046 | 0.002 | -0.003 | 0.598 | 0.18 |
| NAIBBE | 0.192 | 0.002 | 0.014 | 0.002 | 0.009 | 0.020 | 0.07 |

Pre-registered decisions: **D5** dependence at lag k - lag 1 present in all five corpora; lag 2 present in LATIN, TIMM and NAIBBE but **not in ZL or IT**; lag 3 absent everywhere at the 0.01 threshold (NAIBBE p = 0.020). **D6** beyond first order (primary, cross-validated) - `G2 > 0.01` bits with p < 0.01 only for LATIN (0.031, p = 0.0015); for ZL and IT the tuned trigram weight is 0 in every fold, so G2 = 0.000 and the rule fails. **D7** CMI corroboration (secondary) - with the pre-registered smoothed chain, `CMI_2` is above the surrogate 99th percentile in ZL (4.060 vs 3.939 +/- 0.016, p = 0.005) and IT (4.020 vs 3.904, p = 0.005), which would corroborate D6. But the exploratory empirical-chain null (`src/exp3b.py`, lambda = 1) gives the opposite ordering for the controls - LATIN observed 3.563 vs surrogate 3.687 (p = 1.000), TIMM 3.581 vs 3.738 (p = 1.000) - so the CMI statistic is not calibrated well enough to compare corpora. Per the pre-registration, D6 is primary: **the corroboration is reported as inconclusive, not as support**.

## What the numbers say

1. **Neighbor dependence in the Voynich text is real but weak, and at word level it is cipher-like, not language-like.** G = 0.046 / 0.032 bits per word in ZL / IT. This is indistinguishable from the Naibbe homophonic cipher (0.046), 3-4 times below the self-citation generator (0.148) and 10-14 times below Latin prose (0.443).
2. **It is suffix-class-driven.** The class-context model outperforms the exact word-context model in both transcriptions (C = 2.66, 3.25), and several top PMI pairs share suffix classes (`-ar`, `-al`, `-edy`) rather than forming fixed phrases.
3. **It is local.** Lags 2 and 3 show no dependence above the permutation null, while Latin, the self-citation generator and even the ciphertext do show lag-2 dependence. The order-2 cross-validated gain is exactly zero in both Voynich transcriptions.
4. **No pair-level formulaicity.** The top PMI pairs replicate across ZL and IT (35/50 shared, Spearman 0.88) but no individual pair survives multiple testing; the dominant-context concentration is at chance in IT and only mildly above it in ZL. The Voynich text repeats words adjacently (`chol chol`, `qokeedy qokeedy`) and chains suffixes, but it does not repeat fixed multi-word formulas at a rate above chance.

The result sits in an interesting tension with E1 of wave 2, which found the Voynich end-to-start *glyph* coupling to be much stronger than Latin's. At the word-identity level the Voynich text is at cipher level; whatever grammar it has appears to operate below the word level.

## Limitations

- Only one natural-language control (Caesar's Latin, 20k words); G depends on vocabulary size and corpus size, and absolute bits are not perfectly comparable across corpora. The ranking is unlikely to be a size artifact (the smallest corpus, Latin, has the largest G; the largest, Naibbe, is tied with ZL), but a matched-size, multi-language control set is needed before calling the scale universal.
- The Naibbe control is a reimplementation of a published cipher, and the Timm control is a documented caricature, not the authors' code.
- Only 65 (ZL) / 56 (IT) word pairs pass the pre-registered PMI filters; PMI at 38k words is intrinsically noisy, and the n-matched calibration was added after seeing that the pre-registered floor is count-mismatched (labelled exploratory).
- The suffix class is fixed at the last two glyph units; other definitions could shift the class-capture numbers.
- The order-2 cross-validated test is underpowered: it detects a strong synthetic lag-2 process (0.035 bits) and Latin (0.031) but would miss weaker order-2 structure.
- `CMI_2` estimates are sensitive to the null chain's smoothing (smoothed vs empirical chain give contradicting control orderings), so they are reported but not used for a conclusion.
- Lines are treated as independent units; dependence across line breaks is not modelled.

## Next test

1. Repeat Experiment 1 with size-matched prose in several languages (English, Italian, German) and with the Naibbe cipher applied to each, to turn the single Latin point into a language/cipher band.
2. Decompose the suffix-class dominance: vary the class definition (1 glyph, 3 glyphs, stems, Brown clustering) and test whether the class model's advantage comes from morphological classes or from mere frequency pooling.
3. Test section-wise neighbor structure (Currier A/B, herbal vs astronomical) - the aggregate may hide a locally stronger grammar.
4. If GC can be normalized at the word level, replicate the lag-2 null there; otherwise use the Yale IIIF scans only for the section split.
