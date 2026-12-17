
======================================================
FILE: wave10/p-hmm-gain/REPORT.md
# P HMM gain - REPORT
## 4. Results

### 4.1 Known-answer controls (D0)

Word level (the pre-registered primary): the HMM estimator does **not** pass its known-answer
controls. On an i.i.d. word sample of the same size it is 0.033 bits *worse* than the
unigram; on a first-order Markov sample it is 0.090 bits worse than the bigram; and on a
true 3-state HMM sample it gains only +0.023 bits over the unigram, below the registered
0.05 threshold.

| synthetic | expected | measured | registered | outcome |
|---|---|---|---|---|
| SYN_iid (word) | dU ~ 0 | dU = -0.0328 [-0.0387, -0.0263] | abs(dU) <= 0.01 | FAIL |
| SYN_bigram (word) | dB ~ 0 | dB = -0.0901 [-0.0985, -0.0807] | abs(dB) <= 0.01 | FAIL |
| SYN_hmm (word, 3 states) | dU > 0.05 | dU = +0.0232 [+0.0096, +0.0347] | dU >= 0.05 | FAIL |
| SYN_letters_iid (glyph) | dU ~ 0 | dU = -0.0001 [-0.0003, 0.0000] | abs(dU) <= 0.01 | PASS |
| SYN_letters_hmm (glyph, 3 states) | dU > 0.05 | dU = +0.4593 [+0.4514, +0.4674] | dU >= 0.05 | PASS |

All three word-level failures are in the *conservative* direction (the HMM is worse than
the baseline), so the word-level gain is not manufactured by the estimator, but its scale
is not calibrated. The glyph-level estimator passes both controls. Per the pre-registered
rule, the word-level D1/D2/D4 outcomes below are therefore **descriptive only**, while the
glyph-level ones are decided.

### 4.2 Word level (descriptive; D0 failed)

Bits per word token, pooled over 5 folds; positive dU/dB = HMM better.

| corpus | tokens | unigram | bigram | HMM | G1 | dU (99% CI) | dB (99% CI) | K per fold |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL | 20009 | 7.448 | 7.416 | 7.340 | +0.0315 | +0.1077 [+0.0911, +0.1236] | +0.0763 [+0.0597, +0.0928] | [10, 12, 10, 16, 4] |
| IT | 20000 | 7.430 | 7.407 | 7.335 | +0.0229 | +0.0945 [+0.0786, +0.1099] | +0.0717 [+0.0566, +0.0877] | [8, 10, 10, 16, 6] |
| LATIN | 20007 | 7.497 | 7.116 | 7.495 | +0.3809 | +0.0026 [-0.0096, +0.0146] | -0.3783 [-0.4061, -0.3497] | [8, 8, 3, 16, 8] |
| ITALIAN | 20009 | 7.082 | 6.681 | 6.922 | +0.4014 | +0.1598 [+0.1454, +0.1744] | -0.2417 [-0.2667, -0.2189] | [3, 8, 10, 8, 16] |
| NAIBBE | 20007 | 7.690 | 7.687 | 7.699 | +0.0033 | -0.0092 [-0.0201, +0.0026] | -0.0125 [-0.0240, -0.0005] | [8, 4, 8, 8, 10] |
| TIMM | 20006 | 6.940 | 6.849 | 7.064 | +0.0911 | -0.1247 [-0.1384, -0.1115] | -0.2159 [-0.2374, -0.1960] | [12, 16, 12, 8, 10] |

The Voynich dU (+0.108 ZL, +0.095 IT) lies between the two natural languages (+0.003
Latin, +0.160 Italian), and well above the cipher (-0.009 Naibbe) and the generator
(-0.125 Timm). Independent bootstrap differences of ZL against each control (95%):

| control | ZL - control | 95% CI |
|---|---:|---|
| LATIN | +0.105 | [+0.090, +0.121] |
| ITALIAN | -0.052 | [-0.068, -0.035] |
| NAIBBE | +0.117 | [+0.102, +0.133] |
| TIMM | +0.233 | [+0.217, +0.249] |

**The profile matters more than dU alone.** In the joint (G1, dU) plane the Voynich is
closest to NAIBBE (Euclidean 0.12) and not to a language (LATIN 0.37, ITALIAN 0.37): its
first-order gain is tiny (+0.031, like Naibbe's +0.003) while its HMM gain over the bigram
is positive (+0.076) - in every control the HMM fails to beat the bigram (dB from -0.38
to -0.01). The Voynich is the only corpus whose hidden-state model beats a first-order
Markov model. On dU alone the pre-registered D2 rule returns
"language-like" (closest control ITALIAN, margin 0.052 + 0.005 < 0.117 to the nearest
non-language control); on the joint profile it would return "cipher-like".

**Currier A/B (descriptive).** Splitting the ZL sample by the Currier language of its
pages: A (n = 6,389 held-out words) dU = -0.0276 [-0.0491, -0.0068], K = [6, 12, 16, 10, 12];
B (n = 13,264) dU = +0.0772 [+0.0596, +0.0959], K = [8, 16, 12, 16, 10]. This reproduces the
sign split reported by PR #7 (A negative, B positive) on a different pipeline, but the two
halves differ in size (the ZL sample is B-heavy), so size is a confound here.

**Vocabulary cap 250 (descriptive, reference-style).** With only the 250 most frequent
training types (+UNK), every corpus gains: ZL +0.145, IT +0.140, LATIN +0.101, ITALIAN
+0.245, NAIBBE +0.042, TIMM +0.019. The ordering ZL between LATIN and ITALIAN is
preserved; the gap to NAIBBE and TIMM shrinks.

**K selection is weakly identified.** The median validation gap between the selected K and
the second-best K is 0.004-0.015 bits for the six corpora, i.e. the K choice is essentially
noise; the per-line bootstrap does not include this variance.

### 4.3 Glyph level (validated by D0)

Bits per letter token (letters only; each word is a separate sequence, so word lengths
are external).

| corpus | tokens | unigram | bigram | HMM | G1 | dU (99% CI) | dB (99% CI) | K per fold |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL | 99733 | 3.866 | 2.471 | 2.218 | +1.3944 | +1.6473 [+1.6319, +1.6618] | +0.2529 [+0.2459, +0.2605] | [16, 16, 16, 16, 16] |
| IT | 101416 | 3.863 | 2.478 | 2.237 | +1.3851 | +1.6265 [+1.6117, +1.6407] | +0.2414 [+0.2351, +0.2482] | [16, 16, 16, 16, 16] |

======================================================
FILE: wave10/p-mz-test/REPORT.md
# P MZ test - Montemurro-Zanette semantic information on the Voynich text and controls
## 5. Results

### 5.1 Validation (gate passed)

- Exact vs Monte-Carlo H_rand (20,000 draws): f = 10: 3.1485 vs 3.1471
  (diff 0.0015 bit); f = 50: 4.8307 vs 4.8319 (diff 0.0012).
- Synthetic topic text (10 topics, 500-word vocabulary, no language):
  I_w = +0.208, p = 0.005.
- i.i.d. Zipf text: I_w = +0.011, p = 0.045 (not significant at 0.01; the
  deviation is within the permutation noise, sd = 0.0065).

### 5.2 Primary comparison

N = 10,000 tokens, 200-token segments, min_freq = 10. "Null" is the shuffled
distribution (200 permutations): mean ± sd. p is one-sided for I > null.

| corpus | types f>=10 | I_w (bits) | type mean | median | p90 | null mean ± sd | p | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL | 172 | **+0.257** | +0.237 | +0.224 | 0.561 | +0.000 ± 0.010 | 0.005 | [+0.196, +0.288] |
| IT | 166 | **+0.290** | +0.277 | +0.236 | 0.628 | -0.000 ± 0.008 | 0.005 | [+0.218, +0.322] |
| LATIN | 158 | **+0.140** | +0.175 | +0.140 | 0.497 | -0.000 ± 0.011 | 0.005 | [+0.098, +0.154] |
| ITALIAN | 143 | **+0.109** | +0.180 | +0.123 | 0.539 | -0.001 ± 0.007 | 0.005 | [+0.072, +0.122] |
| MACER | 180 | **+0.054** | +0.058 | +0.028 | 0.270 | +0.000 ± 0.010 | 0.005 | [+0.015, +0.068] |
| NAIBBE | 116 | **-0.032** | -0.035 | -0.027 | 0.140 | -0.000 ± 0.011 | 1.000 | [-0.062, -0.023] |

Ordering: ZL, IT > LATIN > ITALIAN > MACER > shuffled ~ 0 > NAIBBE.
NAIBBE is significantly *anti-clustered* (z = -2.95, two-sided p ~ 0.003):
its word tokens are spread more evenly than random.

### 5.3 Pre-registered predictions

| id | prediction | outcome | numbers |
|---|---|---|---|
| H1 | LATIN and ITALIAN: I_w > 0.05, p < 0.01 | **confirmed** | 0.140, 0.109 |
| H2 | NAIBBE not distinguishable: I_w <= 0.05 or p >= 0.01 | **confirmed** | -0.032, p = 1.0 |
| H3 | ZL and IT: I_w > 0.05, p < 0.01 | **confirmed** | 0.257, 0.290 |
| H4 | abs(I_w(ZL) - I_w(IT)) <= 0.05 | **confirmed** | 0.033 |
| H5 | "language-like" if ZL CI overlaps LATIN or ITALIAN CI | **not met** | ZL [0.196, 0.288] vs [0.098, 0.154] / [0.072, 0.122] |
| H5 | "above prose" if ZL lower bound > both prose upper bounds | **met** | 0.196 > 0.154 and 0.122 |
| H5 | "separate from cipher" if ZL CI excludes NAIBBE CI | **met** | [-0.062, -0.023] |
| H6 | I(Voynich) >= I(LATIN), I(ITALIAN); > I(NAIBBE) | **confirmed** | 0.257 >= 0.140, 0.109; > -0.032 |

So I_MZ places the Voynich *above* both prose controls (not inside their
range), far from the cipher and from shuffled text.

### 5.4 Sensitivity (all secondary, same protocol)

Weighted mean I_w:

| setting | ZL | IT | LATIN | ITALIAN | MACER | NAIBBE |
|---|---:|---:|---:|---:|---:|---:|
| primary (mf 10, seg 200) | 0.257 | 0.290 | 0.140 | 0.109 | 0.054 | -0.032 |
| min_freq 5 | 0.238 | 0.261 | 0.141 | 0.113 | 0.056 | -0.025 |
| min_freq 20 | 0.279 | 0.303 | 0.124 | 0.090 | 0.054 | -0.032 |
| segments 100 | 0.256 | 0.262 | 0.112 | 0.107 | 0.042 | -0.028 |
| segments 500 | 0.204 | 0.185 | 0.162 | 0.121 | 0.056 | -0.010 |
| page-matched (110 segments) | 0.265 | 0.279 | 0.097 | 0.105 | 0.063 | -0.019 |

The ordering is stable in every setting: ZL/IT above LATIN and ITALIAN, MACER
lower, NAIBBE last.

### 5.5 Page-matched segmentation

Using the real ZL page boundaries within the first 10,000 tokens (110 pages,
lengths 1-207) for ZL/IT and a random partition with the same length multiset
for the other corpora: ZL +0.265, IT +0.279, LATIN +0.097, ITALIAN +0.105,
MACER +0.063, NAIBBE -0.019. Same conclusions as the primary analysis.

### 5.6 Replication check against PR #7 (descriptive)

Full ZL (38,623 tokens, 227 pages), min_freq = 15, unweighted type mean:
+0.348 (PR: 0.313 for Voynich B, 0.299 for A). Full IT: +0.354 (PR: 0.319).
Weighted means: +0.477 (ZL), +0.492 (IT). Our values are 0.03-0.04 bits higher,
consistent with different token filters and our mixing of Currier A and B; the
implementation agrees at the order-of-magnitude level. We do not reproduce the
PR's exact numbers, and its Voynich-vs-generator conclusion is not tested here.

### 5.7 Exploratory within-section check (not pre-registered)

Is the Voynich excess only section heterogeneity? Recomputing inside one
section (section map from wave3/b5-sections, first 10,000 tokens, primary

======================================================
FILE: wave10/q24-all-cuts/REPORT.md
# Q24 all cuts at f56r - REPORT
## 5. Results

### 5.1 Primary window (IT f56r.1-2, direction R)

| model | complete assignments | min unused signs | null rate, lower shuffled (MC / exact) | null rate, upper shuffled (MC / exact) |
|---|---:|---:|---|---|
| R1 | **0** | - | 0/9999 / 0/24 | 0/9999 / 0/3 |
| R2 | **1** | 7 | 2506/9999 = 25.07% / 6/24 = 25% | 3338/9999 = 33.39% / 1/3 = 33.3% |
| R2e | **0** | - | 0/9999 / 0/24 | 0/9999 / 0/3 |
| R4 | **0** | - | 0/9999 / 0/24 | 0/9999 / 0/3 |
| STRICT (all models) | **0** | - | - | - |

Direction L: every model gives 0.

The unique R2 witness is `k|or + ch|y ; ch|y + ch|ykey ; chyke|y + ch|oty`. Word `chy` is cut once (`ch|y`) and serves as prefix in join 1 and suffix in join 2; word `chykey` is cut twice (`ch|ykey` for join 2, `chyke|y` for join 3), which R1 forbids and R2 accepts because 2 + 1 <= 6. The isolated join counts computed by our code are 1, 2, 1 - identical to the repo's `bords_possibles` row.

**Length budget (explains R2e = 0):** the three top words total 9 signs; exact consumption of the interior words would need 3 + 6 = 9 signs there plus at least one on each outer word = 11 > 9.

### 5.2 Page scan

378 clean 3/4-word window pairs tested (IT 133 per direction, ZL 56 per direction, both directions), 17 adjacent pairs per edition. Complete assignments: IT R2 = 1 (the primary window only), IT R1 = R2e = R4 = 0, ZL all models = 0. Under the S139-style null that shuffles both lines, the mean number of R2 windows per page is 0.06 and the primary window has a raw p = 0.035 - not significant after Bonferroni over the 378 windows tested (or even over the 133 IT windows). Under the pre-registered one-line nulls the same window is at 25% (lower) / 33% (upper).

### 5.3 Controls

- S139 example `kchedy kary okeey qokar shy` -> `kedy okary qokeey shar`: in L, R1-strict = 1 (slack 0) and R2 = 1; in R, 0. Passed.
- Mirrored example `kchary keey okar qoky`: in R, R1-strict = 1 and R2 = 1. Passed.
- R1 product enumeration vs independent DP: 8,000/8,000 comparisons agree.
- Exact and Monte Carlo nulls agree (6/24 vs 25.07%, 1/3 vs 33.39%).


======================================================
FILE: wave10/q38-stable-sign/REPORT.md
# Q38 - Stable sign value: does a repeated sign keep one value across words?
## 6. Results on the manuscript

P0 prose, EVA characters (permutation band and Markov maxima from 5 and 4
generated controls respectively):

| reading | tokens | cases | acc | base | skill | perm band | Markov2 max | Markov3 max | excess over best n-gram |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| ZL-P0 | 33 885 | 10 970 | 0.742 | 0.346 | **+0.396** | -0.003 .. +0.002 | +0.260 | +0.260 | **+0.136** |
| IT-P0 | 33 383 | 11 064 | 0.742 | 0.342 | **+0.401** | +0.002 .. +0.007 | +0.224 | +0.196 | **+0.177** |
| GC-P0 | 35 540 | 5 201 | 0.645 | 0.378 | **+0.267** | -0.006 .. -0.003 | +0.173 | +0.141 | **+0.094** |

Pre-registered gates:

- **G1: IDENTITY-POSITIVE.** ZL +0.396 >= +0.05, IT and GC also >= +0.05, none <= 0.
- **G2: above controls** for all three readings (excess >= +0.03).
- Interpretation band (>= +0.10): *language-like identity consistency* for all three.

The 2,1,1,1 census (P4) shows the same in his own example's terms. In ZL,
3 120 words have that profile and the repeated sign is `i` in 1 261 of them
(40 %), `e` in 919 (29 %), `o` in 513 (16 %); the top five carry 94 %. The
Torah gives 1 870 such words with ו 456, מ 373, ה 351, י 214, ב 117 (top five
81 %); the Kuzari gives ה 592, ו 540, מ 364, נ 279, י 235 (79 %). A per-word
permutation drops the top-five share to 0.26 (Torah) and 0.15-0.16 (ZL). So
"which sign repeats" is highly structured in the manuscript, not uniform.


======================================================
FILE: wave10/q41-rearrangement/REPORT.md
# Q41 · Can a free-rearrangement reading predict word correspondences without sign order or a post-hoc direction?
## 5. Results

### 5.1 What a free-rearrangement reading can and cannot predict (formal)

For a token t, m(t) is invariant under any permutation of its signs, hence under
reversal (C2). If phi(m(t)) is the reading's output, then m(t) = m(t') implies
equal output for every key phi (C3). Therefore the finest key-free prediction
available to any free-rearrangement reading is exactly the multiset partition,
and no direction choice can change it. This part needs no data and no statistics;
the numerical checks in Section 5.5 confirm the invariance exactly.

### 5.2 Multiset structure (B1, B1b)

| Text | Types | Classes | Compression | Token-weighted class size | Tokens in multi-type classes | Max class |
|---|---:|---:|---:|---:|---:|---:|
| Manuscript ZL | 6,812 | 5,134 | 0.754 | 1.98 | 50.7% | 12 |
| Manuscript IT | 6,892 | 5,154 | 0.748 | 2.04 | 52.7% | 12 |
| Manuscript GC | 8,025 | 6,816 | 0.849 | 1.55 | 35.6% | 7 |
| Plain Latin | 5,608 | 5,503 | 0.981 | 1.06 | 5.3% | 3 |
| Ana-1 Latin | 14,285 | 5,503 | 0.385 | 9.84 | 82.2% | 101 |
| Ana-2 Latin | 16,177 | 9,800 | 0.606 | 4.41 | 61.9% | 48 |
| Rand Latin | 17,024 | 15,071 | 0.885 | 1.45 | 29.2% | 7 |
| Plain Italian | 5,864 | 5,600 | 0.955 | 1.19 | 17.7% | 5 |
| Ana-1 Italian | 11,280 | 5,600 | 0.497 | 5.11 | 70.8% | 68 |
| Ana-2 Italian | 13,130 | 8,869 | 0.676 | 3.01 | 56.0% | 37 |
| Rand Italian | 13,762 | 11,580 | 0.841 | 1.64 | 37.0% | 7 |

Controls are on 20,000 tokens; the manuscript on all P0 tokens.

**Concentration (B1b), mean top-spelling share of multi-type classes**: ZL 0.627,
IT 0.633, GC 0.650; plain Latin 0.658, Ana-1 Latin 0.346, Ana-2 Latin 0.388, Rand
Latin 0.477; plain Italian 0.658, Ana-1 Italian 0.377, Ana-2 Italian 0.410, Rand
Italian 0.471.

Reading: the manuscript's anagram classes are dominated by one spelling, close to
natural plaintext and far from a genuinely free permutation, where the same word
spreads over many arrangements. The largest multi-type class in ZL is ol (515 tokens)
plus lo (20); chedy (479) plus dchey (16) plus yched (2). Whatever "free
rearrangement" means for this text, it is not visibly exercised.

### 5.3 Correspondence power on real anagram ciphers (B2)

Precision (P), recall (R) and V-measure (V) of the predicted word equivalence
against the true plaintext word, 20,000 tokens:

| Control | M multiset (V, P, R) | T exact type (V, P, R) | D up to reversal (V, P, R) |
|---|---|---|---|
| Ana-1 Latin | 0.998, 0.986, 1.000 | 0.907, 0.993, 0.348 | 0.919, 0.993, 0.681 |
| Ana-2 Latin | 0.934, 0.990, 0.320 | 0.884, 0.997, 0.105 | 0.888, 0.998, 0.153 |
| Ana-1 Italian | 0.995, 0.951, 1.000 | 0.930, 0.965, 0.658 | 0.945, 0.947, 0.865 |
| Ana-2 Italian | 0.935, 0.952, 0.367 | 0.896, 0.966, 0.246 | 0.902, 0.956, 0.286 |
| Rand Latin | 0.831, 0.106, 0.008 | 0.841, 0.122, 0.004 | 0.839, 0.112, 0.007 |
| Rand Italian | 0.794, 0.199, 0.037 | 0.810, 0.225, 0.035 | 0.805, 0.203, 0.037 |

Three facts matter:
1. The **power gate passes**: on a real anagram cipher the order-free prediction
   is excellent (V 0.998, P 0.986), far above the random-multiset null.
2. Ignoring sign order **does not hurt**: M beats T on recall everywhere (1.000
   vs 0.348; 0.367 vs 0.246) at equal precision. Q41's "without internal order"
   clause is not what limits a reading.
3. **Homophones and nulls** are what limits it: recall falls from 1.000 to 0.320
   (Latin) and from 1.000 to 0.367 (Italian).
4. Allowing a **post-hoc direction choice** (D) nearly doubles recall over T
   (0.348 to 0.681 in Latin, 0.658 to 0.865 in Italian): direction freedom buys a
   large apparent gain without any new evidence, which is exactly why Q41 forbids
   it.

Note that with a bijective key the multiset partition of the cipher equals that
of the plaintext, so M's scores are identical for plaintext and Ana-1. Natural
language has almost no multiset ambiguity (compression 0.96-0.98); the
manuscript has much more (0.75-0.85). If the manuscript is a natural language
under free rearrangement, its key therefore cannot be close to bijective: it
must merge many signs (homophones) or use nulls. But those are precisely the
keys under which correspondence recall collapses to about a third.

### 5.4 Context consistency of the manuscript's classes (B3)

Cosine similarity of context profiles (mean):

| Text | Candidates | SELF | RAND | OVER | Permutation p |
|---|---:|---:|---:|---:|---:|
## 6. Verdict against the pre-registered rules

- Power gate: **PASS** (Ana-1 Latin M: V = 0.998, precision = 0.986).
- Consistency gate: **FAIL**. ZL fails both clauses (p = 0.105, effect below the
  midpoint), GC does not replicate (p = 0.958, effect negative), IT passes its replication clause
  (p = 0.033) but with a small effect, only 45% of the way from RAND to SELF.
- Decision rule: negative. **Q41 is answered negatively for a key-free
  free-rearrangement reading on this corpus.**

The honest nuance: the requirement is not impossible in principle. In a real
anagram cipher the order-free prediction is as good as or better than the
order-using one. The manuscript just does not behave as if its multiset classes
were words: its anagram classes are dominated by single spellings, and their
members are no more contextually interchangeable than frequency- or
sign-overlap-matched non-anagrams. To make word correspondences, a
free-rearrangement reading needs an explicit key and a language model, and its
predictions must then be tested on text not used to choose them. Free
rearrangement alone predicts nothing that survives.


======================================================
FILE: wave10/q57-multi-spelling/REPORT.md
# Q57 Multi-spelling repertoire - REPORT
## 3. Methods (summary; full plan in PRE-REGISTRATION.md)

**R** (exact source protocol): within each page, adjacent equal pairs divided by
the expected count under a uniform permutation of the page's words,
Expected = sum_w v_w(v_w-1)/n, counts aggregated before division. Voynich: 9,000
words per Currier language (page header `$L`), real pages. Other texts: 9,000
tokens cut into 150-token pages. Verified against the source's
`proof-by-example.json` ("aabab" -> 0.625, "aabcB" -> 2.5).

**Transformation families** (applied to LATIN-AUG; sensitivity on LATIN-CAE and
ITALIAN): splitting (random k = 2, 3, 5; frequency-ranked; context-dependent),
merging (edit-distance-1 components; random merges with the same component-size
profile; 4-letter stems), and a combination.

**Context interchangeability**: for edit-1 type pairs with both frequencies
>= 10, cosine of pooled neighbour-count profiles, compared with random type
pairs frequency-matched on **both** members' frequency deciles (2,000 draws).
Delta = median(observed) - median(null). The null was pre-registered as
matching only the rarer frequency; that version failed its own shuffle control
(ZL shuffled Delta = 0.066, Latin shuffled 0.093), so both-frequency matching
was adopted and the shuffle controls then collapsed to about 0 (ZL 0.001,
Latin -0.001). Both versions are reported below.

## 4. Results

### 4.1 Study 1 - exact enumeration (the premise)

All repertoires of sequences of length 5 over {a,b} with 1-2 spellings per word
in {x,y,z}: 6,246 cases. R ranges from 0.0 to 2.5; against the identity
repertoire R increases in 2,580 cases, is equal in 1,032 and decreases in 2,634.
The source's correction is confirmed: R is not invariant under non-injective
repertoires, and neither direction dominates. (The source's own enumeration
used a different case set: 5,832 cases, 2,112 up, 2,508 down.)

### 4.2 Study 2 - can a repertoire reach the Voynich's R?

Voynich replication (9,000 words per language, real pages):

| corpus | R | obs | exp | pages | types |
|---|---:|---:|---:|---:|---:|
| ZL-A | **1.042** | 81 | 77.7 | 95 | 2,708 |
| ZL-B | **1.149** | 91 | 79.2 | 44 | 2,194 |
| IT-A | **1.154** | 90 | 78.0 | 96 | 2,762 |
| IT-B | **1.163** | 92 | 79.1 | 44 | 2,230 |

These are the source's published values (1.04 / 1.15 / 1.15 / 1.16): exact
replication.

References at the same setting: LATIN-AUG 0.144, LATIN-CAE 0.000, ITALIAN 0.087,
NAIBBE-C 0.404, TIMM 12.29 (see limitation below).

Transformations of LATIN-AUG (9,000 tokens, 150-word pages):

| transformation | R | types |
|---|---:|---:|
| identity | 0.144 | 3,580 |
| split random k=2 / 3 / 5 | 0.222 / 0.199 / 0.084 | 4,279 / 4,669 / 5,230 |
| split frequency-ranked k=2..10 | 0.098 - 0.144 | 3,580 - 3,954 |
| split context-dependent k=2 | 0.184 | 4,227 |
| **merge edit-1 components** | **0.984** | **2,290** |
| merge random, same sizes | 0.793 | 2,290 |
| merge 4-letter stems | 0.314 | 1,673 |
| split (ranked, k=5) then merge edit-1 | 0.946 | 2,818 |

Merging edit-1 components turns 9 observed adjacent repeats into 2,366 (out of
8,999 adjacent pairs) while the expectation rises from 62.7 to 2,404.9: a
natural Latin text acquires the Voynich's R. The same merge gives R = 0.926 on
ITALIAN and 0.965 on LATIN-CAE. Splitting alone never exceeds 0.313 (exploratory
top-m splits included), so the pre-registered SPLIT-ZIPF readout gives
**k* = unreachable -> "R strongly constrains pure split repertoires"**. The
merge family is the inverse direction of non-injectivity; it reaches 0.984,
6% below the lowest Voynich value (1.042) with a type count within the
pre-registered +/-20% (2,290 vs 2,708).

Block-size diagnostic (exploratory, not pre-registered): the Voynich-Latin gap
is not a page-size artefact. At 30 / 150 / 9000-token blocks: ZL-A 1.00 / 1.16 /
1.57, LATIN-AUG 0.12 / 0.14 / 0.20.

### 4.3 Study 3 - context interchangeability of near-variant pairs

Delta = median cosine(edit-1 pair) - median cosine(matched random pair), with
bootstrap 95% CI over pairs:

| corpus | pairs | Delta | 95% CI | version 1 Delta |
|---|---:|---:|---|---:|
| **ZL** | 2,045 | **0.050** | [0.037, 0.063] | 0.094 |
| **IT** | 2,086 | **0.055** | [0.039, 0.069] | 0.103 |
| LATIN-AUG | 2,495 | 0.006 | [-0.008, 0.023] | 0.044 |
| LATIN-CAE | 443 | 0.010 | [-0.010, 0.033] | - |
| ITALIAN | 2,775 | 0.013 | [-0.003, 0.031] | 0.039 |
| TIMM | 5,486 | 0.013 | [0.011, 0.014] | 0.013 |
| NAIBBE-C | 262 | 0.024 | [-0.018, 0.073] | 0.061 |
| HOM-2 (calibration) | 183 | 0.012 | [-0.014, 0.042] | 0.038 |
| HOM-3 | 169 | 0.020 | [-0.001, 0.040] | 0.023 |
| HOM-5 | 191 | 0.037 | [0.009, 0.053] | 0.024 |

Pre-registered verdict, applied to ZL: Delta_Voy = 0.050 exceeds both natural
references (max 0.013) and at least half of the multi-spelling calibration
(0.5 x 0.012 = 0.006) -> **"multi-spelling-like"**. IT gives the same verdict.

The calibration is weak at 9,000 tokens for sparsity reasons: in HOM-2 only
51 of 183 edit-1 pairs are true variants and many profiles are disjoint. The
median cosine of *known* same-word variants in HOM-2 is 0.226 at a matched
34,780 tokens (0.324 on the full text), and the edit-1 Delta at 34,780 tokens is

======================================================
FILE: wave11/p-17-signature/REPORT.md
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

======================================================
FILE: wave11/q10-block-regularity/REPORT.md
# Q10 - Block regularity: what survives the choice of cuts and units?
## Results

### Positive control

The base configuration (ZL atoms, real cuts) reproduces `blocks.csv` exactly:
[187, 128, 127, 186, 187, 187, 260, 187, 306, 30], total 1,785 atoms. IT2a gives the same ten
totals although 4 of the 29 lines differ between editions (lines 17, 18, 27, 28, by +-1 in
compensating pairs). The agreement of block totals across editions is therefore partly
coincidental compensation, not per-line agreement.

### Unit grid (13 pre-registered definitions, real cuts)

| Unit | Definition | Block totals | T | E | R |
|---|---|---|---:|---:|---:|
| U01 | ZL atoms (base) | 187 128 127 186 187 187 260 187 306 30 | **4** | 1 | 1 |
| U02 | IT atoms | same as U01 | **4** | 1 | 1 |
| U03 | ZL grouped units (ckh cth cph cfh ch sh = 1) | 163 119 118 164 163 168 228 165 269 26 | 2 | 0 | 5 |
| U04 | IT grouped units | 163 118 114 164 163 164 228 165 257 26 | 2 | 0 | 2 |
| U05 | ZL words (split at .) | 33 25 26 35 33 34 46 35 60 6 | 2 | 0 | 2 |
| U06 | IT words (split at .) | 36 25 27 38 37 34 52 38 65 6 | 2 | 0 | 4 |
| U07 | ZL atoms + mark sign in preceding block | 188 129 128 187 188 188 261 188 307 30 | **4** | 1 | 1 |
| U08 | ZL atoms + punctuation counted | 221 152 153 222 220 219 309 223 370 35 | 1 | 0 | 4 |
| U09 | ZL atoms, first alternative | same as U01 | **4** | 1 | 1 |
| U10 | ZL atoms, last alternative | same as U01 | **4** | 1 | 1 |
| U11 | ZL atoms, unknown counted 0 | 187 128 127 186 187 186 260 187 306 30 | 3 | 0 | 1 |
| U12 | GC v101 glyph characters | 155 116 102 146 151 158 210 148 245 24 | 1 | 0 | 12 |
| U13 | ZL words (split at . and ,) | 37 26 28 39 36 35 53 39 69 6 | 2 | 0 | 4 |

**5 of 13 units (38%) keep T = 4 and E = 1; 8 of 13 break it.** U09 and U10 coincide with U01
because every bracketed alternative in this paragraph is a single character; U07 differs from
U01 only by +1 on blocks 1-9. The regularity therefore survives only in EVA atom counts:
coarser units (grouped signs, words), a punctuation-inclusive count, counting the unknown as
zero, and v101 glyph segmentation all destroy it.

### Cut grid

- **Single-boundary shifts** (+-1 line, 17 valid variants): only 5 keep T = 4 (mark 2 +-1,
  mark 3 +-1, mark 9 -1); the other 12 fall to T <= 3 (mark 5 falls to 2).
- **Drop one mark** (9 variants): T = 4 survives only when marks 2, 3 or 9 are dropped (3/9).
- **All independent -1/0/+1 shifts** (10,206 valid combinations): T >= 4 in 32 (0.31%), all
  with E = 1; T >= 3 in 4.1%.
- **Combined over units and shifts** (13 x 10,206 cells): 0.23% reproduce T = 4.

### Nulls and base rate

| Control | Result |
|---|---|
| Random cuts (10,000 draws, seed 1010) | p = 0.0020; 100k draws, seed 2026: 0.00165 |
| Line permutation, real sizes (10,000 draws) | p = 0.0010; 100k draws, seed 2026: 0.00131 |
| Manuscript-wide 29-line windows (3,502) | T = 4 in 2 (0.057%); T >= 3 in 0.46% |
| Near-equality under permutation | P(R <= 1) = 0.0006; P(R <= 2) = 0.0032 |

So the atom-count regularity is genuinely unusual under the matched nulls (p ~ 0.001), but the
window base rate is computed on ordinary text with a different line-length distribution and is
only indicative.


======================================================
FILE: wave11/q11-inscriptions/REPORT.md
# Q11 - Inscriptions of f75v / f76r and the text
## Results

All numbers are in `data/results.json`, `data/test_summary.csv` and
`data/per_inscription.csv`. Seeds are fixed (20261216).

| Test | ZL | IT | Threshold | Verdict |
|---|---|---|---|---|
| A1 sign = initial of next word | K = 1/9, p = 0.699 | K = 1/9, p = 0.710 | K >= 5 | negative |
| A2 acrostic LCSubstr | 4, p = 0.398 | 3, p = 0.980 | >= 6 | negative |
| B1 mean label match S | 3.300 (null 4.224), p = 1.000 | 3.450 (null 3.931), p = 0.9998 | p <= 0.01 | negative |
| B2 linked labels | 0/20 | 0/20 | >= 2 | negative |
| B3 exact recurrence | 2 (null 5.06), p = 0.981 | 2 (null 4.89), p = 0.976 | p <= 0.01 | negative |
| B4 local minus distant | -0.450 (null -0.503), p = 0.455 | -0.450 (null -0.742), p = 0.042 | p <= 0.01 | negative |
| A3 (descriptive) sign = initial of previous word | K = 2/9 | K = 2/9 | - | not significant |

Reading of the numbers:

- **A1.** The only match, in both transcriptions, is the sign `q` before the
  word `qotedshedy`: `q` is the most frequent initial of the page (113/560 =
  0.20), so one match is exactly what chance gives (expected 1.10). The nine
  signs are `sdqsolkrs`; the following words start `q q q c d s s c o` (ZL).
- **A2.** The best contiguous acrostic is 4 signs in ZL and 3 in IT; random
  permutations of the same sign multiset already reach 4 with probability 0.40.
- **B1/B2.** No label reaches the per-inscription linkage criterion. The highest
  S values are `qokal` and `qoted` (S = 5), both with Markov p > 0.37; in IT
  `olkchy` reaches S = 6 but p = 0.09. The 20 labels match the f75v text *less*
  than length-matched foreign labels do (3.30 vs 4.22 in ZL).
- **B3.** Only `qokal` and `dal` recur as whole words, fewer than the foreign
  control (null mean 5.06 in ZL). Both are among the most common words of the
  section, so their recurrence carries no specific link to this page.
- **B4.** There is no preference for the lines adjacent to the label block; the
  descriptive contrast is slightly negative in both transcriptions.


======================================================
FILE: wave11/q27-candidate-rows/REPORT.md
# Q27 candidate rows - REPORT
## 5. Results

### 5.1 Part A - the ambiguity is real but the posterior is usually peaked

| quantity | value |
|---|---:|
| admissible occurrences | 29,420 |
| occurrences with >1 candidate row | 9,155 (**31.12%**) |
| types with >1 candidate row | 375 / 2,790 (13.44%) |
| occurrence-weighted mean MAP share | 0.9798 |
| occurrence-weighted mean effective rows (2^entropy) | 1.068 |
| occurrences with MAP share >= 0.9 | 94.35% |
| MAP ties | 0 |

The pre-registered prediction P1 (>= 20% multi-row) is confirmed. Most ambiguity is a thin
tail of low-probability rows. Our analogue of study 136's "unique cut, several rows" is
40 of 5,980 single-two-reading-cut forms; this is a different population from their 208
and is not comparable numerically.

### 5.2 Part B - inside the table's model, MAP is optimal and calibrated

3,835 ambiguous draws (law prior) out of 20,000:

| rule | accuracy | 95% CI |
|---|---:|---|
| MAP | **0.9087** | [0.8992, 0.9174] |
| SPLIT | 0.9087 | [0.8992, 0.9174] |
| ATTEST | 0.8960 | [0.8859, 0.9052] |
| RANDOM | 0.4900 | [0.4742, 0.5058] |
| ORACLE | 1.0000 | [0.9990, 1.0000] |

No rule beats MAP: ATTEST is 1.3 points *worse* (McNemar 58 vs 9 discordant, p = 6.8e-10);
SPLIT is identical to MAP on every draw. MAP calibration is adequate: for posterior buckets
0.4-0.6, 0.6-0.8, 0.8-1.0 the accuracies are 0.552, 0.681, 0.966 against mean MAP shares
0.567, 0.700, 0.965 (172, 523, 3,140 cases).

With rows drawn **uniformly** instead of by their corpus counts (2,232 ambiguous draws), MAP
drops to 0.551, ATTEST to 0.548, RANDOM to 0.521, and the posterior is badly miscalibrated
(0.8-1.0 bucket: accuracy 0.583 at mean share 0.920). So the posterior's value depends on
the table's row prior being the right one - and there is no independent reason it is.

### 5.3 Part C - the external space criterion: boundaries are real, MAP selection is not

Evaluation set: 16,055 IT tokens on exactly matching IT/ZL lines, 296 internal ZL
separators (38 dots, 258 commas).

| set | seps | MAP hits | matched uniform | random candidate row | ANY candidate |
|---|---:|---:|---:|---:|---:|
| all tokens | 296 | 170 (57.4%) | 134.8 (45.6%) | 182.0 (61.6%) | 201 (67.9%) |
| single-row tokens | 243 | 150 (61.7%) | 114.2 (47.0%) | 150.0 | 150 (61.7%) |
| multi-row tokens (C2) | 53 | 20 (37.7%) | 20.6 (38.8%) | 32.0 (60.4%) | 51 (96.2%) |

- **The boundary model has external validity.** Where the row is unambiguous, its slot
  boundaries capture ZL separators at 61.7% against 47.0% for matched uniform positions
  (permutation p = 0.0001). Dots are stronger than commas (26/33 vs 124/210).
- **The literal C1 decision is met** (57.4% >= 50%, +12.6 points over uniform, p = 0.0001),
  **but the pre-registered random-row control does better** (61.6%). The effect therefore
  comes from the boundary structure shared by candidate rows, not from the MAP choice.
- **The C2 result is a significant negative for MAP.** Among multi-row tokens, MAP captures
  20/53 separators while a uniformly random candidate row averages 32/53; MAP is worse with
  p = 0.0003 (9,999 permutations). Cut1 alone: 10 hits vs 26 expected from random rows.
  ANY captures 51/53: the candidate set almost always contains a matching row, but MAP does
  not find it.
- Exploratory (not pre-registered) row rules on the same 53 separators: ATTEST 19,
  SPLIT 20, MAP 20, random-row expectation 32, ANY 51. None of the internal rules helps.
- Breakdown of the 52 multi-row cases: 8 MAP rows have no internal boundary at all (short
  words); for length 6, MAP hits only 3 of 18. The sample is small and the pattern is not
  homogeneous across lengths.

### 5.4 Part D - recurrence helps only with an oracle grouping

Two independent S4 triples from one row, 39,187 cases where the first form alone is
ambiguous:

| rule | accuracy |
|---|---:|
| SINGLE (MAP of first form) | 0.9092 |
| POOLED (shared row, both forms) | **0.9798** |
| ORACLE | 1.0 |

Gain +7.06 points, McNemar 501 vs 3,269 discordant, p < 1e-300. This is the quantitative

======================================================
FILE: wave11/th80-pen-threshold/REPORT.md
# TH80 - Pen threshold: can study 161's 80% bar be beaten, and is it calibrated?
## 4. Results

### 4.1 Reproduction (Q1)

Running the repository's own controls.injections() on the archived profile returns
exactly the published tuple: 7,701 placements and 1,585/3,670/4,674/5,835 hits
(20.58%, 47.66%, 60.69%, 75.77%). A separate vectorized reimplementation gives
identical guesses placement by placement. An independent brute-force
implementation (pure Python, statistics.median) agrees on 150 random placements
at two amplitudes for D0-D3. The headline is 5,835/7,701 = 0.7577
(Wilson 95% CI 0.748-0.767; window-cluster bootstrap 0.730-0.783). The 80% bar
needs 6,161 hits: 326 more, z = -9.3 under p = 0.8 if placements are treated as
independent (they are not; the shortfall survives the cluster bootstrap).

### 4.2 Detector comparison (Q2)

Hit rate by amplitude (window-cluster bootstrap 95% CI at 0.75):

| detector | a=0 (null) | a=0.25 | a=0.5 | a=0.75 | CI at 0.75 |
|---|---:|---:|---:|---:|---|
| D0 161 rule | 20.58% | 47.66% | 60.69% | 75.77% | 73.0-78.3 |
| D1 jump-only | 19.98% | 46.88% | 60.12% | 73.78% | 71.0-76.5 |
| D2 derivative | 20.44% | 37.76% | 60.98% | **76.39%** | 73.8-78.8 |
| D3 matched filter | 20.13% | 43.07% | 64.46% | 75.63% | 73.2-78.0 |
| D4 CUSUM | 9.99% | 21.26% | 22.59% | 23.79% | 21.5-26.2 |
| D5 pooled lines | 19.98% | 46.88% | 60.17% | 73.94% | 71.2-76.6 |

No detector reaches 80%. The best is D2 at 76.39%, 278 hits short. The CUSUM
detector stays near the null rate: its statistic plateaus after the ramp and the
first-maximum rule then favors early positions (its null rate is half of chance). The matched filter is the
best at a = 0.5 (64.46%) but not at 0.75.

### 4.3 Operating point (Q3)

| detector | tau_5 | power at tau_5 | tau_1 | power at tau_1 | AUC | P(> max of 100 nulls) |
|---|---:|---:|---:|---:|---:|---:|
| D0 | 0.791 | 8.6% | 0.861 | 4.3% | 0.695 | 5.6% |
| D1 | 0.806 | 8.5% | 0.861 | 4.8% | 0.681 | 6.1% |
| D2 | 0.758 | 8.9% | 0.803 | 4.3% | 0.748 | 5.5% |
| D3 | 1.046 | 5.0% | 1.102 | 3.1% | 0.759 | 4.4% |
| D4 | 9.051 | 0.8% | 10.115 | 0.3% | 0.668 | 1.4% |
| D5 | 8.865 | 9.3% | 23.809 | 0.3% | 0.683 | 3.0% |

tau_5 and tau_1 are the 95% and 99% quantiles of the null winning score, so the
alarm rate at these thresholds is 5% and 1% by construction. The power is the
fraction of placements that both hit and exceed the threshold. No threshold on any
detector reaches 80% power, because power can never exceed the unconditional hit
rate (76.39% at best).

The high-score tail is barely enriched in true hits: for D0, P(hit | s* >= tau_5)
= 76.8% against 75.8% unconditionally; at tau_1 it is 89.3%, but only 4.8% of
placements reach tau_1. A threshold buys almost no specificity for the cost of
most of the power.

### 4.4 Realistic ink noise (Q3)

Hit rate with an additive depth ramp J and white noise sigma, 100 replications of
all 7,701 placements per cell (n = 770,100 per cell). The null rate (J = 0) is
20.6-20.7% for every sigma, so the excess over 20.6% is the usable signal.

| J (absolute depth) | sigma 0.03 D0 / best | sigma 0.05 D0 / best | sigma 0.08 D0 / best |
|---|---:|---:|---:|
| 0.05 | 28.0 / 28.6 | 26.3 / 26.4 | 24.8 / 24.8 |
| 0.10 | 37.0 / 37.6 | 33.3 / 33.6 | 29.8 / 29.9 |
| 0.15 | 43.3 / 43.3 | 39.9 / 40.3 | 35.4 / 35.5 |
| 0.20 | 46.9 / 46.9 | 45.2 / 45.3 | 40.8 / 41.0 |

Best detector per cell is D1 (with D5 tied; D0 wins one cell) everywhere: the
median jump is the most robust rule in this regime, while the matched filter and
the derivative, which won on the multiplicative injection, lose 3-11 points. At J = 0.15 and
sigma = 0.05 the best recovery is 40.3%, far below 80%. Even J = 0.20 with low
noise gives only 46.9%. The artificial 80% bar sits at an absolute dip of 0.73,
about 3.7x the largest J tested (0.20) and 4.9x the J = 0.15 cell, and no tested
cell comes close to 80%.

### 4.5 Post hoc diagnostics (not pre-registered)

- Rank of the true cut among the 30 candidates at a = 0.75: rank 1 in 33.3% (D0),
  34.0% (D1), 65.2% (D2), 64.4% (D3); rank <= 2 in 68.6%, 67.7%, 75.7%, 72.6%.
  The two-proposal rule of 161's protocol would need both known marks in the top
  two: at these rates the probability for two marks is roughly 0.57 at best if

======================================================
FILE: wave12/p-historical-nulls/REPORT.md
# P historical nulls - a hardened historical-corpus null suite
## 4. Results

### 4.1 Voynich versus the historical distribution (primary, rewrapped)

| statistic | Voynich | historical min | median | max | percentile | label | pre-registered direction | outcome |
|---|---|---|---|---|---|---|---|---|
| h2 (bits) | **2.2068** | 2.8298 | 3.0099 | 3.2862 | **0.0** | outside | below | confirmed |
| H_word_mm (bits) | **10.3606** | 9.0329 | 9.9874 | 11.1718 | **63.6** | inside | upper half | confirmed (not outside) |
| within-line MI Delta | **0.1838** | 0.0177 | 0.0479 | 0.1413 | **100.0** | outside | above | confirmed |
| edge coupling Delta | **0.2491** | 0.5132 | 0.6587 | 1.2628 | **0.0** | outside | above | **reversed** |
| hapax rate | **0.6801** | 0.4751 | 0.5792 | 0.6803 | **90.9** | tail | above | partial |
| position NMI (bigram) | **0.0396** | 0.0031 | 0.0053 | 0.0066 | **100.0** | outside | above median | confirmed |
| position NMI (EVA suffix) | **0.0147** | 0.0006 | 0.0011 | 0.0013 | **100.0** | outside | above median | confirmed |

IT (34,411 words) gives the same picture: h2 2.2152, H_word_mm 10.4284,
within-line MI 0.1695, edge 0.2414, hapax 0.6777, position NMI 0.0411
(bigram).

### 4.2 Per statistic

**h2 (conditional glyph entropy).** Voynich 2.207 bits, below every
historical text (range 2.830 Tucher - 3.286 Sallust; Latin 3.149-3.286,
Italian 2.982-3.010, German 2.830-2.920, Czech 3.225): 0.62 bits below the lowest
historical text. This confirms the low-entropy picture of earlier waves.

**Word entropy.** 10.361 bits, percentile 64: ordinary. Latin is higher
(10.87-11.17), Italian and Czech around 9.8-10.8, German lower
(9.03-10.20). The Voynich's rich vocabulary is not exceptional once
vocabulary size is compared at the same token count.

**Within-line MI.** 0.184 bits, above all 11 texts (max 0.141, Dante;
Italian 0.053-0.141, Latin 0.024-0.048, German 0.024-0.073, Czech
0.018-0.046). The earlier Latin-only contrast (0.180 vs 0.032) is
reproduced, and the full suite shows the Voynich is 30% above the closest
natural text (Dante) and 3.8-7.7x the Latin values.

**Edge coupling (the decisive negative).** Voynich 0.249 bits, below all
11 texts (min 0.513 Boccaccio; Italian 0.513-0.535, Latin 0.567-0.746,
Czech 0.659-0.908, German 0.889-1.263). The pre-registered prediction was
the opposite. This extends wave2/e1's "edge coupling is generic" result:
not only is the Voynich's edge coupling not anomalous, it is the weakest of
the whole set, roughly half the lowest natural-language value. The Voynich
does have non-zero edge coupling (permutation p = 0.005), but its magnitude
is unremarkable for a natural text and small for the EVA inventory.

**Hapax rate.** 0.680 type-based, percentile 91: high but not outside
(Augustine 0.6803 is marginally higher, difference 0.0002; Labyrint 0.667).
The token share of hapax words is 0.137, mid-range (Augustine 0.185,
Labyrint 0.171, Caesar 0.143, Sallust 0.140 vs Tucher 0.058). So the
Voynich's high type-hapax rate comes with an ordinary hapax token share:
many rare types but not unusually many rare tokens.

**Position NMI.** Under the primary rewrap model, 0.0396 against
0.0031-0.0066 - outside, 6x the maximum. This is, however, the statistic
most exposed to the line model: with the source line breaks the Voynich is
at percentile 72.7 for the bigram version (Dante 0.0567 and the Czech Bible
0.0625 are higher) and 90.9 for the EVA-suffix version. The Voynich is
above the historical median under both models, but "outside the range"
holds only under the rewrapped model. Verse texts (Dante, Ariosto) and
verse-like Bible lines have meaningful short lines, like the manuscript;
Gutenberg prose lines do not.

### 4.3 Per-language medians (primary)

| statistic | Latin | Italian | German | Czech | Voynich |
|---|---|---|---|---|---|
| h2 | 3.156 | 2.987 | 2.866 | 3.225 | 2.207 |
| H_word_mm | 10.996 | 9.850 | 9.363 | 10.386 | 10.361 |
| within-line MI | 0.031 | 0.110 | 0.066 | 0.032 | 0.184 |
| edge Delta | 0.632 | 0.523 | 1.155 | 0.783 | 0.249 |
| hapax rate | 0.591 | 0.576 | 0.532 | 0.605 | 0.680 |
| position NMI (bigram) | 0.0043 | 0.0036 | 0.0055 | 0.0063 | 0.0396 |


======================================================
FILE: wave12/p-position-key-retry/REPORT.md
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


======================================================
FILE: wave12/p-super-unicity/REPORT.md
# REPORT - P super-unicity
## Results

### E1 - calibration on codes with known answers

| case | model | expected | product | brute force (<= 4) |
|---|---|---|---|---|
| C0 | prefix code a->0, b->10, c->11 | no witness <= 6 | none | none |
| C1 | a->0, b->01, c->10 | L* = 2 | 2 (`ac` vs `ba` = 010) | 2 |
| C2 | a->0, b->01, c->011 | L* = 3 (pre-registered) | none | none |
| C3 | homophonic a->{0,1}, b->{1,2} | L* = 1 | 1 | 1 |
| C4 | homophonic a->{0,1}, b->{2,3} | no witness <= 6 | none | none |
| C5 | substitution a->0, b->1, c->2 | no witness <= 6 | none | none |
| C2b (post-hoc) | a->0, b->1, c->001 | L* = 3 | 3 (`aab` vs `c` = 001) | 3 |

5/6 pre-registered cases match. **C2 deviated**: `{0, 01, 011}` is in fact
uniquely decodable (the pre-registered "bc vs bac" witness was an arithmetic
error - 01011 vs 010011); the product check and the independent brute force
agree. A genuine delayed-witness code was then added **post-hoc** (C2b):
it shows no witness at L = 2 and a witness at L = 3, which is exactly the
"sufficient length" control the pre-registration wanted. The deviation is
recorded in `data/calibration.json`. The check agrees with brute force on
every case.

### E2 - Naibbe ciphertext

**E2a, model level (pre-registered, character-level family).** Predicted
L* = 2; observed **L* = 2** (witness: plaintext `a` vs `db`, both encrypting
to `ol`: `ol` is a unigram glyph of `a`, and `db` is the prefix of `d`
plus the suffix of `b`). Match.

**E2b, ciphertext level (pre-registered, spaces removed, 100 windows).**

| w (tokens) | unique fraction | true plaintext present | truncated at 200 | median decodings | min-max |
|---|---|---|---|---|---|
| 4 | 0.00 | 1.00 | 0.35 | 106 | 6-200 |
| 6 | 0.00 | 1.00 | 0.90 | 200 | 8-200 |

Prediction for w = 6 was >= 90 % unique: **FAIL** (0 %). The validity
requirement (true plaintext present in every window) is met. Even the
untruncated windows have 6-8 decodings minimum, so the character-level
reading of this ciphertext is decisively non-unique.

**Exploratory token-level analysis (not pre-registered).** The actual file is
space-separated and the reference decoder reads it token by token; each token
is a unigram glyph or a prefix+suffix concatenation. Under that model:
5 007 / 11 554 ciphertext tokens (43.3 %) have more than one reading
(6 547 tokens 1 reading, 4 541 two, 466 three); model level L* = 2 (e.g.
`ol` reads `a` or `db`). Windows: w = 4 unique 12 %, median 4 decodings
(max 24); w = 6 unique 3 %, median 8 (max 96); true plaintext present 100 %.
So the token-level ciphertext is *less* ambiguous than the character-level
reading but still not super-unic.

### E3 - ZL

**E3a, inventory feasibility (pre-registered).** ZL has G = 25 EVA letter
types. A disjoint homophonic model with P plaintext letters and H homophones
each is L = 1-super-unic only if P*H <= G:

| case | P | H | P*H | feasible | observed |
|---|---|---|---|---|---|
| P23_H1 | 23 | 1 | 23 | yes | no witness <= 6 |
| P23_H2 | 23 | 2 | 46 | no | L* = 1 |
| P26_H1 | 26 | 1 | 26 | no | L* = 1 |

All three match the prediction. Consequence: over the ZL EVA inventory, any
homophonic model with 2+ homophones per letter, or with a 26-letter plaintext
alphabet, is necessarily ambiguous at plaintext length 1 - super-unicity is
impossible for it, independently of any decipherment attempt.

**E3b, ZL words under the Naibbe family (pre-registered gate).** 200 distinct
word types (first appearance, length <= 8): coverage **83 %** (>= 50 % gate,
so the test is meaningful). Among segmentable types: ambiguous fraction
**57.8 %**, median **2** decodings, max 9. The pre-registered predictions
(>= 90 % ambiguous, median >= 10) are **not confirmed**: ZL words are more
constrained under the Naibbe family than expected, though most still admit
several plaintexts (e.g. `ykal` -> `in`/`oin`, `or` -> `a`/`dc`).

## Summary of pre-registered outcomes

| id | prediction | outcome |
|---|---|---|
| E1 | 6/6 calibration cases | 5/6 (C2 hand error, documented; post-hoc C2b verified) |
| E2a | Naibbe model L* = 2 | confirmed |
| E2b | >= 90 % unique at w = 6 | refuted (0 %) |
| E3a | feasibility rules | confirmed (3/3) |
| E3b | >= 90 % ambiguous, median >= 10 | refuted (57.8 %, median 2) |

## Resume (francais)

**Question.** Etant donne un modele de chiffrement, un texte chiffre est-il
decodable de facon unique pour tous les clairs de longueur bornee
(critere de super-unicite / transducteur) ? **Source.** PR #8 du depot
`alxbouchard/voynich-research`, qui resume `exp15` (transducteur
super-unicite GPU ; 12/18 regimes plantes, 0 candidat valide sur ZL/IT).
**Donnees.** Ciphertext Naibbe et tables de wave1 (11 554 jetons), ZL3b-n.txt
(41 553 mots, 25 lettres EVA). **Methode.** Produit du transducteur avec
lui-meme synchronise sur la sortie ; aucun modele de langue ; seuils et cas de
calibration pre-enregistres. **Resultats.** Calibration : 5/6 cas
pre-enregistres conformes (C2 etait une erreur d'analyse de ma part, documentee ;
un cas retardataire post-hoc verifie a L* = 3). Naibbe : L* = 2 au niveau du
modele (predit), et 0 % de fenetres a decodage unique au niveau des caracteres
(medianne 106-200 clairs, verite toujours presente) ; au niveau des jetons,
43,3 % des jetons sont ambigus et seulement 3-12 % des fenetres sont uniques.
ZL : sur 25 glyphes, tout modele homophonique avec 2 homophones par lettre (ou
26 lettres) est ambigu des la longueur 1 ; 200 types de mots ZL sont
segmentables a 83 % sous la famille Naibbe, avec 57,8 % d'ambiguite (medianne 2
clairs) - moins que predit. **Limites.** Longueur bornee (jamais de preuve
globale), plafonds de recherche, pas de modele de langue, tables Naibbe faites
confiance. **Prochain test.** Ajouter un filtre n-grammes de langue aux clairs
admissibles pour rejoindre la frontiere de super-unicite d'`exp15`, et refaire
le test sur IT/GC.

======================================================
FILE: wave12/q17-optional-substitution/REPORT.md
# Q17 - Optional substitution: can the space identify the right counterpart?
## Results

Code: `src/q17lib.py`, `src/run_experiment.py`; numbers in `data/results_ZL.json`
and `data/results_IT.json`, tables in `data/summary.md`. Each corpus run takes
about 10 minutes.

### 1. Family composition under and after the ink above (descriptive)

Odds ratio (clear vs covered) of each member, with a page-level bootstrap interval
(2000 resamples of pages; `data/member_odds.json`):

| member | ZL OR [95%] | IT OR [95%] |
|---|---:|---:|
| `k` | 0.599 [0.490, 0.745] | 0.604 [0.498, 0.734] |
| `t` | 1.100 [0.880, 1.355] | 1.056 [0.853, 1.298] |
| `p` | 1.440 [1.178, 1.732] | 1.469 [1.225, 1.770] |
| `f` | 1.679 [1.218, 2.345] | 1.793 [1.329, 2.478] |

The `p+f` share of the family rises from 27.5% (covered) to 37.6% (clear) in ZL and
from 26.5% to 37.2% in IT. This reproduces the direction of study 146 on the whole
corpus in both transcriptions: one-legged gallows gain where the line above has
ended, `k` loses, `t` is flat.

### 2. Pair identification on the manuscript (pre-registered)

Held-out gain in nats; `+` means the first member gains, `-` that it loses.

| pair | ZL | IT |
|---|---:|---:|
| `k f` | **14.705** (-) | **14.670** (-) |
| `k p` | 13.057 (-) | 13.462 (-) |
| `k t` | 5.695 (-) | 5.000 (-) |
| `p f` | 1.436 (+) | 0.264 (+) |
| `t p` | 0.730 (-) | 1.219 (-) |
| `t f` | -0.501 (-) | 0.602 (-) |

Decision at margin 4.6: **`f` gains from `k`** in both corpora (dLL 14.705 ZL,
14.670 IT; the second-best pair is `p` from `k` at 13.1/13.5). Controls:

| control | ZL | IT |
|---|---|---|
| C2 permutation of the blank within page (999) | 0 at least as high, **p = 0.001** | 0 at least as high, **p = 0.001** |
| C1 placebo (line two above), same sites | 4.03, abstains (true space 14.65) | 0.39, abstains (true space 14.62) |
| C4 hand-3 pages only | n=263, `k f`, `f` gains, 13.342 | n=270, `k f`, `f` gains, 15.688 |
| C6 token-level clear instead of character-level | n=494, `k f`, 17.282 | n=524, `k f`, 16.652 |
| C5 margin sensitivity 2/3/5/8 | chooses at all | chooses at all |
| C3 cross-corpus agreement | same pair and gainer in ZL and IT | |

The permutation control keeps the signs fixed and only redistributes the actual
line ends within each page, so it also covers the possibility that gallows simply
prefer certain positions in the line. The placebo shows that the blank two lines
above does not carry the effect.

### 3. Known witnesses (simulations, 1000 per scenario)

All **12 directed substitution scenarios** (each member gains from each other,
odds 9) were identified **1000/1000** times, with 0 wrong and 0 abstentions, in
both ZL and IT: all 12 gates pass (>= 800 correct, <= 20 wrong). The null gives
1000/1000 abstentions in ZL and 998 abstentions + 2 wrong in IT (gate: <= 20 wrong,
passes). The family-wide gain control (all shares x4, composition unchanged) gives
1000/1000 abstentions in both. The descriptive grid at odds ratios **2, 3 and 5**
also identifies all 12 directed pairs 300/300 times in both corpora: at this
sample size the method is far more sensitive than the 9x effect used for the gate.

The **two-gainer** descriptive scenario (`p` gains from `k` and `f` gains from `t`)
is never identified as such - the single-pair model always names one pair
(ZL: `p>k` 990, `p>t` 10; IT: 992 / 8). This is a genuine limitation of the
single-pair assumption, and it matters for the manuscript, where both `p` and `f`
appear to gain.

### 4. The pre-registered label-permutation control fails - and is invalid

`S16` (family labels permuted within each bucket) chose a pair in **200/200**
replicates in both corpora, against the gate of at most 20/1000 wrong. This is a
failure of the *control*, not of the method: permuting labels within each bucket
preserves each bucket's member totals exactly, and section 1's mathematical note
says the score is a function of exactly those aggregates. The diagnostic
(`src/diag_s16.py`) confirms it: the permuted score is **identical** to the real one
(14.705, pair `k f`, beta -313.72, in every replicate). The control cannot fail to
choose; it was mis-specified in the pre-registration. A corrected null that
permutes the clear/covered assignment within each line (keeping each line's clear

======================================================
FILE: wave12/q22-repeated-dose/REPORT.md
# Q22 · A dose repeated several times in one preparation
## 4. Results

### 4.1 Primary endpoints (ZL, exact tokens, k ≥ 3, B = 2000)

| Endpoint | T | units | p (one-sided) | null mean ± sd | Bonferroni q98.33 |
|---|---:|---:|---:|---:|---:|
| E1 whole token | **+0.00375** | 69 | **0.2324** | +0.00013 ± 0.00471 | +0.01021 |
| E2 final char | **+0.02323** | 69 | **0.0015** | +0.00007 ± 0.00655 | +0.01379 |
| E3 final bigram | **+0.04100** | 69 | **0.0005** | +0.00017 ± 0.00996 | +0.02079 |

E2 and E3 pass Bonferroni; **E1, the endpoint named by the decision rule, does
not** (p = 0.2324).

### 4.2 Replication and third transcription

| Edition | E1 T (p) | E2 T (p) | E3 T (p) |
|---|---|---|---|
| ZL | +0.00375 (0.2324) | +0.02323 (0.0015) | +0.04100 (0.0005) |
| IT | +0.01019 (0.0130) | +0.02073 (0.0010) | +0.04227 (0.0005) |
| GC | −0.00757 (0.8941) | +0.03675 (0.0005) | +0.08078 (0.0005) |

The character-level asymmetry (E2/E3) replicates in both other editions; E1
does not (IT positive uncorrected, GC negative).

### 4.3 Secondary endpoints on ZL

| Variant | E1 T (p) | E2 T (p) | E3 T (p) |
|---|---|---|---|
| k ≥ 5 (22 units) | +0.00823 (0.1548) | +0.01303 (0.0040) | +0.03061 (0.0010) |
| stem units (70) | +0.00134 (0.4056) | +0.02599 (0.0020) | +0.05059 (0.0010) |
| commas split (69) | +0.01084 (0.0200) | +0.01826 (0.0080) | +0.04781 (0.0010) |

All variants agree: no whole-token effect, a positive character-level effect.

### 4.4 Section contrast (ZL, B = 500, descriptive)

| Section | E1 T (p) | E2 T (p) | E3 T (p) |
|---|---|---|---|
| herbal (236 prep.) | −0.00495 (0.8363) | +0.01748 (0.0399) | +0.01249 (0.1557) |
| balneological (90) | +0.01255 (0.0339) | +0.01819 (0.0080) | +0.04504 (0.0020) |
| zodiac (71) | −0.00759 (0.8663) | +0.02061 (0.1018) | +0.03588 (0.0499) |
| pharma (285) | +0.00375 (0.2324) | +0.02323 (0.0015) | +0.04100 (0.0005) |

The E3 asymmetry in the pharmaceutical section (+0.041) is indistinguishable
from the balneological one (+0.045): the character-level effect is **not
specific to preparations**.

### 4.5 Positional profile of repeated units (S6, ZL pharma, 226 instances)

Under a uniform placement of k occurrences among n positions, the expected
counts are: first occurrence at the preparation's first position 12.6
(observed **2**), last occurrence at the last position 12.6 (observed **9**).
Repeated units avoid the opening strongly and the closing mildly; they are
interior vocabulary, not opening formulae.

### 4.6 Power and negative control (100 trials per arm, E1)

| Arm | Detected / 100 | mean T |
|---|---:|---:|
| A strong q=3 | **100** | +0.20329 |
| B weak 30 %, q=3 | **100** | +0.05495 |
| C diluted q=6 | **100** | +0.19492 |
| D null implant | **2** | −0.00235 |

The power requirement (≥ 80/100 in arm A) is met with 100/100; the implant
family is detected even at 30 % of occurrences. The null-implant false-positive
rate (2/100) is at the nominal level (1.67 expected at the threshold).


======================================================
FILE: wave12/q65-palaeography/REPORT.md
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

======================================================
FILE: wave13/q13-contact-indices/REPORT.md
# Q13 - Contact indices between leaves: can known marks be recovered first?
## 5. Results

### P1: the documented mark is not recovered - negative
- S1a **failed**: 33v-40r ranks **6 of 49** (colour-mask score 0.6084). Above it: 36v-37r 0.6927 (a conjugate fold pair), 39v-34r 0.6585, 33v-34r 0.6495 (these two are facing pages in the present binding), 33v-39r 0.6461, 38v-39r 0.6097.
- S1b **failed**: 33v-40r ranks **41 of 49** with the blue mask. The blue mask is degenerate: the top five scores are all >= 0.948, so it carries almost no contrast.
- S1c **failed**: 200 circular shifts of 40r reach or exceed the true score in **6.0%** of draws (pre-registered limit 5%); null mean 0.5146, q95 = 0.6084 = the true score exactly.

Post-hoc diagnostic (**not** pre-registered, cannot change the verdict): restricting to the top 1050 px that the Codex documents, 33v-40r ranks **49 of 49** (score 0.4703). The failure is not caused by dilution over the rest of the page.

Honest reading: a naive colour-mask correlator is not a valid recovery procedure for K1. It does score some *other* fold pairs first, which shows colour similarity alone tracks paint amounts and themes rather than transfer geometry. No claim is made that the Codex's documented continuation is wrong - only that this automatic procedure does not recover it.

### P2: not runnable
The positive-control set for class B is empty in the published record. This is the central finding of the wave: Q13 cannot yet be answered yes, because no known class-B contact mark has both coordinates and a pre-reordering date.

### P3: how good must recovery be?
Probability of the unique correct order (strict; ties count as failure) for selected cells:

| q \ p | 0 | 0.01 | 0.05 | 0.1 |
|---|---:|---:|---:|---:|
| 0.5 | 0.122 | 0.119 | 0.055 | 0.050 |
| 0.7 | 0.240 | 0.340 | 0.287 | 0.225 |
| 0.8 | 0.512 | 0.503 | 0.441 | 0.314 |
| 0.9 | 0.654 | 0.646 | 0.595 | 0.532 |
| 1.0 | 1.000 | 0.987 | 0.912 | 0.761 |

Smallest q reaching 95% at p = 0.01 is **q = 1.0**. Full-order recovery is hard because misses leave structural ties: with k of 4 contacts, (5-k)! orders stay tied.

For the pairwise decision that the eight contacts actually pose (Table 14 vs 15):

| q \ p | 0.01 | 0.05 | 0.1 |
|---|---:|---:|---:|
| 0.2 | 0.015 | 0.096 | 0.185 |
| 0.5 | 0.003 | 0.014 | 0.053 |
| 0.7 | 0.000 | 0.003 | 0.009 |
| 0.9 | 0.000 | 0.000 | 0.001 |

Wrong choice probability between Table 14 and 15. So distinguishing the two published tables needs roughly q >= 0.5 with p <= 0.05, and q >= 0.9 with p <= 0.1. False positives dominate: at q = 1, p = 0.1 the unique-order rate is still 0.761.


======================================================
FILE: wave13/q14-stacking-marks/REPORT.md
# Q14 - Stacking marks - REPORT
## Resume (francais)

Question : les marques au bord renseignent-elles sur l'empilement au moment de la
numérotation, et un dessin qui traverse le pli du parchemin peut-il indiquer des pages
travaillees cote a cote ? Source : etude 149 du depot Codex, docs/PISTES.md.
Donnees : collation de Layfield & Davis 2026, manifeste IIIF de Yale, transcriptions
ZL/IT/GC, tables numeriques de l'etude 149.
Methode : modele combinatoire des contacts de pages dans un cahier (familles "livre" et
"tas"), catalogue des plis avec tests de symetrie (lignes, longueur moyenne) pre-enregistres,
audit numerique de l'etude 149.
Resultats : aucune disposition en livre ne produit le contact 24v-23v ; un empilement en
tas le produit dans 1/8 des cas (exactement autant pour 8v-7v, mesure a 10 px et rejete) ;
les cinq traversements de pli cites par l'article sont tous du meme cote (F1, interieur vers
le haut ; p binomial = 0,0625) ; aucune evidence de symetrie textuelle a travers les plis
(p >= 0,16 ; seuil de taille d'effet non atteint) ; les nombres publies de l'etude 149 se
reproduisent exactement, mais la marge sur le seuil est faible (3,61 px pour un seuil de 6,
leurre a 7,62 px).
Limites : pas de jugement visuel sur les images ; points manuels d'un seul lecteur IA.
Prochain test : l'inspection d'image decrite a la section 6 (tranches de bord des paires
candidates, avec temoins non conjoints).


======================================================
FILE: wave13/q15-quire-strokes/REPORT.md
# Q15 - Small strokes under quire marks 1 and 3: a separate geometric control
## Resume (francais)

**Question.** Les petits traits vus sous les marques des cahiers 1 et 3 appartiennent-ils a la page qui porte la marque, ou a une feuille visible en dessous ? **Source.** Etude 148 du depot alxbouchard/voynich-research (PISTES.md, apres l'etude 148). **Donnees.** Sept vues IIIF natives de Yale (MS 408) : d02/d03 (marque 1), d07/d08 (marque 3), d05/d06 (controle positif connu), d04. **Methode.** Reimplementation de l'enregistrement par transformation de similitude de l'etude 148 (hautes frequences, correlation de Pearson, fenetre d'ajustement puis fenetre de controle conservee), avec pre-enregistrement et controles. **Resultats.** La methode reproduit le controle publie (0,954 contre 0,962). Pour la marque 3, la correspondance geometrique est etablie (ajustement 0,992, controle 0,929, decalages <= -0,015) : le point et le trait sont partages par les vues f23v et f24v. Pour la marque 1, le resultat est partiel (ajustement 0,841 < 0,90 ; controle 0,935) ; une recherche exploratoire retrouve les deux traits avec 0,97 et 0,96 sous une translation coherente. Le controle negatif echoue (controle -0,08). Aucune repetition de type reclame n'apparait dans les transcriptions. **Limites.** Inspection non visuelle ; la couche physique exacte reste ambigue. **Prochain test.** Photos en lumiere rasante avec feuilles soulevees une a une.

## 5. Results

### 5.1 Quire mark 3 (d07 -> d08) - supported

Pre-registered windows from the Otsu rule: fit (154,76,177,111) = the stroke,
check (107,80,128,100) = the dot.

- Transform: dx = -8.84, dy = 90.73, k = 0.0014, t = 0.0170.
- fit = 0.992, check = 0.929; shift controls: -0.227, -0.221, -0.080, -0.014.
- Secondary run with the percentile rule: fit 0.993, check 0.924; same transform
  (dx -8.83, dy 90.73, k 0.0006, t 0.0172).
- All pre-registered criteria pass. Both features of d07 are found in d08 under one
  transform. The predicted regions contain real ink in d08: a 54-px component at
  x 103-112, y 175-183 (dot) and a 113-px component at x 151-163, y 172-195 (stroke).
- In page coordinates the same ink sits about 20 px left and 15 px higher in the d08
  photograph than in the d07 photograph, a plausible change of view geometry.

This is the separate geometric control Q15 asked for: the dot and stroke under mark 3
are shared by two photographs of different pages. They are not demonstrably on the
quire-mark page and cannot be read as part of the mark or as a catchword.

### 5.2 Quire mark 1 (d02 -> d03) - partial

- The Otsu rule selects edge-region components (fit 230,63,263,95; check 219,80,230,101
  after the pre-registered disjointness clipping), not the strokes.
- Transform: dx = -11.51, dy = 146.66, k = 0.0074, t = -0.0133.
  fit = 0.841 (below the 0.90 bar), check = 0.935; shift controls: 0.135, 0.001,
  0.058, -0.153.
- Secondary percentile rule: underdetermined. The lower stroke touches the crop
  boundary, so only one non-border component remains.
- Exploratory single-feature matches (not a validated transform, because with one
  feature the transform is underdetermined): the upper stroke box (120,63,144,111)
  matches in d03 with NCC 0.974 (scale 1.05) and 0.963 (scale 1.00), centre (121,234);
  the lower blob (122,117,159,142) matches with 0.964 (scale 1.05) and 0.954
  (scale 1.00), centre (123,271). The implied translations, (-11,147) and (-17.5,141.5),
  differ by 6.5 px in x and 5.5 px in y, so they are only approximately one transform.
  The d03 ink at the stroke prediction is a pair of components, 48 px at x 118-126,
  y 217-233 and 39 px at x 116-122, y 234-252.

Verdict: one rule is partial, the other underdetermined; the exploratory matches are
consistent with the same cross-view sharing as mark 3 but do not meet the
pre-registered bar.

### 5.3 Text-only check

A catchword repeats the first word(s) of the next page at the foot of the previous one.
In ZL3b, the last words of f8v (`... chear daiin`) have no 1-, 2- or 3-word match with
the first words of f9r (`tydlo choly cthor ...`), and the last words of f24v
(`... otchol odaiim`) have no match with the first words of f25r
(`fcholdy soshy daiin ...`). Nothing in the text supports reading these strokes as
catchwords.


======================================================
FILE: wave13/q16-reclame-pair/REPORT.md
# Q16 - The reclame pair: can a repetition imposed by the book's manufacture be found?
## 4. Results

### 4.1 T1/T2 - quire seams (pre-registered)

All 14 true transitions, in all three transcriptions, give **m = 0 and m1 = 1**:

- ZL: the 292 control pairs give m = 0 in 292/292 cases (max 0), m1 = 1 in 292/292 (max 1).
- IT: identical (292/292 at m = 0; 292/292 at m1 = 1).
- GC: identical.
- Global statistic: S = 0, permutation p = 1.0 (10,000 random 14-subsets of the control m values all sum to 0).

No transition reaches the pre-registered threshold: no reclame pair at any seam. Even a **one-word** reclame is excluded at the exact seam: the last token of quire N never equals the first token of quire N+1 in any of the three transcriptions.

For context, the last tokens of the quires are e.g. `...dain chear daiin` (f8v), `...sokar oaorar` (f16v), `...qoor cheol` (f102v1); the next quires start e.g. `tydlo choly cthor...` (f9r), `fshody daram ydar...` (f17r), `pchedal shdy ytechypchy...` (f103r).

### 4.2 T3 - page-level catchwords (pre-registered)

| Transcription | Consecutive page pairs | Control pairs | Control m = 0 / 1 | Consecutive pairs with m ≥ 1 |
|---|---|---|---|---|
| ZL | 223 | 49,729 | 49,722 / 7 | **0** |
| IT | 223 | 49,729 | 49,727 / 2 | **0** |
| GC | 223 | 49,729 | 49,725 / 4 | **0** |

Across all 50,850 ordered ZL page pairs, only 7 have the last token of one equal to the first token of another, and none of them is a consecutive pair. No page-level catchword repetition exists in the transcribed text.

### 4.3 T4 - long repeated passages (pre-registered catalog)

- ZL: **6** maximal non-overlapping exact repeat pairs ≥ 8 tokens; longest **L = 15**; histogram 8-9: 5, 13-19: 1. All six are on the same line, f57v.2, at distances 17/34/51 tokens.
- IT: **4** pairs, longest L = 12; histogram 8-9: 2, 10-12: 2. All on f57v.2.
- Shuffle null (200 within-line shuffles): maximum repeat length 0 in every shuffle (p95 = 0, median 0); count of repeats ≥ 8 = 0 (p95 = 0).
- Reclame-configuration hits (one occurrence within the last 10 tokens of a quire, the other within the first 10 of the next): **0**.
- No repeat crosses a page boundary at all - hence no bifolium duplication, no duplicated page, no cross-quire duplicated passage.

f57v.2 is not running text: it is the "key-like" sequence line (`$Q=H`, "has 'key-like' sequences" in the ZL header), with single-character tokens and a period of 17. It is a deliberate periodic inscription, not two independent writings of a passage, and it is on one line of one page, so it cannot serve as a reclame-type pair.

### 4.4 Exploratory - how unique is the text? (n-gram sharing across pages)

| n | ZL shared across pages (max pages) | IT | GC |
|---|---|---|---|
| 2 | 2,694 (max 46) | - | - |
| 3 | 170 (max 5) | 135 | 153 |
| 4 | **1** (max 2) | 2 | 3 |
| 5 | **0** | **0** | **0** |

No 5-token sequence is repeated on two different pages anywhere in the manuscript, in any transcription. The single shared 4-gram in ZL is on f75v/f84r - both pages of quire 13, not a boundary. Consequence: a reclame of ≥ 5 words is impossible by construction, and a reclame of 3-4 words would have to be one of the very few globally shared short n-grams.

At the 14 quire transitions, the number of 3-grams shared between the two quires is 0-5 (5 at 13→14, itself a foldout junction; 2 at 3→4, 14→15, 19→20; 1 at 1→2, 2→3, 4→5, 7→8; 0 elsewhere); no shared 3-gram ever involves the actual seam pages (the last page of N and the first page of N+1).

Seam-page longest common substring (exploratory): maximum **2 tokens** over the 14 seams (1-2 tokens everywhere) - i.e. nothing beyond ordinary short vocabulary overlap.

### 4.5 Image spot check (exploratory)

I inspected the bottom 900 px (at 1500 px width) of four seam pages at IIIF (f8v 1006091, f16v 1006105, f66v 1006193, f102v1 1006253; files in `data/images/`): the text block ends and the lower margin is blank apart from faint stains and hairlines. No isolated word or short inscription in manuscript script is visible below the text. This is consistent with the S148 visual study; at this resolution and in visible light, erased or faded marks cannot be excluded.


======================================================
FILE: wave13/q19-abstention-f115r/REPORT.md
# Q19 - Abstention on f115r and the two Davis sign expansions

======================================================
FILE: wave13/q23-fragment-table/REPORT.md
# Q23 - Fragment table: what would restore a plaintext?
## 5. Results

### 5.1 The recipe is a ~3-bit channel for a ~10.8-bit word

| Channel | H(C) bits/word (Latin) | Recovery, open vocab | Recovery, seen types |
|---|---:|---:|---:|
| `phi1` (recipe call) | 2.98 | 10.4% | 19.4% |
| `phi1+phi2` | 6.46 | 26.9% | 50.0% |
| `phi1+phi2+phi3` | 8.89 | 39.0% | 72.6% |
| `phi1+phi2+phi3+phi4` | 10.15 | 48.2% | 89.7% |
| `phi0` (full word) | 10.77 | 53.7% | 100% |
| `phirand` | 3.32 | 3.8% | 7.1% |

Empirical word entropy of the Latin control: H(W) = 10.77 bits. The recipe's call keeps H(C) = 2.98 bits, so the residual uncertainty is **H(W|C) = 7.79 bits per word**. On Voynich, H(W) = 10.41 and H(C) = 1.98, residual **8.43 bits per word**. These are plug-in estimates of empirical entropies (see limitations).

The oracle previous-word context does **not** improve recovery at this data size: 9.9% vs 10.4% (open), 18.5% vs 19.4% (seen). The most frequent Latin word alone reaches 3.92%, so the random control (3.8%) is at the chance baseline.

### 5.2 On the Voynich the call is even weaker than on Latin

- H(phi1) = **1.98 bits** on Voynich vs 2.98 on Latin (phi1y: 2.11 vs 3.01).
- Token-weighted mean competing types: **2,644** on Voynich vs 582 on Latin; 100% of tokens sit in a class with >= 2 types in both corpora.
- The top call ('o', no final s) covers **18,974 tokens (48.7%)** with 4,069 distinct types; the top five calls cover 97.7% of tokens.
- Prose-only sensitivity: H = 1.98 bits, 2,443 mean types per token - identical conclusion.

So the manuscript is not an easier case than the control: the recipe retains fewer bits and leaves more competitors.

### 5.3 Segmentation is not the bottleneck for the Codex table

The 10-model table of the protocol is **uniquely decipherable** (Sardinas-Patterson returns true). On 600 generated lines (300 at 10 calls, 300 at 14 calls):

- fraction of lines with >= 2 parsings: **0.0**;
- median and maximum parsings: **1**;
- number of distinct call sequences among parsings: **1** (50 small lines checked exactly).

The prefix-free relabelling control behaves the same (0 ambiguous lines). The pre-registered expectation of >= 25% ambiguous lines was **wrong**: with this table, a reader who knows the table recovers the model sequence exactly. The whole loss is therefore in C, not in the segmentation.

### 5.4 A lexicon or a simple language model does not restore the text

Aligned-prefix crib experiment on Latin (exploratory): the first K words are revealed, the rest is predicted from the call plus the crib.

| Crib words K | Lexicon only | Aligned bigram, oracle context |
|---:|---:|---:|
| 100 | 7.6% | 7.4% |
| 500 | 9.2% | 8.9% |
| 1,000 | 9.6% | 9.2% |
| 2,000 | 9.7% | 9.6% |
| 4,000 | 10.4% | 10.4% |
| 6,000 | 10.4% | 10.6% |

Even after seeing two thirds of the text, a lexicon and a bigram recover barely 10% of the remaining words: knowing more words also adds more competitors to each call. This is a lower bound on what a better language model could do, not a proof that no aligned parallel text helps.

## 6. Pre-registered outcomes

| ID | Statement | Outcome |
|---|---|---|
| H1 | Latin recovery from `phi1` <= 20% | **Supported**: 10.4% open, 19.4% seen |
| H2 | Context keeps recovery <= 50% | **Supported**: 9.9% / 18.5% |
| H3 | >= 25% of lines ambiguous with the Codex table; 0 with a prefix-free table; call recovery unchanged | **First clause refuted** (0%), other two supported; the table is uniquely decipherable |
| H4 | Voynich mean class size >= Latin | **Supported**: 2,644 >= 582 |
| H5 | `phi1+phi2` leaves >= 50% tokens multi-type and recovery <= 60% | **Supported**: 94.8% multi-type, 26.9% recovery (mean 63.7 competing types per token) |

Controls: `phi0` gives 100% on seen types (the literal 100% over all tokens is refuted: 53.7%, because 46.7% of held-out tokens are unseen types - an OOV effect, not a channel effect). `phirand` gives 3.8% against a 3.92% most-frequent baseline (within 1 point), and no context gain over the previous-word-only model (3.3% vs 3.9%). A shuffled-word control leaves unigram recovery unchanged (10.9%) and gives no context gain either (8.9% vs 10.9%).


======================================================
FILE: wave14/q05-ring-order/REPORT.md
# Q05 - Ring order: can a new rule discriminate on independent information and reject decoys built with the same connections?
## 4. Results

### 4.1 Replication of S159 (R0)

| Variant | Wins / 41 | S159 published |
|---|---:|---:|
| ZL joined | 32 | 32 |
| ZL split | 38 | 38 |
| IT joined | 36 | 36 |
| IT split | 36 | 36 |

Exact match, including zero ties. R0 also gives **1000/1000** on the fabricated suite, as published, and is **exactly invariant on 3280/3280** pair-preserving decoys (41 rings x 20 decoys x 4 variants; score identical to the last bit, asserted in the code).

### 4.2 The new rules on the 41 rings

| Variant | R1 wins | R2 wins | R3 wins |
|---|---:|---:|---:|
| ZL joined | 36 (p=3.9e-7) | 27 (p=0.030) | 26 (p=0.059) |
| ZL split | 37 (p=5.1e-8) | 33 (p=5.6e-5) | 23 (p=0.27) |
| IT joined | 31 (p=7.3e-4) | 33 (p=5.6e-5) | 24 (p=0.17) |
| IT split | 31 (p=7.3e-4) | 33 (p=5.6e-5) | 24 (p=0.17) |

R1 clears the 28/41 threshold in all four variants; R2 fails only in ZL joined (27); R3 never clears it. Verdict agreement with R0 is 35, 36, 28 and 28 rings respectively for ZL joined, ZL split, IT joined, IT split: R1 largely reproduces the old rule rather than adding an independent vote. Cross-edition agreement (ZL joined against IT joined) is 35/41 for R0, 32 for R1, 31 for R2 and 25 for R3.

### 4.3 Controls

| Rule | Positive std | Positive hand 4 | D1 fabricated (correct/ties/reverse, ZL joined) | D2 mean invariant | D2 mean above | D3 shuffle rate |
|---|---:|---:|---|---:|---:|---:|
| R0 | 320/362 | 7/9 | 1000/0/0 | 1.000 | 0.500 | 0.494 |
| R1 | 317/362 | 8/9 | 341/40/619 | 0.043 | 0.417 | 0.501 |
| R2 | 302/362 | 8/9 | 1000/0/0 | 0.111 | 0.513 | 0.500 |
| R3 | 196/362 | 5/9 | 0/1000/0 | 0.028 | 0.477 | 0.496 |

(The other variants are in `data/derived/results.json`; positive controls and shuffle rates are stable across them. D1 for R1 is 341, 347, 314 and 314; R2 is 1000 in all four; R3 is 1000 ties in all four.)

### 4.4 Verdict against the pre-registered criteria

| Rule | P1 discrimination | P2 decoys | P3 positive | Overall |
|---|---|---|---|---|
| R0 | pass | **fail** (D1) | pass | fail (reference) |
| R1 | pass | **fail** (D1) | pass | fail |
| R2 | **fail** (ZL joined) | **fail** (D1) | pass | fail |
| R3 | **fail** | **fail** | **fail** | fail |

**No rule passes.** R1 is the closest: it orients the rings in every variant and passes the positive controls, D2 and D3, but its fabricated-suite count (341/347/314/314) is outside the pre-registered 450-550 band. It does not follow the decoy: it prefers the reverse direction in 599-660 of 1000 cases. That is not evidence of validity either - on message-free material it makes a confident arbitrary choice - and the band was two-sided on purpose. A single pass would in any case have been provisional.

### 4.5 The f70v1.12 exchange (diagnostic, post hoc example)

Groups `okeodal` and `okeolol` (7 letters, same first and last) keep all four neighbour distances under exchange. R0, R2 and R3 are exactly tied (delta = 0) in all four variants. R1 is not tied but prefers the **exchanged** order: delta = original - swapped = -0.054 (ZL joined), -0.067 (ZL split), -0.004 (IT). So the one new rule that discriminates this case discriminates it in the wrong direction.

### 4.6 Arms race (post hoc, not pre-registered)

A decoy built from R1's own boundary 2-gram statistics (real prose words chained by the learned 2-gram transitions, 1000 sequences of 30 words, seed 777001) fools **R1 992/1000** and R0 971/1000. In the same table, the S159 y/q decoy fools R0 1000/1000 and leaves R1 at 341 positive, 619 negative, 40 ties. Each rule is fooled by the decoy built from its own connections.

### 4.7 How much independent information is there?

On held-out prose, a paired comparison of the interpolated signature trigram against its bigram backoff gains **0.183 bits per triple** for ZL joined (8125 triples), 0.180 for ZL split (8999), and 0.177 for IT (9367). So some second-order information exists, but it is modest, and the ring experiments show that neither R1 nor R2 turns it into a validated discriminator. (An earlier unpaired estimate of 1.2-1.4 bits compared sums over different position sets and is superseded by this paired one.)


======================================================
FILE: wave14/q28-anticipation/REPORT.md
# Q28 · Earlier anticipation than final position, and the reading value
## Results

**Reproduction (control i).** 941 strata match every cell of `middle_strata.csv`; all 21 rows of `positions.csv` match; the S135 bound values at k = 1 and k = 2 match `summary.csv` on all three readings (scores, gain, closure, p). An independent traversal (`src/verify_q28.py`: lines read backwards, character-scanner field split) reproduces 667 IT/ZL strata, 1126 common targets and 89 boundary disagreements. Exhaustive control: 461 tables and 1650 exact tails checked; all pass.

**A. Anticipation-depth curve** (`data/window.csv`; S_0 = −53.00 IT, −54.03 ZL, −25.54 same):

| k | closure IT | closure ZL | closure same | p_k IT | p_k ZL | p_k same |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 11.7 % | 28.8 % | 24.4 % | 7.3e−9 | 7.7e−7 | 6.0e−4 |
| 2 | 42.2 % | 74.6 % | 58.0 % | 1.1e−4 | 0.0448 | 0.0369 |
| 3 | 77.5 % | 100 % | 100 % | 0.0765 | 0.897 | 0.727 |
| 4 | 100 % | 100 % | 100 % | 0.842 | 0.99999 | 0.992 |

k50 = 3 / 2 / 2 and k90 = k100 = 4 / 3 / 3 for IT / ZL / same. The window covers 29.5 % (IT), 46.0 % (ZL), 40.0 % (same) of targets at k = 3, and 41.3 / 58.3 / 52.0 % at k = 4; median target distance is 5 / 4 / 4. Decision A: *sufficient* = true on all readings; *not excluded* from k = 2 (ZL, same) and k = 3 (IT); *unbounded in practice* = false (k90 below the median distance).

**B. Localization** (`data/classes.csv`; effect = S_c/W_c in points, Holm p over C1/C2/C3):

| class | IT effect (p_Holm) | ZL effect (p_Holm) | same effect (p_Holm) |
|---|---:|---:|---:|
| C1 = d1 | −25.0 (0.70) | −18.4 (0.10) | −29.6 (0.44) |
| C2 = d2 | −5.8 (0.70) | −11.5 (0.09) | +13.2 (0.98) |
| C3 = d≥3 | **−18.2 (2.3e−10)** | **−17.9 (4.1e−8)** | **−15.1 (4.1e−4)** |

Descriptive fine classes (left-tail p, not Holm-corrected): d3-4 −21.5 / −23.1 / −20.3 (7.6e−4 / 8.0e−5 / 0.015); d5-8 −16.1 / −13.8 / −8.7 (6.0e−5 / 0.0023 / 0.086); d≥9 −15.1 / −11.6 / −14.6 (0.030 / 0.275 / 0.281). Decision B: *refuted as sufficient* on all three readings. The far class cannot be a by-product of edge shortening: shortening at distance < 3 does not alter the C3 table at all (its margins are class-local), and in a global-margins view it would bias C3 *upwards*, not downwards.

**C. Start-distance placebo.** The near-start class is not significant in any reading (−15.2, p_Holm 0.029; −15.5, 0.024; −10.1, 0.20), while the far-from-start class is in IT and ZL. No symmetric positional effect: `positional_placebo` = false.

**D. Edge concentration of short forms** (`data/permutation.csv`). At distance ≤ 2, short `dy` counts are 100 vs 95th percentile 99 in IT (p = 0.039), 182 vs 175 in ZL (p = 0.003), 91 vs 92 in `same` (p = 0.128); at distance 1 no reading exceeds chance (p = 0.27, 0.17, 0.15). Decision D: *present* by the two-of-three rule, but absent on the strict intersection and at distance 1.

**Synthetic controls (iii).** E: mean closure 0.984, mean S_far −0.09. P: mean closure 0.263, mean S_far −50.3 (negative in 100 % of runs). M: 0.484. N: S_0 negative in 46.4 % of runs. All within the coded pass criteria. One deviation must be stated: the pre-registration asked for f(2) = 1.00 in ≥ 95 % of runs in E; because f is capped at 1 and the pre-shortening association is itself random, only 92.1 % of runs reach f ≥ 0.95, and the share at exactly 1.00 is lower. This is a criterion-design miss, not a failure of the bound (E − P = 0.72).


======================================================
FILE: wave14/q29-descender-controls/REPORT.md
# Q29 - Descender controls: independent manual landmarks and orientation
## Results

### 1. The published ink gate is reproduced exactly, and fails on coverage

Recomputing from `photographs.csv`: 34/51 returned, 29 within 8 px, coverage 0.6667, conditional accuracy 0.8529, Spearman 0.7430, MAE 6.671 - identical to the published `ink.json` in every field. The gate requires coverage >= 75 % (i.e. >= 38.25 answers), accuracy >= 80 % and rho >= 0.70: accuracy and rho pass, coverage fails (34 < 38.25).

Orientation variants (none pre-empts the verdict):

| variant | total | returned | coverage | accuracy | rho | passes |
|---|---:|---:|---:|---:|---:|---|
| all labels (published) | 51 | 34 | 66.7 % | 85.3 % | 0.743 | no |
| drop f72r1.9.w1 | 50 | 33 | 66.0 % | 84.8 % | 0.745 | no |
| f72r1.9.w1 estimate invalidated | 51 | 33 | 64.7 % | 84.8 % | 0.745 | no |
| post-hoc "without mismatch" | 50 | 33 | 66.0 % | 84.8 % | 0.745 | no |

The conditional accuracy also hides a selection effect: the program abstains exactly when its votes disagree. Of the 17 abstentions, 10 had fewer than two votes and 7 had a spread > 12 px. Accuracy over all 51 labels is 29/51 = 56.9 %, not 85 %. The returned errors are biased: mean signed error -4.21 px, median -2.0, negative for 27 of 34 labels - the program systematically finds a shorter return than the masks.

### 2. Orientation: one label is flipped, and it does not decide anything

`alignment.csv` compares the group's right edge with the final annotated glyph's right edge: 50 of 51 differences are exactly 0 px, one is 102 px (f72r1.9.w1). Exact equality on 50/51 is also direct evidence that the box given to the program is derived from the reference masks: localization is not independent, only the segmentation inside the window is. The one flipped label is the rotated foldout label; the source report's own reading is that its last sign is at the left, which is exactly the case Q29 anticipates. But since the gate fails on coverage by 4-5 answers in every variant, correcting orientation cannot revive it.

### 3. Sign-flipping after observation is not validation

Context test: 160 pairs in 28 bifolios, 59 right, 5 ties, 96 wrong, score 123/320 = 38.4 % (pre-registered threshold 60 %), whole-neighbour 46.9 % (threshold 55 %), one-sided permutation p in the predicted direction 0.9865 (pairs) and 0.9799 (blocks). The post-hoc reverse direction would look "significant" (approximately 0.0135 and 0.0201; illustrative two-sided 0.027 and 0.040) - but the direction was chosen after seeing the sign, on pairs already used, clustered in 28 bifolios. It is a new hypothesis requiring fresh data, exactly the move Q29 rules out.

Ink test: the measure is signed and has no constant expected sign - 14 of 51 truth spans are negative (range -19 to 65). Choosing each label's sign after seeing its truth would raise the within-8-px count only from 29/34 to 30/34 (mean absolute error 6.67 -> 5.92). The temptation exists but even fully exploited buys almost nothing.

### 4. Study D: the human masks do distinguish aiin from ain

36 `aiin` labels: median span 10.0 (mean 13.86). 15 `ain` labels: median -1.0 (mean 0.007). Mann-Whitney U = 444.5, rank-biserial 0.646, asymptotic two-sided p = 3.2e-4, Monte-Carlo permutation p = 0.0028 (200,000 draws, seed 20261216). On the 34 returned labels only: medians 9.0 vs 1.325, p = 0.0077. Confounds are real: only 4 pages contain both forms and there all 4 have aiin > ain (exact sign p = 0.125); truth correlates weakly with EVA length (Spearman 0.281, p = 0.046); and a long return physically continues over the preceding minims, so the "final n" mask may absorb them. The result is suggestive that the return length carries minim-count information, not conclusive.

### 5. Controls inherited from the source

Synthetic ink control: 500/500 within 8 px, rho 0.9998. Known-language context controls: French 82.5 %, Spanish 90.0 %, Italian 92.2 %; injected-signal corpus passes 100/100, null corpus passes 5/100 - exactly at the pre-registered limit of 5.

### Image data needed (for the future visual pass)

- Full-resolution JPEGs of the 18 (then 51) Yale IIIF images, oids in `data/sample.csv`; the region endpoint `/iiif/2/<oid>/<x,y,w,h>/full/0/default.jpg` was validated here and returns exactly the requested region.
- Crops must include at least 117 px left and 94 px above the group box for Study C to be re-runnable, because the source's search window extends that far (`a = max(x0-5, x1-117)`, `b = max(y0-8, y1-94)`); the prepared crops use 130/105 px margins.
- The volunteer mask archive (`register.json.gz`, `traced.json.gz`, Allen glyph map) to score truth, kept sealed from the annotators.
- Two independent annotators (or more), an annotation tool with the 10-px grid, and a recorded orientation decision per label before any landmark is compared.


======================================================
FILE: wave14/q32/REPORT.md
# Q32 - A true absence control and an independent boundary annotation for EVA-free glyph spotting (study S131)
## Results

### A. The Omniglot control replicates: no absence behaviour

| condition | shape rule | geometry rule |
|---|---|---|
| unique (no duplicate on the page) | 20/20 propose a pair, outcome "different" (all false) | 20/20 propose a pair, outcome "different" (all false) |
| new_trace | 19 exact, 1 different | 2 exact, 18 different |
| same_trace | 20 exact | 18 exact, 2 unmatched |

This matches the RAPPORT text ("les deux règles proposent une paire sur les 20 pages" when every group is unique). The detector has no abstention: on duplicate-free pages it always returns a top pair, and the pair is always wrong. A page-level absence decision is a separate, unvalidated problem (as METHODS itself states).

### B. On the real manuscript, the 50 "absence" views are not absence controls

Of 179 transfer views, 129 have at least one reference pair and 50 have none (matching reference_possible = 129; 538 reference pairs in total). First-proposal outcomes on the 50 no-reference-pair views:

| outcome | shape rule (pair) | geometry rule |
|---|---:|---:|
| exact | 0 | 0 |
| different | 7 | 5 |
| uncertain_or_short | 8 | 9 |
| location | 0 | 1 |
| unmapped | 35 | 35 |

So 35/50 proposals cannot be adjudicated at all, and of the 15 adjudicable ones 7 are confirmed false (47%). The full outcome table over 179 views is exact 24, different 37, uncertain_or_short 22, location 2, unmapped 94 - identical to the published table.

Detector confidence does not separate absence from presence: AUC = 0.698 for score and 0.673 for similarity (pre-registered bands: weak, < 0.70). Among adjudicated proposals the shape score separates exact from different only moderately: AUC = 0.740 (score) and 0.735 (similarity), n = 24 vs 37.

### C. Duplicates are ubiquitous: a "duplicate-free" reference view barely exists

Over the 171 matched views:

| measure | count |
|---|---:|
| >= 1 exact page-level pair in both ZL and IT | 168 |
| >= 1 near page-level pair in both ZL and IT | 170 |
| >= 1 exact line-level pair in both ZL and IT | 148 |
| reference_possible (map-based) | 129 |

The map-based reference declares a possible pair on 129 views, but plain token identity in both editions finds duplicates on 168 of 171. Cross-tabulation with the reference strata:

| reference stratum | matched views | exact pair (page) | near pair (page) | exact pair (line) | pure of any duplicate |
|---|---:|---:|---:|---:|---:|
| reference_pairs = 0 | 46 | 43 | 45 | 23 | 1 |
| reference_pairs >= 1 | 125 | 125 | 125 | 125 | 0 |

Only **one** view in the whole transfer set (f65r) has no exact and no near duplicate at page level in either ZL or IT - and its detector proposal is unmapped, so it cannot be adjudicated either. The reference's "absence" stratum is 43/46 (93%) contaminated by exact duplicates and 45/46 (98%) by near duplicates: it measures the incompleteness of the map and the strictness of the reference rule, not the absence of repeated shapes.

### D. ZL and IT do not agree on word boundaries

- 3,589 paired locus lines have >= 2 tokens in both editions; 2,226 (62.0%) have exactly the same concatenated character stream.
- Of those 2,226, **601 (27.0%) place word boundaries differently** (pre-registered threshold: 5%). Mean Jaccard distance of boundary sets: 0.044.
- Direction: 493 net merges (two ZL words = one IT word) vs 219 splits; 420 lines contain a merge, 202 a split. On these lines ZL has 17,937 tokens vs IT 17,663.
- GC (v101, different alphabet) has 4.6% more tokens than ZL on 3,932 shared lines (32,133 vs 30,718); mean tokens per line: ZL 7.25, IT 7.27, GC 7.58.

The Allen map used as reference is derived from ZL, so the 27% ZL/IT disagreement is a lower bound on the uncertainty of the "word" boxes that the shape matcher is scored against.

### E. Image data a full execution of Q32 needs

The IIIF service is available (verified: f1r full-size JPEG, HTTP 200, image/jpeg, 2,309,265 bytes; 400 px version 40,754 bytes; dimensions 2972 x 3766 from inventory.csv). A complete execution of Q32 would need:

1. **Absence control (images):** the 179 transfer JPEGs + the pilot f38r/f38v (inventory.csv gives oid, URL, size, sha256), the ink masks/threshold choices of the detector, and a set of views that are duplicate-free **by an a-priori shape-independent criterion** - which, per section C, does not exist in the manuscript: only 1 of 171 matched views (f65r) is transcriptionally duplicate-free. Feasible alternatives: (i) synthetic negatives with realistic parchment texture and dense near-duplicates (the Omniglot control has neither), or (ii) a pre-registered "no-repeat" injection: take real pages and mask/erase all repeated groups, then require abstention.
2. **Independent boundary annotation (images):** manual segmentation of a sample of lines by >= 2 annotators blind to EVA/ZL/IT, with inter-annotator agreement measured; the pinned Allen map (research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/) to compare against; and the same annotation expressed as ink boxes so that the detector's rectangles can be scored against it. The 27% ZL/IT disagreement (section D) and the 94/179 unmapped proposals (section B) show why ZL + IT + map cannot serve as three independent annotations.
3. **Replay:** the study's detector code (recurrence.py, predict131.py, calibrate131.py, ...), the Omniglot strokes_evaluation.zip (sha256 17185a39...070b), and Python/NumPy/OpenCV as in METHODS.


======================================================
FILE: wave14/q48/REPORT.md
# Q48 · Two compatible tables, two lengths for one f68r1 inscription
## 4. Results

### 4.1 The two witness tables are reproduced

Both Codex tables occur in the exhaustive family: table I (19 entries, no `cth`) parses `octhey` as `o·ct·h·e·y` (5), table II (19 entries, `cth` instead of `ct`) as `o·cth·e·y` (4). The two tables differ only by `ct` vs `cth`.

### 4.2 The exhaustive family under M0 (43 groups)

**6 048** minimal tables satisfy M0. Sizes range from 19 to 26 entries (24 tables of size 19, 52 of 20, 28 of 21, 292 of 22, 664 of 23, 544 of 24, 1 028 of 25, 3 416 of 26).

For `octhey` the family produces **six distinct segmentations**, with three different lengths:

| segmentation | tables | length |
|---|---:|---:|
| `o·ct·h·e·y` | 612 | 5 |
| `o·ct·h·ey` | 1 104 | 4 |
| `o·ct·he·y` | 672 | 4 |
| `o·ct·hey` | 536 | 3 |
| `o·cth·e·y` | 1 668 | 4 |
| `o·cth·ey` | 1 456 | 3 |

So the Codex's two tables exhibit only part of the ambiguity: the number of letters is not just 4 or 5, it is **3, 4 or 5**. Among the 24 tables of the smallest size (19), 12 give `o·ct·h·e·y` and 12 give `o·cth·e·y`.

**Every** table contains exactly one of `ct`/`cth`: 2 924 contain `ct`, 3 124 contain `cth`, none both. The choice is a real binary structural fork, not a rare accident.

### 4.3 How much of the sample is determined

Only **11 of the 43 groups** have a single possible segmentation across all tables. The others have 2 to 11 possible segmentations (median 3); the worst is `ofcheor` with 11. Lengths are undetermined for 32 of 43 groups. Examples: `otys` is always 4, `ochory` 5, `darall` 6; `okos` can be 2-4, `todaraiily` 8-10.

### 4.4 Editions and anchors

- ZL alone (64 groups): 1 662 tables, `octhey` lengths **{3, 4, 5}** (4 segmentations), `ct` 824 / `cth` 838; 29 of its 64 groups are uniquely segmented.
- IT alone (69 groups): 1 512 tables, `octhey` lengths **{3, 4, 5}** (6 segmentations), `ct` 728 / `cth` 784; 21 of its 69 groups are uniquely segmented.
- Adding the 4 anchors: 6 048 tables, unchanged, lengths {3, 4, 5}.

Neither edition nor the anchors decide the length; each edition still leaves both `ct` and `cth` possible, in roughly equal numbers.

### 4.5 Other code classes (H2)

- **Suffix-free** (prefix-free after reversal): 29 964 tables, `octhey` lengths **{3, 4, 5}** -> UNCHANGED, 12 of 43 groups uniquely segmented. A structural asymmetry appears: no suffix-free table can contain `ct` (reversed `tc` would have the fixed code `t` as a prefix), so `cth` is present in 16 572 of them and `ct` in none. The segmentations are `oc·the·y`, `o·c·the·y`, `o·cth·e·y`, `o·c·t·he·y`, `o·c·th·e·y`.
- **Bifix** (prefix- and suffix-free): **no table exists** (0 solutions; the intersection of the prefix and suffix families is empty). Sketch of why: in a bifix code containing `o`, any codeword starting with `o` must be `o` itself (prefix), and any codeword ending with `o` must be `o` itself (suffix); every interior `o` of a group is therefore forced to stand alone, and the sample cannot be covered with the fixed codes. This is an exact impossibility for this family, not a failed search.
- **Maximality remark (exploratory):** no table of M0 can be a maximal prefix code: with at most 26 entries and `ch` (length 2) among them, the Kraft sum is at most 25/26 + 1/676 < 1. A saturated code is therefore out of reach in this model by construction.

### 4.6 Held-out `octhey` (H5)

Removing `octhey` from the sample gives 6 136 minimal tables covering the other 42 groups; 5 064 of them can parse `octhey`, with lengths **{3, 4, 5}** (same set). The exact segmentation set differs from the full-sample one: `o·ct·hey` is absent. This is not a contradiction: under the minimal-table convention, removing a word can exclude a table whose code `hey` was used only in that word. My pre-registered monotonicity expectation was wrong on this point; it is reported as such. The length set, the substantive metric, is unchanged.

### 4.7 Without the nine phase-40 codes (H7)

Dropping requirement 3 gives **83 969** minimal tables, and `octhey` then has 13 segmentations with lengths **{3, 4, 5, 6}**. The phase-40 code set therefore reduces the ambiguity but does not remove it.

### 4.8 Output-letter assignment counts (H6)

Table I has 19 entries: 9 fixed codes and 10 new ones, assigned injectively to 10 of the 17 remaining output letters: 17 x 16 x ... x 8 = **70 572 902 400**, reproduced exactly. Across the 6 048 tables this is the **minimum** (the 24 size-19 tables); the median and maximum are **355 687 428 096 000** (size >= 25 tables). The number quoted in the Codex report is thus the most conservative point of a wide range, not a typical count.


======================================================
FILE: wave14/q51/REPORT.md
# Q51 - Spaces: junction-test sensitivity and complete series vs post-hoc stops
## 4. Results

### 4.1 Multiple-stems inventory - exact replication (20/20 checks)

Corpus: 2,334 concordant P0 lines, of which 1,048 herbarium (H) lines.
External lexicon (groups outside all H bifolia): 2,556 types attested at least once,
**792 types on at least two bifolia**, longest such type **9 signs**.

| Quantity | Reproduced | Source |
|---|---:|---:|
| Readable gap windows: triplets / quadruplets | 29 / 8 | 29 / 8 |
| Complete series (whole run, no adjoining break): triplets / quadruplets | 11 / 8 | 11 / 8 |
| Ordinary-space controls: triplets / quadruplets | 2,713 / 1,779 | 2,713 / 1,779 |
| Attested gap windows (>=1 outside bifolium) | 2 | 2 |
| ... f26r.8 `sokol` / f36r.5 `sor` (bifolia) | 1 / 9 | 1 / 9 |
| Attested at >=2 bifolia | 1 (`sor`) | - |
| Ordinary windows with external attestation | 0 | 0 |
| Matched comparison (sheet rule, all): n=3 / n=4 | 3 vs 6 / 0 vs 0 | 3 vs 6 / 0 vs 0 |
| Standalone `s` before break: H / outside H | 14 / f88r.26, f99v.10 | 14 / same |
| Local overlaps sdydy / rorol / olr | 0 / 1 / 2 bifolia | 0 / 1 / 2 |

All 20 pre-registered checks pass (`data/inventory.json`, `all_pass: true`).

### 4.2 Junction-test sensitivity - exact replication

500 replicates per rate; a "pass" is >=8 informative bifolia and one-sided sign-inversion
p <= 0.01.

| Injection rate | Passes / 500 | Evaluable (support) | Source |
|---|---:|---:|---:|
| 0 | 0 | 0 | never 8 bifolia |
| 0.10 | **16** | 55 | **16** |
| 0.25 | 160 | 331 | - |
| 0.50 | **441** | 488 | **441** |
| 1.00 | 500 | 500 | 15,197 / 114,000 attested injections |

At a 10% true-split rate the test detects the signal in 3.2% of replicates; at 50% in 88%.
The two published counts (16 and 441) and the 15,197/114,000 figure are reproduced exactly,
which is strong evidence the reimplementation is faithful.
**The "lacks sensitivity" premise is confirmed quantitatively.**

### 4.3 Complete series vs post-hoc chosen stops

In 21 runs there are 37 readable windows: **19 complete series and 18 partial windows**.

- Complete series: **0/19** externally attested (at >=1 or >=2 bifolia).
- Partial windows: **2/18** attested at >=1 bifolium, 1 at >=2.

The two attested joins are precisely the source's flagged cases:
- **f26r.8**, run of 4 groups: `s+ok+ol` = `sokol` (1 bifolium) but `ok+ol` = `okol`
  (9 bifolia) and the fourth group is not readable - the stop after 3 is post-hoc.
- **f36r.5**, run of 4 groups: `s+o+r` = `sor` (9 bifolia), while `o+r` = `or` (14) and the
  complete series `s+o+r+chy` = `sorchy` is **not** attested (0).
- f36r.5 is the only run with both a readable complete series and an attested partial window.

So the inventory does separate the two categories: every attestation lives on a window whose
stop is not the run end, and no complete series is an external word. With 19 vs 18 windows and
only 2 attestations this separation is a classification, not a statistically established
enrichment (one-sided Fisher-type probability that both attested cases fall among partials =
(18/37)(17/36) = 0.23).

### 4.4 Controls and pre-registered predictions

- **D1 (positive control of the injection), FAILED as pre-registered:** only
  15,197/114,000 = 13.3% of injected splits are attested on >=2 bifolia (threshold 80%).
  The injection pool contains many words attested on a single bifolium. The aggregate
  positive control still works: at rate 1, 500/500 replicates pass.
- **C4 (ordinary-window positive control), WEAK:** no ordinary H-line window of n=3/4 has any
  external attestation, and no ordinary 1+1+1 / 1+2+2 triplet exists in concordant P0 prose.
  The lexicon-based control therefore cannot demonstrate that the method finds joins in
  ordinary text; this limits how much the absence of ordinary attestations means.


======================================================
FILE: wave15/q01-quill-trial/REPORT.md
# Q01 - Quill-gesture trial: what can be closed, what needs the bench

======================================================
FILE: wave15/q02-pause-without-ink/REPORT.md
# Q02 - Pause without added ink: what can be settled without a real quill
## Resume (francais)

**Question.** La pause sans encre ajoutee : mesurer les charges et les depots absolus sur plusieurs durees de repos, en controlant le contact et l'angle, avant d'attribuer une inversion a une plume reelle (Q02, docs/PISTES.md du projet voynich-research).
**Source.** L'entree Q02 de `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (statut partiel, vagues X1/X3) et les notes `suite/README.md`, `suite/ESSAI.md`, `suite/RIVALES.md`, `SUITE.md` du depot parallele.
**Donnees.** Aucune page du Voynich. Le modele a deux compartiments porte depuis la vague 6 (p = 1/3, lambda = ln2/5 s-1), le bruit du pilote D5 et les valeurs publiees du projet parallele.
**Methode.** Preinscription de sept predictions (P1-P7) : structure exacte multi-durees, alternatives par trempage, classifieur conjoint sur trois durees, canal de masse, filtre adapte.
**Resultats.** Les profils de pause a 1, 5, 10 et 15 s sont exactement proportionnels, de rapport (1 - exp(-lambda T)) : ecart maximal 1,2e-14 (seuil 1e-10), pour p dans {1/5, 1/3, 1/2} et lambda dans {ln2/10, ln2/5, ln2/2.5}. Les amplitudes 5/10/15 s valent 4:6:7 et redonnent lambda sans connaitre p (lambda chapeau = 0,13862944). Le point d'inversion est identique a toute duree (ecart <= 7,6e-9 mm) et varie de 23,51 a 55,84 mm selon p et lambda. Un trempage qui equilibre les compartiments donne un vecteur de rapports (1,1,1), contre (0,5 ; 0,75 ; 0,875) : l'ecart minimal est 0,125. Le classifieur conjoint sur trois durees separe toutes les histoires testees : erreur equilibree nulle sur 2000 repetitions (borne superieure 0,15 %), contre 0,18 % et 5,98 % pour un profil unique. La pause conserve la charge (1,1e-16 de C) ; un trempage ajoute exactement zC. Pour une marge de 3 sigma il faut une balance a 1,12 nL (z = 0,0069) a 9,20 nL (z = 0,0569), sachant que 1 nL pese 1 microgramme. Le filtre adapte exige 12,1 % d'erreur relative par tranche a 5 s, 21,2 % a 15 s et 30,4 % en conjoint, contre 2,905 % pour l'intervalle unique de 70-75 mm cite par ESSAI.
**Limites.** Le modele lineaire est un contre-exemple mathematique, pas une plume mesuree ; p et lambda sont arbitraires ; l'encre reelle sature ; aucun essai physique n'a ete fait.
**Prochain test.** Le banc ESSAI preinscrit : plumes reservees, charges verifiees, durees 5/10/15 s sans apport et trempages controles, volume mesure independamment du gris, plus un canal de masse.

## 4. Results

### 4.1 P1 - Exact proportionality across pause durations

For fixed preparation, the lifted exchange is a linear flow with a single non-zero eigenvalue (-lambda), and the subsequent deposit is a linear functional of the state. Hence, exactly:

`D_T(s) - D_0(s) = (1 - exp(-lambda T)) x (D_eq(s) - D_0(s))`

for **any** p, lambda, speed and gain. This is the formal version of ESSAI's prediction (ii) ("les differences ... doivent decroitre selon un rapport commun compris entre zero et un").

**Result: 36/36 cells pass; the largest deviation over the 9 (p, lambda) configurations and T in {1,5,10,15} s is 1.2e-14 of the reference amplitude, against a threshold of 1e-10.** The proportionality does not depend on the arbitrary parameters p and lambda - it is structural.

### 4.2 P2 - The amplitude ratios are 4:6:7, and lambda is recoverable without p

With T = 5, 10, 15 s the amplitudes are in the ratio (1-1/2):(1-1/4):(1-1/8) = **4:6:7**.

**Result: for p in {1/5, 1/3, 1/2}, A5/A10 = 0.66666666666666, A10/A15 = 0.85714285714286, A5/A15 = 0.57142857142857 (all within 1e-10 of 2/3, 6/7, 4/7), and lambda_hat = -ln(A10/A5 - 1)/5 = 0.1386294361 = ln2/5 within 1e-8.** The ratio structure is invariant to p, gain, speed and q0, so a bench that measures amplitudes at three durations estimates lambda with no other knowledge.

### 4.2b P3 - The crossing is duration-invariant but configuration-dependent

**Result: for each of the 9 configurations, the zero crossing s* agrees across T = 1, 5, 10, 15 s to <= 7.6e-9 mm (threshold 0.02 mm).** The published value for p = 1/3, lambda = ln2/5 is 37.007 mm; we find 37.002 mm (difference 0.005 mm, inside the grid tolerance). Across the 9 configurations s* ranges from **23.506 to 55.836 mm** (spread 32.33 mm, threshold >= 1 mm). This is exactly ESSAI's prediction that the crossing stays fixed when only the rest duration changes, and RIVALES' argument that the position depends on the exchange geometry.

### 4.3 P4 - A dip has a flat duration dependence

A rest followed by an equilibrated dip resets both compartments to (f, f), erasing T. **Result: the profiles are identical across T (max deviation exactly 0.0), the amplitude ratio vector is (1, 1, 1) for every f in {0.7431, 0.75, 0.775, 0.8}, and its smallest component gap to the exchange vector (0.5, 0.75, 0.875) is exactly 0.125 (threshold 0.124).** In words: the zero-added dip produces the *strongest* exchange-like inversion (it equals the infinite pause) yet has no duration dependence at all. Duration structure, not the inversion, is the discriminator.

### 4.4 P5 - Joint classification over three durations

Pre-registered BIC-GLRT on three independent runs (T = 5, 10, 15), each with free gain and offset, H_B = shared equilibrated dip, 2000 replicates per cell.

| sigma_D | BER at z = 0 (multi) | BER at z = 0 (X3 single) | ratio | worst 95% upper bound |
|---|---:|---:|---:|---:|
| 0.05 | 0.0 (0/2000) | 0.0018 | 0.0 | 0.0015 |
| 0.082 | 0.0 (0/2000) | 0.0598 | 0.0 | 0.0015 |

Every z in the grid gives 0 errors at both sigmas; the pre-registered verdict is **superior** (BER_multi <= 0.5 x BER_single at both sigmas), with z* = 0 (all dips separated). With lambda profiled instead of known, BER at z = 0 is also 0.0 at both sigmas.

**Controls (sigma = 0.05):** full dip called H_B 100% (pre-registered >= 99%); null H_A vs H_A gives BER exactly 0.5 and false-positive rate 0; the no-exchange pause is never called H_B (0%); the one-reservoir rate x1.5 rival is never called H_B (0%), as in X3.

**Post hoc, not pre-registered - tip-only dip** (`data/explore_tip_only.csv`): call-B rates at sigma = 0.05 / 0.082 are 0.0 / 0.0 (z = 0.0069), 0.011 / 0.074 (0.0319), 0.99 / 0.91 (0.0569), 1.0 / 1.0 (0.1069). The multi-duration design largely rescues the tip-only case that destroyed X3's single-profile verdict for z >= 0.0569, but small tip-only additions remain mostly missed.

**Important scope limit:** this design needs the pause durations to be *known and controlled*. A manuscript page never gives them; the improvement applies to a bench, not to a scan of the Voynich.

### 4.5 P6 - Absolute charge: what a mass channel must resolve

- **Pause conserves charge:** max |total(T) - total(0)| = 1.1e-16 of C across all T and (p, lambda) (threshold 1e-15).
- **A dip adds exactly zC:** 3.345, 15.466, 27.586, 51.827, 76.068, 100.308, 124.549 nL for the z-grid, matching the X3 table (3.35 ... 124.55) within 0.01 nL.
- **Required mass-channel SD for a 3-sigma separation from a pause:** 1.12 nL (z = 0.0069), 5.16 nL (0.0319), 9.20 nL (0.0569), 17.28 nL (0.1069). For ink of density 1 g/mL, 1 nL weighs 1 microgram, so the first row needs a 0.1-1 microgram balance.

This is the decisive channel: it does not rely on shape, gain, speed or saturation at all.

### 4.6 P7 - How precise must a deposit-only bench be?

Matched-filter power at alpha = 0.05 (free gain and offset per run, known shape), 80% power:

| design | required per-bin relative SD |
|---|---:|
| T = 1 s | 3.13% |
| T = 5 s | 12.09% |
| T = 10 s | 18.14% |
| T = 15 s | 21.16% |
| joint 5+10+15 s | 30.38% |

The joint/single ratio is 2.51247 against the exact predicted 2.5125. For comparison, ESSAI's single 70-75 mm interval needs 2.905% relative error to keep 7.067 vs 6.668 nL ordered; using all 20 bins with the known shape relaxes this by a factor ~4 at 5 s. The D5 central per-bin noise is 12.7% and the pessimistic bound 20.9%: a single 5 s profile on scans is marginal, the joint design is comfortable, and a bench with a controlled volume channel is far inside.

Note on a pre-registration slip, reported honestly: `PRE-REGISTRATION.md` section P7 stated "if the 5 s requirement exceeds 5% the profile-only route on scans is impractical". That inequality is backwards - a *larger* tolerated error is an *easier* measurement. The number 12.09% should be read as: at 5 s the profile-only detection is at the edge of D5 noise; the joint design is not. Both readings are recorded in `data/power_summary.json`.

### 4.7 Controls

- **C1 port:** all 16 reference checks pass - the 12 published values of X3's port to 2e-9, and ESSAI's numbers (6.668 nL post-pause vs 7.067 nL no-pause in the 70-75 mm bin, 2.905% relative margin there, 16.41% in the first bin) to 6e-4.
- **C2-C5:** identical histories differ by exactly 0; stroke volume conservation is at the floating-point floor; a no-exchange pause gives exactly zero difference for every T; the full dip is called H_B 100%.

## 5. Verdict on Q02

**Q02 cannot be closed from text, and this is not a limitation of effort but of kind: it asks for measured absolute charges and deposits on a real quill with controlled contact and angle.** No text, and no existing Voynich image, contains those measurements.

What is now established instead (all pre-registered and passing):

1. **The exact signature a bench must test:** proportionality of profiles across durations with ratio (1 - exp(-lambda T)); for T = 5/10/15 s the sharp 4:6:7 amplitude prediction; a duration-independent crossing; and flat duration dependence (1,1,1) for any dip. These turn ESSAI's informal predictions into numbers with tolerances.
2. **The discriminating design:** three durations plus a mass channel. The multi-duration shape test separates pause from dip at zero error even at pessimistic D5 noise, where a single profile errs 6-10%; the mass channel separates them by conservation alone.
3. **The precision requirements:** per-bin deposit error <= 12% at 5 s (jointly 30%), and a mass-channel SD <= 1.1 nL to resolve the smallest non-trivial dip, <= 9.2 nL for the largest dip that a single profile confuses with a pause.

What is missing is physical, and no further text-only work can supply it:

- a real quill and ink, with p and lambda **measured** (they decide the crossing position, the amplitude, and the dip-loading verdict);
- the dip-loading model (how ink splits between tip and upper compartment on dipping) - X3 showed the whole identifiability verdict flips between equilibrated and tip-only dips;
- controlled contact, angle, speed and evaporation, which a historical page never provides;
- an absolute mass/volume channel independent of grey level (the only assumption-free discriminator);
- a saturation calibration of ink darkness against deposited volume.

Images cannot substitute: on a page the gain, speed and pause locations are unknown, the effect is at or below scan noise, and X3's late-window AUC for the inversion itself is <= 0.68.

## 6. The bench this specifies (pre-registered summary)

Reserved quills and supports; charge verified before each stroke; durations 5/10/15 s lifted without ink contact, random order, plus short-lift and true-dip controls; fixed trajectory, speed, pressure, angle; volume measured independently of grey level; mass of the pen before and after each rest. Decision rules: exchange if amplitude ratios match 4:6:7 (and 1:1:1 is rejected) with zero mass change; refill if the mass rises by the added amount; single reserve if all durations coincide. The full tolerance analysis is in section 4.


======================================================
FILE: wave15/q06-general-requirement/REPORT.md
# REPORT.md - Q06 general requirement
## Results

### 1. The ring exchange: exact invariance (closes the f70v1.12 part)

From the repo's certificate, in all four preparations (ZL joined/split, IT joined/split):

- dx = dy = [3/4, 5/7, 6/7, 6/7], sum 89/28 for both words;
- 100 000 weightings drawn from a Dirichlet distribution: **max |weighted score difference| = 0.0** exactly (`data/ring_invariance.json`).

The invariance holds for every vector in R^4 by algebra, not just for the sample. The
repo's own photograph check (32 arcs with a clear clockwise turn) shows that the image,
not the text, distinguishes the two placements. That part of Q06 is **closed**: no
text-derived weighting can break the tie; only an imaging/manual observation can.

### 2. The decoy ladder: no statistic refuses all decoys

Verdicts (B = blind, |mean - real| <= max(3 SD, 1e-9); S = sensitive), ZL, 20 replicates
(IT identical in every verdict; full table in `data/summary.json`):

| stat | real | D0 | D1 | D2 | D3 | D4 | D5 | blind |
|---|---|---|---|---|---|---|---|---|
| S_dep | 0.1922 | S | S | **B** | **B** | S | **B** | 3/6 |
| F4 | 0.1702 | S | S | **B** | **B** | S | **B** | 3/6 |
| F7b | 0.0279 | S | S | **B** | **B** | S | **B** | 3/6 |
| h2 | 2.0770 | **B** | **B** | **B** | **B** | **B** | **B** | 6/6 |
| MIw | 5.6469 | S | S | **B** | **B** | S | S | 2/6 |
| LFP | -0.3595 | S | **B** | **B** | **B** | **B** | **B** | 4/6 |
| TTR | 0.2254 | **B** | **B** | **B** | **B** | S | **B** | 5/6 |

Key numbers:
- On every blind cell the deviation is at machine precision: max |diff| 2.8e-17 to
  4.4e-16 for the exact statistics; F4 1.4e-5 (ZL) and 4.1e-5 (IT), inside 3
  Monte-Carlo SE of its 499-draw permutation mean.
- **h2 is blind to all six levels.** It is a function of the within-word bigram
  multiset, which every reordering preserves; 20/20 replicates differ by < 1e-15.
- **D3 GRELAB is refused by none of the seven statistics** (all label-agnostic). A
  consistent renaming keeps every connection and changes every glyph name.
- Every statistic is blind to at least two levels; the mean is 3.7/6.
- Pre-registered prediction score: 27 of 29 scored cells confirmed (93.1%). The two
  failures are h2 under D0 and D1, predicted sensitive and measured exactly
  invariant; the analytic reason is the one above, and the failure is the most
  informative single result of the battery. One further sentence of the
  pre-registration (MIw under D5) was internally inconsistent and is excluded; the
  measured change is -0.0043 bits (S).

### 3. How many texts share the same connections

For D5 (same boundary glyphs, lengths and lines), the number of distinct arrangements
per line is k! / prod(m_t!). Summed over the corpus:
- ZL: **2^433.7** arrangements (395 groups), about 10^130.6;
- IT: 2^455.3 arrangements (414 groups).

All of them have identical S_dep, F7b, LFP and word lengths. The repo's ring bound is
the same phenomenon: at least 14 376 960 circular orders of f67r1.5 keep both scores.

### 4. What the repo's own ring study already shows about Q06

- **C1 passes**: the direction rule is learned on prose of 24 supports and applied to
  41 rings of hand 4, with no training on the rings; it predicts the edited direction
  32/41 (ZL joined), 38/41 (ZL split), 36/41 (IT), and none of 4 999 shuffles reaches
  these counts.
- **C2 fails**: 1 000/1 000 generated no-message sequences with oriented connections
  are accepted by the same rule. A decoy built with the same connections is not refused.
- **C3 is what remains**: the photograph distinguishes f70v1.12 where the four
  distances cannot. Study 160's neighbour-similarity rule also chose the right place
  in only 28/51, 27/53, 33/63 pairs against the 75% a copying workshop would give
  (p = 0.0014, 0.00014, 0.00009).

### 5. Independence in practice (C1)

The repo's own test template already asks for the unit of independence and a blind
evaluation split. In our project, 68 of the 78 workstream folders of waves 1-14
contain a PRE-REGISTRATION.md (87%), and 79 REPORT.md files record what was done. C1 is
therefore a process requirement that is operational, not an empirical unknown.


======================================================
FILE: wave15/q07-contemporary-witness/REPORT.md
# REPORT - Q07 contemporary witness
## Results (numbers)

**Witness count.** 23 elements inventoried; 14 pass the attachment criterion (a). Of these, **1** is
dated T0/T1 strictly (f116v), **9** under generous dating (undated marks given their earliest plausible
date). Intention propositions occur **3** times in the whole inventory: the Marci letter (V13,
second-hand), and two modern catalogue records (V21, V22, second-hand). First-hand intention
propositions: **0**.

**W\* count: 0 strict, 0 generous.** No element of the known record is at once attached, dated to the
manuscript's own century and first-hand about its intention. The classification therefore closes Q07
negatively for the known data: **such a witness is not obtainable from the record as it stands.**

**Horizon (D2).** Radiocarbon bounds 1404-1438.

| Anchor | Year | Years after the vellum |
|---|---:|---:|
| Earliest datable attached 17th-c. mark (Tepenec ex libris) | 1608 | 170-204 |
| First attested contact with the volume (Baresch's lost letter) | 1637 | 199-233 |
| First surviving document (Baresch to Kircher, APUG 557 f. 353) | 1639 | 201-235 |

Even taking the latest vellum date and the earliest document, **two centuries** separate manufacture
from the first attached testimony.

**What each near-miss establishes.**

- **f116v (V02)** is the closest thing to a contemporary attached witness: a 15th-century German Gothic
  hand (Pal.Germ.647, 1445-1460 as parallel; RZ suggests 1430-1450), probably the original scribe's
  (voynich.nu, via A3). Its content, audited in A3, is a bilingual magical pastiche - German function
  words (*so*, *nim*, *mich*) around pseudo-Latin vocables (*michiton oladabas*, *fix marix mocix vix*,
  *portas*) - not a colophon, dedication, signature or statement about the book. It fails criterion (c).
- **The Marci letter (V13, MS 408A)** is the only attached document with an origin proposition - Rudolf II
  bought the book for 600 ducats - but it is dated 1665/1666 (T3) and the story is second-hand: Marci
  relays what he heard through Raphael Mnišovský (d. 1644). It fails (b) and (d).
- **Baresch (V16)** does not testify about the makers either. His 1639 letter argues that the content is
  valuable *because* so much effort went into hiding it; LECTURE_353V shows this is the owner's inference,
  and it can arise even if the makers intended nothing of the kind.
- **The 16th-century foliation (V11)** is an attached mark attributed (A/S) to John Dee; it paginates the
  book but says nothing about its intention. Arthur Dee's quoted "booke containing nothing butt
  Hieroglyphicks" (V23) is a reader's failure report, not an origin testimony, and its identification
  with MS 408 is speculative (S), so it fails the identification criterion.
- **The Tepenec ex libris (V09/V10)** is the earliest datable attached mark after the marginalia (1608-1622,
  D) and proves ownership only.

**What is missing, exactly.**

- *Documents:* no 15th- or early-16th-century document naming or describing the volume is known. The three
  named inventories of the later chain (Widemann library, Tepenec estate, Baresch library) are all still
  missing - **0 of 3** found (A1/A4). A1 records a 247-year documentary silence, 1665-1912.
- *Physical evidence:* the erased undertext at f1r (the Tepenec signature is recoverable under UV, the
  Beinecke says), the "remains of early paper pastedowns" recorded by Beinecke, any flyleaf or binding
  fragment, and the erased marks ZL calls extraneous writing. These require UV/multispectral imaging and
  ink analysis, not text processing.
- *Dossier items:* the "essais" Marci says he sent with the book, Baresch's 1637 partial copy, the 1639
  sample lines and the 1640 note are all unlocated (prague-rome). They are 17th-century readership
  documents; even recovered they could not witness the original intention, only early attempts.

**Why no further progress is possible from text alone.**

1. The question is about an external intention, not about a property of the text distribution. We can
   test consequences of an intention only if we can read the text; no word has a verified meaning, so no
   passage - even a hypothetical colophon - can be recognised as one. A candidate colophon would need a
   rule that predicts other passages, which is exactly what is missing.
2. All non-Voynich writing on the volume is already transcribed and published; the transcriptions contain
   no unexamined testimony. ZL's comments are the complete on-volume text inventory available to us, and
   the Beinecke description covers the rest.
3. The printed documentary chain is exhausted: A1 and A4 traced every link to a shelf mark. Nothing in the
   Voynich text can create a 15th-century document.
4. Therefore progress requires evidence of another kind: a new archive find (with the identification
   criterion applied first) or physical/forensic examination of the volume.

**Not the same as "no witness existed".** The negative bounds the known record, not the past. It is
compatible with a private work that had no readers, with a workshop producing a simulacrum, and with a
book reused much later - exactly the multiple trajectories the LIVRE_ET_INTERPRETE table lists. It
cannot choose between them, and it does not support the "single reader" story either.


======================================================
FILE: wave15/q52/REPORT.md
# Q52 · f106r.45 initials, the key-free sheet, and what a new key must state
## 4. Results

### 4.1 What each witness says at f106r.45 (w2, w3)

| Witness | w2 | w3 | Nature |
|---|---|---|---|
| ZL 3b, line 7200 | `okain` | `okain` | EVA edition |
| IT 2a, line 4653 | `okain` | `okain` | EVA-T edition |
| GC 2a, line 5015 | `ohan` | `ahan` | v101 edition (different alphabet) |
| Tiltman 1951, 25D line 112 | `ODAIL` | `ODAIL` | old transcription; LSI renders both as `okain` (same testimony) |
| FG comparison | `ODAN` | `ODAN` | local comparison |
| AI-MUSE OCR, line 4204 | `okain` | `akain` | line recogniser trained on ZL, page held out |
| Project contour, step 69 | `o` | `a` | 17 settings each; w2 changes with the first frame origin |
| Two internal AI readers (B, D) | `o`, `o` | free reading `a`, `a`; D criterion yes/uncertain → **abstention** | graphic criterion pre-registered in LECTEURS.md |

The Codex register records w2 as `gc=ohan` (initial o) and w3 as `gc=ahan` (initial a). GC therefore distinguishes the two groups with two different glyph codes. AI-MUSE, trained on ZL without this page, reads the second group with `a` against ZL's `o`. The two AI readers passed the control thresholds (B: 8/8 for `a`, 7/8 for `o`, 5/6 local; D: 7/8, 8/8, 5/6; required 7/8 and 5/6) but did not agree on the decisive stroke at w3.

### 4.2 Consequence in the corpus (A1)

Full ZL corpus (all 39 026 tokens):

| quantity | as transcribed | if w3 = `akain` | Codex register (their scope) |
|---|---:|---:|---:|
| `okain` tokens | **141** (53 pages) | **140** | 77 → 76 (15 sheets) |
| `akain` tokens | **1** (f79v.27 only) | **2** | 0 → 1 |
| adjacent equal pairs | **301** | **300** | 89 → 88 doublets |

The register numbers and the full-corpus numbers have different scopes (the register is a 1 820-position sample) but the same direction and the same size of change (-1/+1/-1). Two structural facts are new: **`okain.okain` occurs exactly once in ZL and exactly once in IT, both at f106r.45**; and `akain` in ZL (f79v.27), `akain` in IT (f104v.39) and `ahan` in GC (f106r.45) are each a hapax of their edition. In GC, `ohan` occurs 129 times but `ahan` only once. A repetition-based key therefore has no independent `okain` doublet witness at all, and the `a` reading would create a second `akain` in ZL.

Exploratory bigram check: `okain` is followed by `otar` once in ZL and once in IT (the line itself); after the change the sequence would contain `okain.akain` and `akain.otar`, both unattested elsewhere. This is self-referential and has no discriminative value.

### 4.3 Twin attestation (A2)

In ZL, 8 002 types (alphabetic only), of which **2 126** begin with o or a; **268** have an attested twin (12.61 % by type, **52.04 %** weighted by token frequency). Examples: `okain/akain`, `ar/or`, `aiin/oiin`, `al/ol`. Among the 34 distinct o/a-initial words that occur in adjacent equal pairs, **20 (58.82 %)** have an attested twin - `okain` is one of them.

Under the pre-registered bands: the type share (12.6 %) falls in the 10-50 % band, so no general verdict is drawn; the adjacent-pair share (58.8 %) is ≥ 50 %, i.e. for words seen in doublets, exact repetition is ambiguous evidence and a repetition-based key must list its exceptions. Caveat: 20/34 has a wide binomial interval (roughly 40-75 % at 95 %), so the ≥ 50 % call is fragile; and an attested twin only makes the alternative reading *plausible*, it does not show that an error occurred.

### 4.4 Edition contest at the surveyed doublets (A3)

The pre-registered join is invalid: the register's word numbering follows the IT tokenization. At f106r.45 the register has w2 = first `okain`, while ZL splits the opening `y,sheedal` into two tokens. Result of the registered run: 89 rows, 79 `same`, 8 `other` (all artifacts of the slot shift), 2 `unalignable` (including the focal row), **0 flipped**. We report this as a negative for the naive join.

**Post-hoc sensitivity (not pre-registered):** using IT as the slot reference, all **89/89** register words are found at the expected IT slot, and ZL reads the **same initial 89/89** times. So between the two EVA editions, none of the 89 doublets has a contested initial. GC initials were available for only 3 of the 89 rows (o 1, a 1, A 1), too few to test.

This is consistent with the Codex survey: 26 of the 89 doublets had an admissible initial and length, 14 allowed an initial comparison, and only f106r.45 changed (pair `oa`). The editions are stable; the contest appears only in image-derived calls and in GC.

### 4.5 The key-free sheet (A4) - pass

| check | result |
|---|---|
| 34 cards V01-V34 in ESSAI.md | yes (exactly the set) |
| groups | 16 paired, 6 local, 12 probes |
| answers.csv | 34 rows, every answer field blank |
| atelier.html | 0 occurrences of `okain`, `akain`, `ahan`, `ohan` |
| 34 published image URLs | 34/34 match `regions.csv` |

The sheet is key-free and complete. Blinding caveat, recorded separately: the reference answers are public in the same repository the sheet links to (`cartes/V.csv` transcription column filled 34/34; `avis/decisions.csv` `ref` column 34/34). A reader who follows the links can see the key. No external answer exists: `answers.csv` is blank and the only recorded readers are the two internal AI agents B and D. External human evaluation is still missing.

### 4.6 Committed predictions (A5)

| branch | okain (register) | akain | doublets | ZL full corpus okain |
|---|---:|---:|---:|---:|
| w3 = `o` | 77 (15 sheets) | 0 | 89 | 141 |
| w3 = `a` | 76 (15 sheets) | 1 | 88 | 140 |

Both branches are committed now. The decision rule is the one already fixed in LECTEURS.md (descending right stroke seen → `a`; not seen → `o`; uncertainty is no success; both readers must pass the 7/8 and 5/6 controls). No rule will be adjusted after the future reading.


======================================================
FILE: wave15/q54/REPORT.md
# Q54 - Other word cuts: can a more powerful design test whole-word and three-piece segmentation?
## 5. Results

### 5.1 Cut audit

| section | cut | kept pieces | coverage | order-5 windows (held out) | windows / kept |
|---|---|---:|---:|---:|---:|
| B | whole word | 168 | 0.574 | 349 | 2.08 |
| B | two pieces | 292 | 0.825 | 2083 | 7.13 |
| B | three pieces | 291 | 0.825 | 2100 | 7.22 |
| A | whole word | 70 | 0.408 | 20 | 0.29 |
| A | two pieces | 145 | 0.780 | 1005 | 6.93 |
| A | three pieces | 147 | 0.783 | 1055 | 7.18 |

Three-piece vs two-piece on B: 560 of 23,039 tokens differ (2.43 %); 439 tokens (1.91 %) are analysed in three pieces, matching the Codex report ("439 mots sur 23 039"). The three-piece cut is therefore not a distinct hypothesis for 97.6 % of the text; and the whole-word cut leaves 3.4 times fewer order-5 windows per kept piece than the cut that had power.

### 5.2 Design A: marginal-likelihood HMM

The gate was evaluated on the positive control (composed signs). The witness gain was 0.94 bits/piece (>= 0.10) but the posterior letter accuracy was 0.087 (gate: >= 0.50): **the gate fails and the HMM is powerless by its own pre-registration**. The Voynich was therefore not scored; a first smoke run had produced numbers before the gate, and they are not reported or interpreted.

Diagnostics of why it fails:

| witness | held-out ll, TRUE key | held-out ll, best soft EM solution | soft-solution letter accuracy |
|---|---:|---:|---:|
| composed signs | -2.476 | -2.061 | 0.107 |
| whole word | -2.531 | -2.773 | 0.107 |

On the composed-signs witness the true key is *worse* than a relaxed solution, so a likelihood-based design would reject the family even when it is true. On the whole-word witness the true key is preferred, but EM cannot reach it (10.7 % letters exact against a 100 % true key). The design is either invalid or under-optimised; it is not a more powerful test.

### 5.3 Design B: solver

Witness calibration with the local LM (own runs, 6 seeds x 1000 sweeps unless stated):

| witness cut | scored under | exact words among read | held-out bits | Codex (their LM) |
|---|---|---:|---:|---|
| composed signs | signs | (not rerun) | - | 99.8 %, 2.72 bits |
| two pieces | two pieces | 0.922 (1 seed x 50) | 4.283 | 93.1 %, 3.45 bits |
| three pieces | three pieces | 0.691 | 5.315 | 70.3 %, 4.87 bits |
| whole word | whole word | 0.014 | 7.030 | 31.4 %, 7.35 bits |
| whole word | two pieces | 0.201 | 5.690 | - |

The local LM reproduces the two-piece calibration (92.2 % vs 93.1 %), so it is of comparable quality. Three-piece Voynich runs (witness: 5.315 bits, gain 0.377):

| text | real bits | shuffled bits | gain | bits criterion (<= 5.615) | gain criterion (>= 0.189) |
|---|---:|---:|---:|---|---|
| ZL, shuffle 1 | 5.667 | 5.864 | 0.197 | fail (by 0.053) | pass |
| ZL, shuffle 2 | 5.667 | 5.935 | 0.268 | fail (by 0.053) | pass |
| IT, shuffle 1 | 5.714 | 5.891 | 0.178 | fail (by 0.099) | fail (by 0.011) |

Under the Codex both-conditions rule the three-piece family is **rejected** in both transcriptions, but the margin is small and, because the witness is not powered (69.1 % < 80 %), the Codex protocol itself would not authorise the test: these numbers are descriptive.

### 5.4 What nesting gives and does not give

- Whole word is a sub-family of one-or-two pieces: a word-level message is a two-piece message where both pieces of a word carry the same letter. But the two-piece solver has no power on a whole-word witness (20.1 % exact), so the powered two-piece rejection does **not** transfer. 
- Three pieces is 97.6 % the same text as two pieces, whose family was rejected with a powered witness (93.1 %). The remaining 2.4 % is the only part that is a distinct hypothesis, and the direct three-piece run above is marginal on it.


======================================================
FILE: wave16/q08/REPORT.md
# Q08 - Line-final comparison (S155): how weak an effect could still hide?
## 4. Results

### 4.1 Exact replication of S155 (T1)

| quantity | ZL ours | ZL published | IT ours | IT published |
|---|---:|---:|---:|---:|
| runs / lines / junctions / quadruples (B) | 269 / 1789 / 1520 / 379 | same | 270 / 1788 / 1518 / 377 | same |
| observed score | 104 | 104 | 121 | 121 |
| exact expectation | 101.635750 | 101.63575 | 116.890925 | 116.890925 |
| Monte Carlo mean / sd | 101.6981 / 7.5101 | 101.698135 / 7.510078 | 116.8940 / 8.0105 | 116.893995 / 8.010511 |
| shuffles at least observed / p | 8022 / 0.40115 | 8022 / 0.40115 | 6484 / 0.32425 | 6484 / 0.32425 |
| quadruples win / loss / tie | 52 / 46 / 281 | same | 59 / 51 / 267 | same |
| quadruple p | 0.306867 | 0.306867 | 0.252342 | 0.252342 |
| calibration detections w=1 / 0.5 / 1.25 / 2 | 22 / 0 / 353 / 1000 | same | 15 / 0 / 382 / 999 | same |

The Currier A inventory also matches the published one (ZL 199 runs / 1398 lines / 1199
junctions / 292 quadruples; IT 200 / 1385 / 1185 / 289), which is a further check of the
port. Exact agreement on all these numbers means the implementation is the published one,
not an approximation.

### 4.2 The power curve (T2)

Power to reach the 0.025 threshold, 4,000 synthetic manuscripts per weight:

| w | 1.0 | 1.1 | 1.2 | 1.25 | 1.3 | 1.4 | 1.5 | 1.6 | 2.0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL | 0.017 | 0.079 | 0.222 | **0.320** | 0.434 | 0.659 | 0.826 | 0.929 | 1.000 |
| IT | 0.030 | 0.123 | 0.320 | **0.456** | 0.590 | 0.793 | 0.920 | 0.973 | 0.99975 |

- Negative control (w = 1): 0.017 / 0.030, consistent with the nominal 0.025.
- Reverse control (w = 0.5): 0 detections in the S155 calibration, reproduced.
- Power is monotone in w; ZL and IT differ by at most 0.16 at any w.
- 80% power is reached only at **w ≈ 1.48 (ZL)** and **w ≈ 1.41 (IT)**.

The seed-to-seed spread of the power estimate (5 seeds, 2,000 replicates, pool randomness
beyond binomial noise) is 0.332-0.384 for ZL and 0.396-0.426 for IT at w = 1.25, and
0.838-0.857 / 0.891-0.911 at w = 1.5.

### 4.3 What the observed data exclude (T3)

Inverting the same distributions at the observed score gives a one-sided 95% upper bound:

| edition | observed | bound on w (this run) | bound (first pass) |
|---|---:|---:|---:|
| ZL | 104 | **1.316** | 1.304 |
| IT | 121 | **1.291** | 1.300 |

So a preference **w >= ~1.3** is excluded; w = 1.25 is not (lower-tail probability 0.109
ZL, 0.087 IT), while w = 1.35 is (0.031 / 0.024).

### 4.4 What it would take (T4)

Power with k independent copies of the run pool:

| w | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| 1.25 ZL | 0.378 | 0.644 | 0.835 | 0.921 |
| 1.25 IT | 0.414 | 0.695 | 0.871 | 0.953 |
| 1.5 ZL | 0.867 | 0.994 | 1.000 | 1.000 |
| 1.5 IT | 0.904 | 0.996 | 1.000 | 1.000 |

80% power at w = 1.25 needs **k ≈ 2.8 (ZL) / 2.6 (IT)**: about three times the text.
At w = 1.5 one copy already suffices.

### 4.5 The quadruple test cannot help (T5)

Observed 52 wins, 46 losses, 281 ties (ZL): p = 0.307, 95% interval of the win probability
among decisive blocks [0.427, 0.632]. But the block-local win probability moves from 0.500
(w = 1) to only 0.504 (w = 1.25), 0.507 (w = 1.5) and 0.511 (w = 2). The second S155 test
is almost powerless for any plausible preference: its negative result adds nothing beyond
the global score.

### 4.6 What we established instead

The descriptive cross-line resemblance is real but is not a line-order signal. S155's
marginal audit gives, after paragraph correction, 155 matches for 136.6 expected in ZL
(ratio 1.13) and 158 for 137.5 in IT (1.15) under a page-level shuffle of endings. Once
whole lines are kept intact, the excess drops to 2.3-3.5% (p = 0.40 / 0.32). The difference
is the line-final register that our B6 measured strongly (Cramer V = 0.1127, NMI = 0.0117)
and that H1 showed is not packing mechanics: line-final and line-initial positions have
their own word-shape preferences, which the page shuffle confounds with adjacency. Under a
## 5. Verdict on Q08

**Not closed positively; closed as a track.** The pre-registered rule applies: T3 does not
exclude w = 1.25 (bounds 1.29-1.32) and T4 needs k >= 2 (2.6-2.8). The result is sharper
than a generic "underpowered": the excluded region (w > ~1.3) and the 80%-power region
(w > ~1.4-1.5) barely overlap, so the whole remaining window w in (1, 1.3] is invisible to
this test. Exact agreement with S155 rules out implementation error as the cause.

**Exactly what is missing:** 2-3 times more text with the same scribal conventions (a
second comparable manuscript), or an external prediction that fixes the rule in advance.
Neither can be obtained from this manuscript.

**Why no further progress from text alone:** the only remaining moves would be a new
statistic, another final length, another split or another page selection on the same
pages - precisely what the S155 stop rule forbids. Our power analysis shows that any such
re-tuning could only chase w <= 1.3, where even the original design has under 50% power.


======================================================
FILE: wave16/q09/REPORT.md
# REPORT - Q09: which information would justify a restart?
## Results

### 1. Three-level alignment test (`data/results.json`)

Match fractions are medians over 100 replicates; the random-mapping level is 1/20 = 0.05.

| setting | condition | in-sample match | held-out match | P(p_L1 < 0.01) | P(p_L2 < 0.05) | P(p_L3 < 0.05) |
|---|---|---:|---:|---:|---:|---:|
| delta = 30 (primary) | null: real Voynich | 0.318 | 0.250 | **1.00** | 0.05 | 0.04 |
| | null: shuffled | 0.320 | 0.240 | **1.00** | 0.02 | 0.00 |
| | true: substitution | 1.000 | 0.967 | 1.00 | 0.99 | **0.93** |
| delta = 0 (robustness) | null: real Voynich | 0.223 | 0.107 | **1.00** | 0.03 | 0.02 |
| | null: shuffled | 0.222 | 0.107 | **1.00** | 0.05 | 0.04 |
| | true: substitution | 1.000 | 0.993 | 1.00 | 1.00 | **1.00** |

- **P1 (pre-registered: naive L1 passes on nulls in >= 95 %) is met**: p_L1 is at its floor
  (0.005) in 100/100 replicates of both nulls, in both settings. An exhibited alignment
  with a fitted mapping is therefore satisfied by a gloss attached to unrelated text.
- **P2 and P3 are met**: L2 and L3 are calibrated (2-5 % and 0-4 % at the 0.05 level).
  Median p_L3 on the nulls is 0.44 and 0.63 (delta 30), 0.58 and 0.54 (delta 0).
- **P4 (p_L3 < 0.01 in >= 90 % of the positive control) failed (0 %) - by construction**:
  with 99 permutations the smallest attainable p is 1/100 = 0.01, so the strict threshold
  `p < 0.01` can never be reached. At the attainable level `p <= 0.01` the positive
  control passes in 92 % (delta 30) and 100 % (delta 0) of replicates. We report the
  failure as pre-registered and do not change the threshold.
- **P5 (descriptive)**: the in-sample match on the real Voynich equals the shuffled one
  (0.318 vs 0.320; 0.223 vs 0.222): the "demonstration" is explained by unigram frequency
  matching alone, with no manuscript-specific structure. The raw held-out match in the
  nulls (0.25 at delta 30) is far above 0.05 because the fitted mapping transfers frequency
  information - which is exactly why only the permutation-calibrated p, and never the raw
  held-out percentage, is a valid criterion.

### 2. Power of a frozen-rule reader (`data/results.json`, `power_table`)

Smallest number of predictions `m` reaching 80 % power (dash: no `m <= 40`):

| chance p0 | alpha | q = 0.5 | q = 0.6 | q = 0.7 | q = 0.8 | q = 0.9 |
|---|---:|---:|---:|---:|---:|---:|
| 1/2 | 0.01 | - | - | - | 27 | 14 |
| 1/2 | 0.0005 | - | - | - | - | 22 |
| 1/4 | 0.01 | 39 | 19 | 13 | 9 | 6 |
| 1/4 | 0.0005 | - | 34 | 19 | 14 | 8 |
| 1/26 | 0.01 | 8 | 4 | 4 | 3 | 3 |
| 1/26 | 0.0005 | 10 | 8 | 7 | 4 | 4 |

A binary prediction ("hidden element is X or not") needs about 27 trials even at 80 %
accuracy, and a 70 %-accurate binary reader is not demonstrable within 40 predictions.
Fine-grained predictions (1 of 26 signs) need only 4-10. This is the quantitative content
of "predicts hidden elements": the predictions must be numerous or fine-grained, and
pre-registered.

### 3. Audit of existing candidates

Verdict rule: **meets B** iff a frozen rule made held-out predictions, passed a
pre-declared threshold, rejected decoys and abstained where required.

| candidate | strongest standard met | verdict |
|---|---|---|
| C2 unsupervised Naibbe solver (wave2) | B attempted on a known cipher: held-out char accuracy 0.228, token 0.035, against pre-registered 0.80 / 0.60 | fails B |
| S127 word-order key (Codex) | B attempted: key fitted on 20 faces scores 62.94 / 52.35 / 10.34 % against announced minima 75 / 55 / 12 %, and fails on the 23 following pages | fails B |
| Q54 HMM homophone reader (wave15) | B attempted with a power gate: positive control 10.7 % exact letters against a 50 % gate; witness held-out likelihood -2.48 bits/piece, worse than a relaxed solution at -2.06 | fails B (powerless) |
| S146 crossbar height and sign choice (Codex) | A in-sample only: sign choice 3/19,999 swaps; crossbar higher in 61/72 (k) and 27/38 (t) comparisons, but overlapping lines, no held-out prediction | A only |
| S154 187-character count (Codex) | no gloss and no rule: 16/1,512 orders equal or better; rank 1,497/1,512 under v101, 1,265/1,512 under Currier; 32 other paragraphs fail | not a reading |
| S118-S128 Hebrew ranking (Codex) | B attempted: the published ranking is reproduced, but also by artificial sequences carrying no new message | fails B |
| C7 cipher families (wave5) | no family reproduces the anomaly profile (best partial match 2 of 4 criteria) | not a reading (constrains families) |
| E4 decisive tests (wave7) | design only: EIG ranking of what would move each family | not a reading (decision design) |

No candidate in either project meets B today, and none meets A beyond the in-sample level.


======================================================
FILE: wave16/q12/REPORT.md
# Q12 - Can the scribe's reserved space be predicted from the line above?
## Results

Code: `src/q12lib.py`, `src/count_sites.py`, `src/analyze.py`, `src/calibrate.py`,
`src/secondary.py`; numbers in `data/results.json`, `data/calibration.json`,
`data/secondary.json`.

### 1. The motivating case is real and reproduced exactly

78v.25: `sheckhedy` ink ends at x = 2254, `or` starts at 2308 (54-px blank). 78v.26:
the `f` of `fchedy` has box [2228, 2298], centre **2263.0** - exactly the published
value. Its blank presence is 0.95 above and 0.00 below (D = +1.20). It ranks 424th of
7,615 sites by |D| (top 5.6%): a genuine tail case, not a typical one.

### 2. Primary test: no alignment

| quantity | value |
|---|---|
| sites / pages | 7,615 / 191 |
| T = sum of page sums | 2.2375 |
| Z | **0.049** |
| p two-sided (9,999 flips) | **0.9633** |
| p one-sided (above) | 0.4842 |
| mean D per site | 0.00029 |
| leave-one-page-out Z range | -0.191 to 0.299 (sign not stable) |
| page sums positive / negative | 89 / 101 (one page exactly 0) |
| Currier A / B group Z | +1.169 / -0.778 (opposite signs) |

The observed Z is at the centre of the null distribution (calibration r = 0 gives mean
Z = -0.114, sd 0.947).

### 3. Absolute blank rates: chance level on both sides

| | at the tall letter | local baseline (x +- 45) |
|---|---|---|
| above | 0.1436 | 0.1519 |
| below | 0.1418 | 0.1503 |

8.90% of sites have a clear blank above (>= 0.8), 8.82% below; 20.1% have above > below.
Tall letters sit over blanks very slightly *less* often than chance on both sides, so
there is no symmetric alignment hidden by the above-minus-below cancellation.

### 4. Secondary and robustness analyses

| analysis | n | Z | p two-sided |
|---|---|---|---|
| all word starts (not only tall letters) | 12,940 | 0.216 | 0.84 |
| tall sites, repeated word in a neighbour excluded | 6,979 | -0.155 | 0.873 |
| tall sites, trust `auto` excluded | 6,941 | -0.209 | 0.830 |
| tall sites, owner-traced/answered only | 140 | 1.096 | 0.287 |
| distance d = 2 (L-2 vs L+2) | 4,820 | 0.877 | 0.394 |
| distance d = 3 (L-3 vs L+3) | 4,391 | -1.179 | 0.254 |

No local peak at d = 1: the d = 1 value (0.049) is not larger than d = 2 or 3, which is
what genuine line-to-line registration would predict.

**Descenders** (descriptive): when a descender (`y p q`) of the above line overlaps the
band, mean D = -0.073 (n = 1,214) against +0.014 without (n = 6,401); a descender below
gives +0.036 (n = 1,375) against -0.008 (n = 6,240). The two shifts are symmetric and
cancel: they are the geometric fact that descender ink reduces blank presence on its
own side, not a net preference.

**Gap-to-gap** (descriptive): mean distance from a blank centre to the nearest blank
centre is 139.9 px above and 152.5 px below (difference -12.5 px). But the difference is
-10.5 px at d = 2 and -5.4 px at d = 3: a smooth page-level gradient (lines get shorter
towards the paragraph end), not evidence of a special relation with the line above.

### 5. Power calibration

Injected mechanism (whole-line shifts), 1,000 simulations per rate, 199 flips:

| r (fraction of lines optimised) | power (alpha = 0.01) | reject at 0.05 | mean Z | sd Z | mean D |
|---|---|---|---|---|---|
| 0 | 0.006 | 0.041 | -0.114 | 0.947 | -0.0008 |
| 0.05 | 0.197 | 0.430 | 1.804 | 0.885 | 0.0128 |
| 0.10 | 0.876 | 0.967 | 3.485 | 0.726 | 0.0267 |
| 0.25 | **1.000** | 1.000 | 6.444 | 0.418 | 0.0689 |
| 0.50 | 1.000 | 1.000 | 7.939 | 0.221 | 0.1386 |

The r = 0 row is uniform (0.6% rejections at alpha = 0.01). Minimum detectable rate at
80% power: ~0.09 by interpolation, 0.10 verified (0.876). The pre-registered gate
(power >= 0.80 at r = 0.25) is passed with power 1.000. The observed mean D (0.0003) is

======================================================
FILE: wave16/q18/REPORT.md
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


======================================================
FILE: wave16/q20/REPORT.md
# Q20 - Closing the circle-presence association and the line-level hand check
## Methods (summary; full detail in PRE-REGISTRATION.md)

**T1.** A word is "present in sign s" if it occurs in the circular text of any
panel of s. Primary model: presence in both editions (joint strict); secondary:
each edition alone. At the identity assignment we count candidate words per
role and the exact number of complete AT tables (injective assignments, via
partition Mobius inversion). We then enumerate all **2! x 8! = 80 640**
reallocations of sign inventories (names swapped among the two double signs
AR, TA and among the eight single signs) and count those that still admit a
system of distinct representatives (SDR). Controls: the exclusive variant (a
word must appear in exactly the required signs), the 5! local permutation of
the five f72 signs, and 200 random role-set tables of the same sizes evaluated
on 500 sampled reallocations.

**T2.** Per-line features (13): character-bigram conditional entropy, mean word
length, TTR, and the fractions of the 10 most frequent 2-character suffixes.
Leave-one-page-out nearest-neighbour tests; the null permutes `$H` labels
across pages (500 permutations). Pre-chosen folio: f72r (three panels, 10 usable
lines, all `$H=4`).

## Results

### T1 - the circle-presence association is not selective

Joint vocabulary: 730 word types; per sign 35 (LE) to 99 (TA) words present in
both editions.

At the identity assignment (joint model):

| Role | Candidate words |
|---|---|
| T_fle | **1**: `oteos` |
| T_mel | 9: aiin, al, ar, cheol, okal, okeey, otaiin, oteos, otey |
| A_luna | 4: al, ar, oteey, oteos |
| A_merc | 6: air, ar, chey, chy, otey, otoar |
| A_venus | 7: aiin, cheedy, otar, oteey, oteos, otey, oto |

Complete AT tables at identity: **624**. `oteos` occurs in **9 of the 10
signs in both editions** (all but SA); only three ZL words reach 9 or more
signs (`ar` 10, `aiin` 9, `oteos` 9) and `oteos` is first in IT. The T_fle
role is therefore filled by one of the most widespread words of the corpus -
by construction, not by a semantic link.

Reallocation counts (80 640 per model):

| Model | Reallocations keeping a solution | Fraction |
|---|---:|---:|
| Joint strict | 68 256 | **84.6 %** |
| ZL only | 80 640 | 100 % |
| IT only | 70 272 | 87.1 % |
| Codex study (its own extraction/model) | 49 488 | 61.4 % |

Random role-set control (same sizes 4,3,3,2,2): median **93.2 %**, 5th
percentile 77.6 %, 95th percentile 99.8 %, range 69.6-100 %. AT's 84.6 % lies
between the 5th percentile and the median: **it is an ordinary value for an
arbitrary table of these sizes**. The ZL-only result (100 %) shows that with
this corpus the test is vacuous in that edition.

Exclusive variant: **0 complete tables, 0/80 640** reallocations. The version
in which each word must appear only in its role's signs fails outright.

Local f72 control (5! = 120): **120/120** reallocations keep a solution (Codex:
96/120 - their model is stricter), and in **60/120** the association T_fle =
`oteos` is forced (every complete table uses it, and `oteos` is not even a
candidate for another role) - the same 60/120 count as the Codex diagnostic,
despite the other differences.

**Decision (pre-registered rule: selective only if below the random 5th
percentile AND below 25 %): non-selective.** The association is closed as an
evidential route.

### T2 - line-level hand attribution

Page-level baseline (mean features, leave-one-page-out nearest centroid):
accuracy **0.705** versus a permutation null of mean 0.188 (95th percentile
0.268, p = 0.005). Hand labels are strongly recoverable from page aggregates -
but hand is collinear with Currier language and section (H1-3 on A pages,
H4-5 on B pages), so this is not an independent hand signal.

Line level (nearest neighbour among lines of other pages):

| NN set | Same-hand rate | Null mean | Null 95th pct | p |
|---|---:|---:|---:|---:|
| All lines | 0.488 | 0.329 | 0.365 | 0.002 |
| Same Currier language | **0.675** | 0.326 | 0.364 | 0.002 |

The pre-registered signal criterion (above the null 95th percentile and at
least 10 points above chance) is met within the same language (+34.9 points).

f72r (pre-chosen folio, 10 lines): foreign-hand nearest-neighbour rate
**0.60**. Other hand-4 pages (n = 24): mean 0.82, 95th percentile **1.0**,
range 0-1. f72r is not flagged as heterogeneous - it is below the mean.

**Power.** Since the 95th percentile of the comparison distribution is 1.0 and
the statistic is bounded by 1.0, no mixture of foreign-hand lines can exceed
the threshold: the minimal detectable injected fraction does not exist (power
0 for every q <= 1). With 10 usable lines the pre-registered folio test has no
power, whatever the true mixture.

## Verdict on Q20

- **Circle-presence association: CLOSED.** Independently of the Codex study,
  and with a different extraction, the AT table survives in 84.6 % of all sign
  reallocations - no better than an arbitrary table of the same sizes (median
  93.2 %) - and the exclusive version is impossible. The T_fle role is filled
  by `oteos`, a word present in 9/10 signs. The association carries essentially
  no information about sign meaning. Reopening would require what the source
  study itself names: an **external constraint on the function and placement**
  of the text (a documented correspondence that predicts positions or
  contexts, not mere presence), or a passage whose content is independently
  known.
- **Line-level hand verification: NOT CLOSED from text.** Text lines do carry
  hand-linked signal in this corpus (0.675 vs 0.326 within a language), but the
  specific question - attributing lines of one folio to different hands - is
  undecidable from the transcription alone: f72r has only 10 usable lines, the
  pre-registered threshold is unattainable (1.0), and hand labels are confounded
  with language and section. **What is missing:** line-resolved images with an
  independent palaeographic annotation (or a folio with >= 30 lines to give the
  text test any power). This is precisely the "separate graphical verification"
  the source asks for; it cannot be done with text statistics.


======================================================
FILE: wave17/q21-retry/REPORT.md
# Q21 retry - the eight repeated weights and the Voynich zodiac notices
## 4. Results

Summary of [data/h1h2_zodiac.csv](data/h1h2_zodiac.csv), 12 pages x 3 editions:

| Test | ZL3b | IT2a | GC2a |
|---|---:|---:|---:|
| H1 pages with a hit | 0/12 | 0/12 | 0/12 |
| H2 pages with a hit | 0/12 | 0/12 | 0/12 |

**H1 is not merely negative, it is non-instantiable.** The most frequent strict group of a page is at most 7 in IT (f70v2, `ar`), 6 (f72r1, `aiin`), 5 (f72r3 `aiin`, f73r `ar`), and at most 4 in ZL and GC. Under the looser plain reading the maximum is still 7 (IT f70v2, GC f70v2). No unit reaches eight occurrences on any zodiac page, so the eight-dose constraint cannot even be formed there. [data/h3.json](data/h3.json)

**H2 is a genuine negative, not a vacuous one.** Each page had 10-17 candidate X strokes, so solutions were possible. Real text: 0 hits on all 36 pages. Shuffled text (499 within-line shuffles per page, [data/shuffles_zodiac.csv](data/shuffles_zodiac.csv)): 216/5988 hits in ZL (max 133/499 on f72v3, 26.7%), 131/5988 in IT (max 50/499 on f73r), 0 in GC. The real zodiac text thus sits at the bottom of the shuffle distribution everywhere; the nested indicator is satisfied by shuffled text far more often than by the manuscript's zodiac notices. As in study 142's diagnostic, this indicator is ambiguous rather than probative.

**H3**: `lot` does not occur anywhere in ZL, IT or GC - neither as a whole group, nor as the ending of any group (verified by independent grep). No amount+unit pair exists, so no weight can be read from a manual link.


======================================================
FILE: wave17/q25/REPORT.md
# Q25 - f41v pending; a vocabulary associated with figures
## Verdict on Q25

**f41v clause: closed as non-blocking.** The audit shows that keeping f41v
pending is correct but that no rating of f41v can bring study 138 to its
pre-registered minima: the missing item is at least three more subdivided-
leaf faces with readable tops, not f41v's top. A fresh blinded rating is the
only way to score f41v itself and must be pre-registered separately.

**Vocabulary clause: not identifiable with the current label data; Q25
stays open.** The strongest tests on the full label inventory show no
association, and the power analysis bounds what could have been seen. What
is missing, precisely: (i) repeated label forms attached to repeated
instances of the same figure type - the 719 labels are 622 distinct texts,
48 star labels are 48 words, 18 container labels are all different; (ii)
pages where star or zodiac labels co-occur with another figure category, to
separate vocabulary from page style; (iii) a figure taxonomy finer than the
layout qualifiers (two different plants are both Lf); (iv) an external
semantic anchor - a gloss or a name of known value - even for one label;
(v) more secure label-to-figure attachments. A vocabulary associated with
imagined figures remains possible; nothing here refutes it.


======================================================
FILE: wave17/q26/REPORT.md
# Q26 - Attributing a concept to a row: verifying recurrence where the same thing is designated
## 4. Results

### A1 - Law reconstruction (control)

All pre-registered scalars are reproduced **exactly** (relative error 0):
879 rows, 29,973 row occurrences, 51,068 forms, 49,398 / 1,668 / 2 forms with
1 / 2 / 3 rows, total weight 7.63234896456024e17, best-row recovery
0.9823406295322309, single-row mass 0.8045272022806598, row entropy
7.541993706178548 bits, mutual information 7.480150907410385 bits. The
published `prior_rate` 0.030327294565108597 is also reproduced, but it is the
**largest row marginal**, not a collision rate.

### A2 - Row-collision baseline

| quantity | value |
|---|---|
| row collision c = Σ p_r² (two draws from the same row) | **0.010381** |
| effective rows 1/c | **96.3** |
| word-pair share probability (≥ 1 common row) | **0.012329** |
| max row marginal (published `prior_rate`) | 0.030327 |

The row posterior is nearly deterministic given a form (98.2% best-row
recovery, 0.062 bits remaining), but the row→form map is diffuse: about 96
effective rows, and two independent words share a row only ~1.2% of the time.
A shared row between two occurrences is therefore a specific event, and one
pre-certified pair sharing a row would give a one-sided p = c = 0.010 (two
pairs: 1.1e-4).

### A3 - Recurrence on the 19 published label-target pairs (IT edition)

- 17 of the 19 labels are **outside** the row model (no row at all).
- The 2 in-model labels are `okam` (row `o||k|m`) and `opchor` (row `o||p|r`).
- For both, **no word on the nominated target page contains the label's row**
  (expected λ = 0 for each), so `P(M ≥ 1 | null) = 0` and the observed
  `M = 0` has a likelihood ratio of 1: it is equally predicted if the pairs
  are true or false. The statistic is degenerate - the row simply never occurs
  on those pages.
- The pre-registered decision rule, applied mechanically, returns
  "informative negative" because it used `P(M ≥ 1 | null) ≤ 0.05`. That rule is
  mis-oriented for this configuration: when `P(M ≥ 1) = 0` the observation
  `M = 0` is forced under both hypotheses and is **not** evidence. The
  conservative and correct reading, adopted here and stated as a post-hoc
  correction of the rule's interpretation (not as a new test), is
  **uninformative**.
- The ZL edition gives the same descriptive picture: the same 2 in-model
  labels, 0 nominated-page matches, the same 2 competitor pages.

### A4 - Off-target intersections (descriptive)

For the 2 in-model labels over their competitor pages: expected number of
labels with at least one intersection = **1.0**; observed = **1** (`opchor`
on f51r and f96v); central 95% interval [0, 2]. The intersections are exactly
what chance predicts - and they are forced: `opchor`'s row occurs on those
pages, so `P(any hit) = 1` for it. They are not evidence of a concept link;
they are the multiple-candidate problem named by study 136.

### A5 - What would be needed (design statement)

With c = 0.0104: one pre-certified pair sharing a row gives p = 0.010; two give
p = 1.1e-4; the number of verified pairs for 80% power (half of them true) is
**2**. The recurrence criterion is thus statistically achievable with a
handful of certified pairs - it is not an impossible test.

### Controls

| control | result |
|---|---|
| C1 calibration (100,000 independent pairs) | share rate 0.01208 vs exact 0.01233: z = -0.71, **pass**; vs c = 0.01038: z = 5.30, fail - explained by multi-row forms (c ignores them) |
| C2 positive control (1,000 same-row pairs) | 0 failures, **pass** |
| C3 published `row_n` column | reproduced (2 labels with 1 row, signatures identical; 17 with 0), **pass** |
| C4 Monte-Carlo vs analytic P0 | 1.0 vs 1.0 for both labels, agrees |


======================================================
FILE: wave17/q30/REPORT.md
# Q30 - Does the directed-assembly test evaluate more complex programs?
## Results

All values are in `data/summary.csv` and `data/results_*.json`; Z threshold
2.326; net rate per 1000 opportunities.

| Condition | Program | Detected | Median Z | Median net rate |
|---|---|---:|---:|---:|
| NEG | none (base) | 0/20 | -0.57 | -0.44 |
| SPLICE-10 | two-source, same row, adjacent, exact, 10% | **20/20** | 5.87 | +13.35 |
| SPLICE-2 | as above, 2% | **20/20** | 3.11 | +2.89 |
| SPLICE-0.5 | as above, 0.5% | 0/20 | 0.50 | +0.42 |
| SPLICE-EDIT20 | 10%, 20% per-char edits | **20/20** | 4.14 | +4.04 |
| SPLICE-EDIT50 | 10%, 50% per-char edits | 0/20 | 0.32 | +0.23 |
| SPLICE-FARPAIR | second donor 2-4 words away | 0/20 | -1.36 | -1.18 |
| SPLICE-TWOLINE | donors in two different rows | 0/20 | -0.01 | -0.01 |
| WHOLEWORD-10 | single donor copied whole | 0/20 | -0.30 | -0.24 |
| TIMM as-is | timm_schinner caricature | 0/20 | -0.07 | -0.02 |
| TIMM + SPLICE-10 | measurement check | **20/20** | 5.67 | +12.16 |
| SCHWARTZ as-is | Schwartz procedure | 0/20 | -0.76 | -0.64 |
| SCHWARTZ + SPLICE-10 | measurement check | **20/20** | 5.52 | +11.77 |
| LFCUT as-is | line-filling packing | 0/20 | 0.34 | +0.32 |
| LFCUT + SPLICE-10 | measurement check | **20/20** | 5.27 | +12.43 |

Implementation check: reversing the line order of a SPLICE-10 corpus gives
Z = -5.797870130897672 against Z = +5.797870130897673, |sum| = 8.9e-16
(`data/impl_check.json`).


======================================================
FILE: wave17/q31/REPORT.md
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


======================================================
FILE: wave17/q33/REPORT.md
# Q33 - A rule that treats line ends and predicts elsewhere the reading of ambiguous signs
## Results

### 0. Baseline replication (pipeline check, B6)

| corpus | V (10x5) | NMI | last-vs-middle V | mean length last / middle |
|---|---|---|---|---|
| ZL | **0.1127** (B6 0.1127) | **0.0117** (B6 0.0117) | 0.2276 (B6 0.228) | 4.69 / 4.95 |
| IT | **0.1214** (B6 0.1214) | **0.0134** (B6 0.0134) | 0.2489 (B6 0.249) | 4.64 / 5.06 |

The parser and the statistics reproduce B6 exactly. `am` sits in B6's `other` class;
473 of the 649 `am` tokens on n>=5 lines are line-final (72.9%), independently
reproducing B6's 473/649.

### 1. C1 - the line-end register is a line-end, not a paragraph-end, effect

| corpus | V_excl | OR_am_excl | OR_am_pf | verdict |
|---|---|---|---|---|
| ZL | **0.2440** | **29.74** | 0.442 | **line-end** |
| IT | **0.2639** | **28.93** | 0.515 | **line-end** |

Restricting to lines that are not paragraph-final leaves a register stronger than
the full B6 one (0.244 vs 0.228 last-vs-middle). Paragraph-final last words are, if
anything, *less* likely to end in `am` than other line-final words (OR 0.44 / 0.51).
So the `am` excess belongs to line ends, not to paragraph ends - the opposite of a
paragraph-end confound. The dedicated table (ZL): `am` 34 / 439 / 103 at
paragraph-final last / other last / middle vs rest 473 / 2,666 / 18,677.

### 2. C2 - the line-final `am` inventory is largely shared

| corpus | am tokens at last | f observed | null mean | p(low) | verdict |
|---|---|---|---|---|---|
| ZL | 496 | 0.617 | 0.670 | 0.018 | shared inventory (threshold not met) |
| IT | 497 | 0.618 | 0.677 | 0.007 | distinct inventory (threshold met) |

The direction is the same in both transcriptions - line-final `am` types are
slightly less likely to occur inside lines than a random redistribution of the same
`am` types would give - but the effect is small (about 0.05-0.06 below the null) and
crosses the pre-registered p <= 0.01 only in IT. Top types are the same on both
sides: line-final `am, dam, otam, qokam, okam, ram, cham, oram...`, interior
`dam, otam, am, okam, cham, ytam...`. Interpretation: about 62% of line-final `am`
tokens have a type that also occurs elsewhere, so this is mostly one vocabulary under
a positional skew, with at most a mild type specialisation that is not robust.

### 3. C3 - line-final words are not truncated forms

| corpus | D | null mean | p(upper) | verdict |
|---|---|---|---|---|
| ZL | **-0.162** | -0.002 | 1.000 | not truncated |
| IT | **-0.158** | -0.002 | 1.000 | not truncated |

At every length, line-final words are *less* often proper prefixes of longer corpus
types than middle words of the same length (ZL length 4: 0.548 vs 0.890; length 5:
0.509 vs 0.718; length 6: 0.190 vs 0.333). The line-final shortening seen in B6
(4.69 vs 4.95 letters) is therefore not abbreviation by truncation of an otherwise
longer word. A line-end convention based on simple truncation would predict the
opposite sign and is not supported.

### 4. C4 - line-final signs are only slightly less stable between transcriptions

| pairs | sim last | sim middle | exact last | exact middle | D4 | p(lower) | verdict |
|---|---|---|---|---|---|---|---|
| 4,028 last / 25,782 middle | 0.937 | 0.961 | 85.2% | 90.8% | **-0.024** | 0.001 | no line-end-specific ambiguity (below the -0.05 threshold) |

The last token differs slightly more often between ZL and IT than middle tokens
(exact match -5.6 points), and the difference is statistically detectable, but it is
less than half the pre-registered effect size. Mean (|IT| - |ZL|) is -0.002 at the
last token against +0.044 in middle positions: the transcriptions disagree about
mid-line length, not about line-final length. The two transcriptions do not show the
line end as a zone of dramatically higher sign ambiguity.

### 5. E1 (exploratory) - the "internal rhyme" is position-dependent, not evidence

| target | rhyme-1 observed / null mean | rhyme-2 observed / null mean |
|---|---|---|
| last word, ZL | 0.682 / 0.612 | 0.380 / 0.493 |
| penultimate, ZL | 0.646 / 0.569 | 0.539 / 0.454 |
| last word, IT | 0.682 / 0.606 | 0.375 / 0.496 |
| penultimate, IT | 0.645 / 0.563 | 0.544 / 0.456 |

The coarse suffix-class rhyme at the last word is above the shuffle null, but its
decomposition shows why: for the catch-all class `other` it is 0.416 vs 0.252, while
## Verdict on Q33

**Q33 is not closed by the data.** By the source's own criterion a closure needs a
candidate rule that (a) was fixed before new passages, (b) says where to expect K,
(c) treats line ends, (d) predicts grammatical forms in an independent passage
without choosing the sound from the meaning. No such rule exists, and none can be
built from text statistics alone: the manuscript still has no sign value.

What the data now establish about the prerequisites:

1. **R1 is a genuine, non-trivial obligation.** The line-end register is real,
   replicates in IT, and is not a paragraph-end artefact (C1) nor packing mechanics
   (H1). It is not explained by truncation (C3), and line-final `am` is mostly the
   same vocabulary as interior `am` (C2). A rule must therefore specify a
   *position-conditioned reading of the same signs*, not a separate line-end
   alphabet or a simple abbreviation convention.
2. **R2 cannot even be posed yet.** Without sign values there is nothing to predict
   elsewhere. The only measurable prerequisite - whether line-final signs are more ambiguous between independent transcribers - gives a small effect below the pre-registered size (C4).
3. **R3 is confirmed.** The strongest line-final ending (`am`, OR ~30 vs middle) is
   exactly a last-word effect, and the internal rhyme is an anti-rhyme at that
   position (E1): neither is a key.

**Exactly what is missing:** a fixed sign-value hypothesis (in particular a
productive K rule stating where K is expected), an explicit line-end/abbreviation
convention declared before new passages, and an independent passage or aligned gloss
with known reading on which the rule's predictions can be checked without choosing
the sound from the meaning. The two public transcriptions cannot supply sign values;
they only bound how ambiguous signs are.


======================================================
FILE: wave18/q34/REPORT.md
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

======================================================
FILE: wave18/q35/REPORT.md
# Q35 - Stroke grouping and the escape clauses of study 128
## T5 - Sensitivity of the 128 conclusion to grouping

From study 128's own table (equal-choice model, at most two signs per value):
Reddy B 43 faces: grouped 26; IT grouped P0: 26; ZL grouped P0: 28; IT
character-by-character P0: 20; ZL character-by-character P0: **22**. The
headline "22 values with at most two equiprobable signs per value fails" is
established on Reddy (26) and survives grouping there; on ZL the ungrouped
reading needs exactly 22, the excluded number. Their conclusion is thus
grouping-dependent in exactly the way Q35 says, and they say so themselves.

## Verdict

**Q35 cannot be closed positively from text alone; the text-only part closes
negatively.**

- (a) Escape clauses. *Position*: established as real - the realization of the
  c-family, sh and ee/eee depends on position (p < 1e-4), ii/iii does not.
  *Neighbouring value* and *abbreviation convention*: not decidable from text
  alone, because both presuppose a reading (what a sign is worth, what a word
  abbreviates); no word has a verified meaning. This is not a lack of data but
  a lack of a key.
- (b) Stroke grouping. No text-only statistic can justify it independently:
  (i) for composites whose continuation is forced (`ct`->h 100% in ZL, cp, cf),
  atomic and split representations generate identical strings - observational
  equivalence; (ii) model selection over segmentations is not specific (the
  `ok` control is "GROUPED"); (iii) the available cross-convention witness
  (v101) is neither complete nor demonstrably independent.

What is missing, and what would close it: (1) stroke-level palaeography on the
parchment (Yale IIIF images), which decides what a stroke is; (2) a
provenance-documented transcription independent of EVA; (3) a validated key,
which would turn "value" and "abbreviation" from untestable clauses into
testable ones. Until one of these exists, further text-only work can only add
model-relative preferences, not identification.


======================================================
FILE: wave18/q36/REPORT.md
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


======================================================
FILE: wave18/q37/REPORT.md
# Q37 - Letters of known value from non-parallel texts, verified without tuning on the sequence
## Results

### T1 - frozen transfer from A to B

| run | char accuracy | token accuracy | LM nats/letter |
|---|---:|---:|---:|
| frozen key from A (2 restarts, best) | **0.2277** | **0.0359** | -2.8377 |
| tuned on B (C2 published, eval) | 0.2278 | 0.0355 | -2.8377 |

No usable transfer (pre-registered bar: partial signal at char >= 0.33; validation at
token >= 0.60 and char >= 0.80). The frozen key lands within 0.0001 of C2's tuned
number: the recovered mapping is a frequency-like attractor, not a key.

### T2 - tuning inflation

Delta = char = **-0.0002** (token accuracy identical). The pre-registered P2
(Delta >= 0.05) is **refuted**: tuning the key on the very sequence it is verified on
buys nothing here. The S126 worry (a key tuned on its verification sequence) is not
what fails on this control - the homophonic mapping itself is (C2: even true
segmentation reaches only 0.052 token accuracy).

### T3 - oracle staircase (letters of known value)

| k known letters | clamped atoms / 333 | char acc | token acc |
|---:|---:|---:|---:|
| 0 | 0 | 0.1272 | 0.0298 |
| 3 (e,i,u) | 42 | 0.2970 | 0.1739 |
| 6 | 80 | 0.4461 | 0.3258 |
| 9 | 112 | 0.5520 | 0.4374 |
| 12 | 148 | 0.6146 | 0.4992 |
| 17 | 219 | 0.6954 | 0.5944 |
| 23 (= all 22 present letters) | 284 | 0.7184 | 0.6222 |

k* (char >= 0.80) = **none**; k** (token >= 0.60) = **only at the top** (0.6222 at
k = 23; 0.5944 at 17). P3 (k* > 12 and k** > 12) is **confirmed** in the
pre-registered model. The effective alphabet observed in the truth is 22 letters
(z does not occur in Gellius), not the 23 of the registered upper bound; k = 23
therefore means "all letters known". The k = 0 row (char 0.127) uses one
frequency-initialised restart, while T1 keeps the best of two restarts (the random
restart reached 0.228): at k = 0 the result has large restart variance.

The ceiling at k = 23 is a limitation of the atom model, not of the protocol: 43 glyph
strings are associated with more than one letter because the model identifies a
prefix glyph and a suffix glyph with the same string, so 49 atoms cannot be clamped
even with every letter known.

**Exploratory diagnostic (not pre-registered, added after the confirmatory results;
it cannot change any verdict).** Re-running the same staircase with *position-aware*
atom identity (a prefix glyph and a suffix glyph of the same string are different
atoms; 11 multi-letter atoms remain instead of 43):

| k | 12 | 17 | 23 |
|---|---:|---:|---:|
| char accuracy | 0.813 | 0.912 | 0.939 |
| token accuracy | 0.723 | 0.868 | 0.908 |

With the better atom model the C2 bar (token >= 0.60, char >= 0.80) is already met at
k = 12, i.e. slightly more than half of the 22-letter alphabet. The exact crossing is
therefore **model-dependent**; the robust statement across both models is that **on
the order of half of the alphabet, and not a handful of letters, must be known
externally before held-out verification is informative.**

### T4 - acceptance without truth

| k | candidate rank / 21 | margin (nats/letter) | valid |
|---:|---:|---:|---|
| 0 | 1 | +0.011 | no |
| 6 | 3 | -0.054 | no |
| 12 | 5 | -0.067 | no |
| 17 | 8 | -0.031 | no |

P4 was "invalid at 0, valid at 17": the first half is confirmed, the second is
**refuted**. The LM score does not identify the candidate key even when 17 of 22
letters are externally known; several decoys decode B with a better Latin score. In
this control the accept/reject stage A has no power - LM likelihood is not a
substitute for truth.

### V1 - the S126 invariant on the Voynich

| corpus | words | signs | M (= top-sign share, study statistic) | words with any repeated sign | fixed-key violations | violations under a position-parity decoy |
|---|---:|---:|---:|---:|---:|---:|
## Verdict on Q37

- **Repo state**: open. **Our status after this wave**: partial, documented negative
  for the manuscript - the protocol's requirements are quantified, the missing piece
  is identified (external known-value letters), and no text-only route to it exists.
- What would reopen it: an external anchor (a datable gloss, a bilingual, a named
  alphabet, or an illustrated model identified on external evidence) giving verified
  values for on the order of half or more of the signs, plus an acceptance criterion
  that beats LM score.


======================================================
FILE: wave18/q39/REPORT.md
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


======================================================
FILE: wave18/q40/REPORT.md
# Q40 - Marks on the lines and reserved elements

======================================================
FILE: wave19/q42/REPORT.md
# Q42 - The exact 2016 Hebrew entry and anagram-free prediction - REPORT
## Conclusion

Q42 is **closed negatively for the prediction requirement** and **answered for
the 2016 entry**: the entry is identified, the discrepancy is one letter plus a
mirrored presentation, and the letter is best explained as a correction, not
as a second reading. A one-letter correction does not produce a predictive
key, as the Codex study anticipated and as the pre-registered test confirms.


======================================================
FILE: wave19/q43/REPORT.md
# Q43 - A lengths-only lead cannot become a reading (S115)
## Results

### A. No orientation convention yields a reading

| transcription | matching comma vectors | occurrences / distinct / repeated forms | C_min over 1,024 orientations | orientations with 0 conflicts | readings forced for shedy (best orientation) |
|---|---|---|---|---|---|
| ZL | 1 of 8 | 63 / 48 / 10 | **10** | **0** | ejus, idem, lacrymas, non, variis (5) |
| IT | 1 of 1 | 63 / 47 / 10 | **10** | **0** | capitis, ejus, idem, lacrymas, non, variis (6) |

Every repeated form (10 in each transcription) is conflicted under the best convention, and
no orientation avoids conflicts. The minimum is not an artefact of the statistic: with a
simple substitution of the same verses, C_min = 0 in 100/100 trials, and a deliberately
merged token is detected (C_min >= 1) in 100/100 trials.

### B. The 10-line length coincidence is chance-level (pre-registered null)

200 within-notice verse permutations; observed counts against the null:

| scan | edition | variant | observed | null mean (sd) | null max | p |
|---|---|---|---|---|---|---|
| all 10-line windows | ZL | exact | 0 | 0.315 (0.571) | 3 | 1.000 |
| all 10-line windows | ZL | within ranges | 1 | 3.585 (2.339) | 14 | 0.965 |
| all 10-line windows | IT | exact = within | 1 | 0.325 (0.599) | 3 | 0.269 |
| S115 scan (18 lines, 1,052 starts) | ZL | exact | 0 | 0.130 (0.391) | 3 | 1.000 |
| S115 scan (18 lines, 1,052 starts) | ZL | within ranges | 1 | 1.255 (1.187) | 9 | 0.731 |
| S115 scan (18 lines, 1,052 starts) | IT | exact = within | 1 | 0.115 (0.349) | 2 | 0.109 |

The single 10-line match is what chance produces at this number of comparisons: no p-value
is below 0.05, and in the most generous ZL variant the observed count is *below* the null
mean. The repo explicitly declined to infer a chance probability for this match; this is the
missing calibration. (Exploratory, not pre-registered: a manuscript-side null that shuffles
line lengths within each face gives p = 1.0 for ZL and p = 0.055 for IT - still not
significant, and significance would not create a reading.)

### C. How many conventions match

| lines | ZL commas / vectors / matching | IT commas / vectors / matching |
|---|---|---|
| f84v.23-32 vs verses 441-450 | 3 / 8 / **1** | 0 / 1 / **1** |
| f84v.23-40 vs verses 441-452 | 7 / 128 / **0** | 0 / 1 / **0** |

In ZL the 10-line match needs exactly one of the eight comma vectors; in IT no choice is
needed. Extending to 12 lines, no convention matches at all (the match dies at line 11:
f84v.33 has 8 groups against 6 words, and ten.csv records the same failure). A further
length match reappears at f84v.40 against verse 458 - length coincidences recur.

At a fixed pair of starts, the conventions the protocol itself leaves free (per-line
reversal, 2^12, and comma segmentation, 2^7) already span 524,288 alignment variants; over
the S115 scan (1,052 x 1,086 ZL windows) that is of order 6 x 10^11. This is the "several
conventions after the fact" space in numbers.

### D. Link with our waves

- **H2 (length control).** Conditioning on the exact lengths of adjacent words leaves 0.1595
  of the 0.1857 bits of glyph-boundary dependence in ZL (r = 0.859, 14% explained,
  p = 0.005): NOT LENGTH-MEDIATED, replicated in IT. Adjacent word lengths are only weakly
  chained (Delta = 0.019 bits vs 0.006 in Latin). A lead that keeps only lengths keeps the
  weakest channel of the text.
- **H1 (line filling).** Length-based packing reproduces neither the line-final register nor
  the boundary MI; the line-final profile shows no single length direction.

## Verdict

**Q43 is CLOSED as a methodological principle, with a stronger conclusion than S115's own.**

1. The one length-only candidate in the whole manuscript is not statistically special
   (p = 0.11-1.0 against a within-notice null; in the S115 scan the null mean is 0.1-0.3
   matches against 1 observed, and across all variants 0-3.6).
2. Even granting it, no reading exists: over all 1,024 per-line orientation conventions and
   all length-matching segmentations, at least 10 repeated forms must read two different
   Latin words in both transcriptions; zero conventions avoid it.
3. The match itself is convention-dependent in ZL (1 of 8 comma vectors) and evaporates at
   12 lines (0 of 128).

What is missing, and why no further progress is possible from text alone: to turn a
length-only lead into a reading one must fix, independently of the data, which word a
repeated group may read - i.e. an external key, a second copy, or a gloss. The text itself
cannot supply it: any rule flexible enough to absorb the 10 conflicts (a polyvalent group)
stops making predictions, which is exactly the "chooses several conventions after the fact"
case. The S115 replay on the real MS.458 copy shows the same ceiling from the other side:
even when the underlying text *is* the edition, the method recovers only 6 overlapping
windows after review. No additional computation on the Voynich text can change this;
only an external witness can reopen the lead.


======================================================
FILE: wave19/q44/REPORT.md
# REPORT - Q44: intercalary cycle or regular spacing in the red centres of f103r
## 5. Results

### E0 - the two explanations are the same object

| Family | Count |
|---|---:|
| all 7-subsets of 19 | 50 388 |
| maximally even (quota) | **19** |
| rotations of the Metonic set | **19** |
| rotations of the observed set | **19** |

The three families are identical. The probability that a random 7-subset is maximally even is
19/50 388 = 3.8e-4. But both rival explanations *generate* maximally even sets by construction: the
Metonic intercalation is quasi-regular, and an even-spacing painter produces exactly this family. The
striking pattern therefore supports neither side; **positions can only be distinguished by the phase**,
the choice of which star is year 1.

### T1 - writing-order calendar phase

| Statistic | Value |
|---|---:|
| matches of observed with Metonic, year 1 at top | 3 / 7 |
| null distribution of matches over 19 rotations | 0,0,0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7 |
| one-sided p | 0.474 |
| positive control (observed := Metonic) | 7, p = 1/19 |

No support for the conventional phase. The observed value 3 is almost the expectation of a random
phase (7x7/19 = 2.58). Secondary and **post hoc**, reading upward gives 6/7 (p = 0.158); a free phase
always gives 7/7 and is not evidence.

### T2 - physical-spacing phase

| Test | Result |
|---|---|
| T2a RMS(observed) | 50.70, rank 9/19, p = 0.474 |
| T2a best rotation | {2,5,8,10,13,16,18}, RMS 18.16 |
| T2b y-optimal 7-subset of all 50 388 | {1,3,5,7,9,11,13} (pure alternation), RMS 12.88 |
| T2b observed | not the optimum; 1.0 percentile of RMS |
| T2c line-space | rank 13/19, p = 0.684 |
| C1 permuted geometry | mean rank 9.98 (uniform: 10), P(rank = 1) = 0.051 |

The observed phase is not the one that makes the marks evenly spaced along the margin. The 1 %
percentile of T2b is explained by the rank-evenness that both hypotheses already share (the y
coordinates increase roughly with rank); the fair conditional test is T2a, and it is null. The
calendar's phase is typical, the spacing phase is not chosen. Pure alternation, not the observed
set, is the most y-even 7-subset.

### T3 - star shape

Two-way table (points 7 vs 8, excluding the single 6-point star): [[5, 1], [5, 7]]; Fisher two-sided
p = 0.152. Mean points red 7.00 vs clear 7.58; permutation p = 0.056; Spearman(points, rank)
rho = 0.048, p = 0.846. No shape anchor (and no shape effect to explain either).

### T4 - text structure

| Feature | Red mean | Clear mean | U | exact p |
|---|---:|---:|---:|---:|
| lines per unit | 3.14 | 2.67 | 54.5 | 0.340 |
| words per unit | 31.7 | 25.8 | 52.0 | 0.432 |

No association at Bonferroni alpha 0.025. The text after a red star is slightly longer, but well
within chance with 7 red units.

### T5 - continuation on other pages

304 stars on 22 pages (excluding f103r), 19 phases, both directions:

| Model | Colour mismatches |
|---|---:|
| one continuous Metonic phase, best of 19 phases and two directions | 144 |
| phase reset at each page | 98 |
| strict alternation, free start per page | **32** |

The multi-page calendar is rejected by the pre-registered rule (both > 2 x alternation). 17 of the
22 other pages match alternation exactly. Only two pages have 19 stars: f103r (7 red) and f111v
(10 red, strict alternation).

### T6 - the red count

| Rule | P(k = 7 on n = 19) |
|---|---:|

======================================================
FILE: wave19/q45/REPORT.md
# REPORT - Q45 independent reading
## Results (numbers)

### 1. Route audit (`data/audit.json`)

22 routes: **VAL 0, STP 2, BND 2, NAR 9, NEG 4, MIS 5**. Ten routes could in principle produce I*
(T1, T2, T3, T9, X1, X3, X4, X5, X6, X7); **0 of them is available**. No I*-capable route is untested
and runnable with the data at hand.

**Verdict under the pre-registered rule: Q45 is NEGATIVE_BLOCKED** - no independent reading is
obtainable from the known route record, and every remaining route needs something outside the text.
This closes, negatively, the `partial` status the open-questions map currently gives Q45.

### 2. What the stopped and bounded routes establish

- **T1 hidden-key reader / solver - STOPPED.** Study 101 calibrated two hidden-key readers on Latin and
  Italian passages in a known correspondence: they identify the hidden permutation on **24/40** (Latin)
  and **27/40** (Italian) positions, against a required **32/40**, and on cross-language pairs they give
  0/40 recoveries (40/40 score improvements, none sufficient). Our own unsupervised solver (C2) on a
  Naibbe homophonic encipherment of Latin reaches **0.035 token accuracy / 0.228 character accuracy**
  against pre-registered bars of 0.60 / 0.80; per its own pre-registration it was **not applied** to the
  manuscript. No reader in this class is validated.
- **T9 alphabet permutation between line sets - BOUNDED.** Study 101 proves that for 70 IT line pairs
  of hand 1 (1,349 signs per side), any fixed-point-free permutation scores at most **26,669** meetings
  against **32,537** for the identity; 32 of 36 groupings give the same inequality. A strict rotation is
  also impossible for forms covering **26,543 of 29,814** grouped signs. This excludes a class of
  "the first sign changes the line alphabet" readings; it does not exclude every cipher.
- **T3 faithful literal copy of a single source - BOUNDED.** Studies 102-108 find **0** possible
  segmentations on 3,975 lines in each Currier class for a same-group-same-word source text (913 lines
  even after removing four contested lines), and no studied book works as the source.
- **T2 table reconstruction - NAR.** For a common script across the two Currier classes exactly
  **600** entries are needed (a 200+200 solution exists); at 138 per role at least **265** separations
  are required and 266 suffice. This bounds the cost of a cipher hypothesis and demonstrates no
  reading value for any table.
- **X3 published claims - STOPPED.** E2 reviewed the 2024-2026 literature; E3 replicated three findings
  of the parallel repo (two replicated, one - the line-final `-dy` claim - not as stated). No published
  key survives known-key controls.

### 3. What the statistics-only routes establish

- **T4 language identification / T5 grammar (our B1, B5, B6, G2, F0).** The text has real structure:
  position grammar (line Cramer V 0.11, paragraph-initial gallows OR 48.5), section vocabularies that
  replicate across transcriptions (205 ZL-significant words, 183 replicated in IT), and a suffix-class
  transition matrix whose asymmetry excess sits in the natural-language band (ZL +0.023, Latin +0.027,
  Italian +0.033; TIMM generator -0.006, shuffled control +0.002, Naibbe cipher +0.013). But G2's own conclusion is that the
  evidence is weak: two of four measures are saturated and the fourth is overfitting-dominated; and F0
  finds **no family established or refuted** among natural language, conlang, verbose cipher, hoax,
  shorthand and glossolalia. None of this supplies interpreted units.
- **T6 cipher/generator families (C7, E1).** Seven families tested; none reproduces the anomaly
  profile (position NMI best 0.0019 vs 0.0226; within-line dependency Naibbe 0.004 vs 0.180 bits).
- **T7 segmentation (B1, Q63).** Even the input is not stable: ZL and IT agree exactly on only
  **47.5%** of 5,214 paired lines (52.6% lenient; permutation control 2.05%), and 52.5% of
  token-count differences are pure regrouping.
- **Internal anchors I1-I6.** Labels repeat at or below chance (R = 55 vs null 58.88, p = 0.9993), no
  cross-diagram key token and no month-name encoding (B2, B3, B4); section registers and the Currier
  A/B split are structure without meanings (B5, D4: k=2 ARI 0.857 but the BIC-best k=6 solution has ARI
  0.294, 47th percentile of a structureless null, and tracks sections, not hands); ink, marginalia and
  page order give production facts only (D2, A3, D3).

### 4. Coverage exhibit (`data/coverage.csv`, `data/repeat_profile.csv`)

Train half -> test half, token/type/bigram/char-4gram coverage:

| corpus | split | token cov | type cov | bigram cov | char4 cov |
|---|---|---:|---:|---:|---:|
| ZL | S-A interleaved | 0.829 | 0.396 | 0.179 | 0.979 |
| ZL | S-B contiguous | 0.800 | 0.329 | 0.146 | 0.977 |
| IT | S-A interleaved | 0.824 | 0.398 | 0.172 | 0.979 |
| IT | S-B contiguous | 0.794 | 0.329 | 0.135 | 0.978 |
| Latin | S-A interleaved | 0.769 | 0.455 | 0.158 | 0.960 |
| Latin | S-B contiguous | 0.720 | 0.394 | 0.135 | 0.947 |
| Italian (size-matched to ZL) | S-A interleaved | 0.798 | 0.404 | 0.249 | 0.960 |
| Italian (size-matched to ZL) | S-B contiguous | 0.749 | 0.298 | 0.176 | 0.957 |

Repeatability profile (full corpora): ZL has 7,022 types, 68.0% singletons, 86.3% of occurrences in
types repeated >= 2 times and 68.9% in types repeated >= 10 times; Latin 5,687 types, 60.8% singletons,
83.2% / 52.1%. Italian size-matched is 65.9% singletons, 84.6% / 62.4%.

**Honest reading: this is a negative result for any "Voynich is specially sparse" argument.** At
comparable size the manuscript's word-level extrapolation burden is ordinary - slightly worse than
Latin on type coverage, within the Italian range - and only the character level is well covered (98%).
The exhibit supports a general point, not a Voynich-specific one: a rule fixed on half of any

======================================================
FILE: wave19/q46/REPORT.md
# REPORT - Q46: restart conditions after the S101 stop
## Results

### Part A - audit of the three conditions

| condition | what the record establishes | what is missing | can the text supply it? |
|---|---|---|---|
| **C1 illustrated model** | Images exist (Yale IIIF manifest in shared data). Label work found no verified vocabulary: B2 zodiac month names are not encoded; B3/B4 registers give no concept assignment. Codex S90 tested 64 related-manuscript proposals, all failed. D3 handles page order without pigment transfer. | An actual externally identified model (a related illustrated manuscript, identified without Voynich words) and a prediction of hidden details. | **No.** Identification is art-historical, comparative, and needs the images and external corpora. The text can only check the prediction once the model exists. |
| **C2 datable aligned gloss** | Q09: naive alignment (L1) "succeeds" on unrelated text in 100 % of replicates; corrected in-sample (L2) is calibrated but predicts nothing; only held-out prediction with a frozen mapping (L3) is decisive. Power table: a 70 %-accurate binary reader needs 13 predictions at p0 = 1/4, alpha = 0.01. A1-A4 mapped the documentary chain and archives; no gloss, bilingual or key exists. Q37: no letter of known value exists. | An actual datable document with an established hand and alignment. | **No.** "Datable" is provenance, and a gloss is external text aligned to the manuscript by definition. No statistic of the Voynich text produces it. |
| **C3 reader** | C2: unsupervised Naibbe solver 0.228 char / 0.035 token accuracy against 0.80 / 0.60 - not validated, not applied to ZL. Q37: a held-out reader needs known values for more than half the signs; none exist. Q54: HMM homophone reader powerless (10.7 % exact letters against a 50 % gate). Codex S127: word-order key 62.94 / 52.35 / 10.34 % against announced minima 75 / 55 / 12 %, and fails on the 23 following pages. | A reader that passes recovery on a known cipher of a plausible class, plus the abstention property. | **Partly.** Calibration on control ciphers (Naibbe) is text-side work, and it is exactly where the record is negative so far. The hidden keys of the manuscript itself are not available for training. |

### Part B - the abstention battery

Full per-replicate data in `data/results.json`; 100 replicates, 99 permutations per condition, L = 300, delta = 30.

| witness | p_L3 < 0.05 | CP95 exact | median held-out match | P(p_L3 <= 0.01) | L1 rate | L2 rate |
|---|---:|---|---:|---:|---:|---:|
| null_real (ZL span) | 4/100 | [0.011, 0.099] | 0.250 | 0.01 | 1.00 | 0.05 |
| null_shuffled | 0/100 | [0.000, 0.036] | 0.240 | 0.00 | 1.00 | 0.02 |
| adv_words | 4/100 | [0.011, 0.099] | 0.233 | 0.01 | 1.00 | 0.05 |
| adv_markov | 5/100 | [0.016, 0.113] | 0.240 | 0.01 | 1.00 | 0.06 |
| adv_timm | 1/100 | [0.000, 0.055] | 0.227 | 0.00 | 1.00 | 0.04 |
| true_sub (control) | 95/100 | [0.887, 0.984] | 0.973 | 0.95 | 1.00 | 1.00 |
| true_naibbe (descriptive) | 0/100 | [0.000, 0.036] | 0.767 | 0.00 | 1.00 | 0.78 |

**Pre-registered verdicts.** H1 (nulls calibrated): met, 4 % and 0 %. H2 (abstention on the three new adversaries): met, 4 %, 5 % and 1 % - the point estimates are all at or below the 10 % bound; the exact upper confidence bound for adv_markov is 11.3 %, so a true rate slightly above 10 % is not excluded for that one witness. H3 (power on the positive control): met, 95 % against a 80 % requirement. The abstention clause of S101's third condition is therefore **operational at the alignment level** for this battery.

**The raw-match lesson.** On the Naibbe witness - a true key - the frozen mapping predicts 76.7 % of held-out gloss letters (chance 5 %), yet its permutation p-value is not significant (median 0.2, 0/100 below 0.05): permuting the signs preserves their frequencies, and a fixed mapping that merely matches the most frequent homophone of each letter transfers equally well to the permutation. A held-out match percentage alone is never evidence; only the calibrated p is. This is Q09's P5 result extended to a real cipher.

**What the battery does not show.** It does not show that any reader recovers a homophonic key: the true-key Naibbe witness is not detected by this gate at all, consistent with C2 (calibration failed) and Q37 (needs known values for more than half the signs). The abstention property is satisfied precisely because the gate is conservative and substitution-shaped; a reader able to recover Naibbe-like keys would have to be a different, stronger machine.


======================================================
FILE: wave19/q47/REPORT.md
# Q47 - Restart conditions after the S89 stop: a triage audit
## 3. Results

### 3.1 C1 - independent attested correspondence: **NOT MET**

Candidate classes in the record, scored against (a) external, (b) attested, (c) predictive:

| Candidate class | Examples in the record | a | b | c | Witness |
|---|---|---|---|---|---|
| Contemporary testimony on intention | 23 elements in `q07_witnesses.csv`; 14 attached; 3 intention propositions, all second-hand or modern; 0 first-hand | yes | partly | no | no |
| Documentary chain | Marci 1665/66, Baresch 1639, Kircher: attested letters | yes | yes | no (silent on the text) | no |
| Conjectural astronomic readings | 9 correspondences from 5 readings (`voynich_phase40`) | no (chosen from the manuscript) | no (conjectural) | yes | no |
| Davis sign expansions `f = te`, `p = ke` | Study 145 / our Q19: shape-based, not independent; our pre-registered test does not support them | no | no | yes | no |
| Latin abbreviation tradition | ꝰ = us etc.: attested for Latin | yes (for Latin) | yes | no (mapping to Voynich signs would use the manuscript) | no |

**Count of C1 witnesses: 0.** Supporting figures: Q07 finds 0 witnesses W* (0 strict, 0
generous) and a 199-235 year gap between the vellum (1404-1438) and the first attached
testimony; A1 finds 0 of 3 sought inventories and grades the eight hand-offs as 3
documented, 2 inferred, 2 speculative, 1 documented transaction with speculative identity.
The Codex `BILAN_FINAL.md` itself says "les reperes historiques restent conjecturaux".

### 3.2 C2 - material observation predicted differently: **NOT MET**

The two competing tables (19 units each) differ on 4 of the 43 concordant groups, and only
by `ct·h` versus `cth`:

| Locus | EVA | Table I | Table II | Rendered EVA identical |
|---|---|---|---|---|
| f68r1.9 | odchecthy | o d ch e ct h y | o d ch e cth y | yes |
| f68r1.13 | octhey | o ct h e y | o cth e y | yes |
| f68r1.17 | cphocthy | cp h o ct h y | cp h o cth y | yes |
| f68r3.18 | cthyd | ct h y d | cth y d | yes |

- 43/43 groups render the same EVA string under both tables; **0 material differences**
  (`data/audit_results.json`).
- The S89 report states: "Les deux tables rendent la meme transcription. Elles ne
  prescrivent aucune maniere particuliere de poser la plume." `DECISION.md` fixes the
  requirement: a pixel experiment "ne resout le choix de `ct·h` ou `cth` que si les deux
  tables predisent necessairement des observations differentes".
- The repo's own controlled simulation caps image-based discrimination: "Avec une encre
  uniforme dans ce modele, inverser l'ordre laisse exactement les memes pixels dans les 78
  cas" (78/78; decision ceiling 78/156).
- Our material-model waves agree that the observable is weak: X1 finds refill and
  pause-recovery deposit profiles identical to `2.06×10^-13 q0` in the pre-registered
  non-identifiable cases; X3 finds the pause inversion is not identifiable, with the late
  window at chance (AUC <= 0.68) and a balanced error of 6.0% at the D5 noise level
  (sigma = 0.082) only for the smallest dip under its most favourable observation model.
- The one geometric difference the study does establish (stem spacing +11.12%,
  97.5% CI 4.54-18.25, corrected p = 0.001) is between crossed and adjacent gallows forms,
  not between the two tables.

**Count of C2 witnesses: 0.** Even the strongest interpretation (a unit cut read as a
mandatory pen lift) would give 4 candidate loci, but the report explicitly denies that
interpretation, so the count is 0.

### 3.3 C3 - blind reader on real abbreviations: **NOT MET**

Recomputed per sign from the repo's own CSVs (rule of `LECTEUR.md` / `history89.py`):

| Sign | Expansion | Occurrences | Aligned n | Direct | Direct rate | Half-rule margin | Reference | Reader proposal | Success | Min. extra direct |
|---|---|---:|---:|---:|---:|---:|---|---|---|---:|
| `&` | et | 61 | 23 | 15 | 65.2% | -15 | ? | ? | 0 | **9** |
| ꝰ | us | 313 | 157 | 120 | 76.4% | +1 | us | ? | 0 | 0 |
| ꝓ | pro | 100 | 49 | 40 | 81.6% | -2 | (pro, insufficient) | ? | 0 | **1** |
| ꝯ | con | 51 | 29 | 16 | 55.2% | +7 | ? | con | 0 | **23** |

- **Observed successes: 0 of the required 3 (including `&`).**
- The only sign whose alignment evidence is sufficient is ꝰ (us), with a half-rule margin
  of a single occurrence and 2.25 cases above the 75% line. The reader abstained on it:
  its own compatibility rank was 0.0575, below its 0.10 threshold. Its one proposal
  (ꝯ = con) is on a sign whose alignment reference is `?` (16/29 direct, 55.2%).
- **Perfect-reader control:** a reader that proposed the reference whenever it is
  sufficient would score **1** success (ꝰ), not 3, and `&` would still fail. C3 is
  therefore bounded by the alignment data, not only by the reader's quality.
- Shortest path to the bar: at least **10 additional correctly aligned direct occurrences**
  (9 in `&`, 1 in ꝓ), plus a reader that proposes the reference on ꝰ, ꝓ and `&`.
  `&` is mandatory and is the hardest sign (65.2% direct, 38 unaligned occurrences).
- Partial blindness caveat, from `LECTEUR.md` itself: "L'essai n'est aveugle que dans le
  sens ou le calcul de similitude n'a pas acces aux solutions. Le concepteur connait les
  expansions qu'il propose."

## 6. Verdict

Q47 is **closed negatively for the current record**: C1, C2 and C3 are all NOT MET, none is
UNDECIDABLE, and each missing piece is named above. The S89 stop remains justified. A
restart would require one of the three conditions to turn MET, which cannot happen through
further analysis of the Voynich text alone.


======================================================
FILE: wave1/a1-anchors/REPORT.md
# REPORT.md - A1 anchors: documentary chain of the Voynich manuscript
## Results (numbers)

- **Eight hand-offs** of the MS were assessed: **3 directly documented** (Marci->Kircher 1665;
  Collegio Romano collection->1912 sale; sale->Voynich), **2 attested by inference** (Baresch->Marci;
  Kircher->Collegio Romano), **2 purely speculative** (Rudolf->Tepenec; Tepenec->Baresch), and **1 with a
  documented transaction but speculative manuscript identity** (Widemann->Rudolf, 1599).
- **The three inventories: 0 of 3 found.** No Widemann catalogue, no Tepenec book list, no Baresch library
  list is known.
- Widemann: of 126 book transactions of Rudolf II extracted from c. 6900 archival entries, exactly **1**
  matches the Marci letter's price (500 thaler = 600 fl, March 1599). The transport entry describes only
  "a barrel with all sorts of rare books". **7 codices** from Widemann's c. 1000-volume library have been
  identified by his hand (5 in Leiden, 1 Strahov, 1 ÖNB).
- Tepenec: **8 books** with his ex libris are known (including MS 408, number 19), with numbers up to 40,
  which implies a catalogue. His testament survives (Národní archiv, Jesuitica XLVI 4) but contains **no
  book list**; his estate proceedings were searched in HHStA and Vienna and are presumed destroyed in the
  19th century.
- Baresch: **1** surviving letter (APUG 557 fol. 353) and **0** library inventories; the bequest to Marci is
  known only from Marci's printed sentence of 1662.
- The MS itself is not directly mentioned anywhere between **1665 and 1912 - a 247-year silence**.
- The 1912 sale: c. **280 MSS + 30 printed books** went to the Vatican; Voynich took c. **30 MSS**.
- Correction of the popular story: the collection was stored at **Villa Torlonia, Castel Gandolfo**, not
  Villa Mondragone, Frascati (Potenza 2022, via Zandbergen). The Mondragone story goes back to Hans Kraus
  (1962), 30 years after Voynich's death.


======================================================
FILE: wave1/b1-corpus/REPORT.md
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


======================================================
FILE: wave1/b2-zodiac/REPORT.md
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

======================================================
FILE: wave1/c1-naibbe/REPORT.md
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


======================================================
FILE: wave1/d1-imaging/REPORT.md
# D1 imaging - inventory of imaging material for Beinecke MS 408
## Results

### 1. Beinecke IIIF set (all 213 canvases)

Manifest: <https://collections.library.yale.edu/manifests/2002046> -> HTTP 200, `application/json`.

- 213 canvases: 204 folio-like entries (including multi-part foldouts) plus 9 bracketed cover/binding entries.
- Total 2,507,397,713 pixels (~2.51 GP). Widths 1,030-9,078 px; heights 1,221-7,268 px. The widest item is "88v and 89r" (9,078 x 3,777).
- IIIF Image API 2, level 2. Verified: `info.json` 200; full-size JPEG 200; TIFF output 200 (a 256x256 TIFF region returned 121,209 bytes, `image/tiff`). The service allows the full image area (maxArea 10,145,070 equals 2691 x 3770 for f2r).
- Sample full-size JPEG sizes: 2,057,677 B (11.3 MP), 1,712,121 B (10.4 MP), 7,549,178 B (34.3 MP foldout) -> ~0.19 bytes/pixel, so the complete JPEG set is roughly 0.5 GB (estimate, not a full download). A 1,346-px-wide derivative is 414,578 B / 161,132 B for two samples.
- PDF rendering <https://collections.library.yale.edu/pdfs/2002046.pdf>: HTTP 200, `application/pdf`, 118,428,581 bytes, 214 pages, 216 embedded images, page images RGB JPEG at 2,000 px height (a downsampled facsimile, not full resolution). Note: a range request was ignored (server returned 200, not 206), so this file was fetched in full, inspected, and deleted.
- Catalog HTML <https://collections.library.yale.edu/catalog/2002046>: HTTP 202 with a 1,995-byte WAF challenge to curl. It is a public page in a browser (the shared saved copy is 52,818 bytes), but scripted clients are challenged.
- OAI MODS record (from the manifest `seeAlso`): HTTP 200, XML, 4,511 bytes.

### 2. Lazarus Project multispectral images ("2024" = release year, capture 2014)

The imaging was done in 2014 by the Lazarus Project (Megavision E7 camera; Chester F. Carlson Center for Imaging Science, RIT); Lisa Fagin Davis published it in September 2024 after Roger Easton supplied the files. Ten pages were imaged: **1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v**.

Drive folder contents (public, no login; Drive-reported sizes):

| Folder | Files | Size |
|---|---:|---:|
| Raw TIFFs (16-bit, multi-band) | 428 | 43.05 GB |
| Processed_Images (PCA/MNF/SAM renders) | 38 | 1.58 GB |
| Lab_true_color_TIFF | 6 | 506.6 MB |
| RGB_true_color_JPEG | 6 | 16.7 MB |
| READ ME.pdf | 1 | 58,338 B |
| **Total** | **479** | **45.16 GB** |

- Raw captures per page: 38-46; spectral bands per page: 22-30; 30 distinct band codes in the filenames (12 narrowband reflectance from MB365UV to MB940IR, 8 transmission TX450RB-TX940IR, 10 broadband white-light/UV WBRB.../WBUV...).
- Verified GETs: READ ME.pdf (58,338 B, PDF 1.6) and `Voynich_116v_PSC.jpg` (2,474,519 B; JPEG, 8176x6132, 8-bit, MegaVision E7, CIELab). Both matched their advertised types/sizes.
- A companion "MS Browser" at voynich.nu serves the same ten pages: <https://www.voynich.nu/q01/index.html> (HTTP 200). A community paint-removal derivative is at <https://oshfdkbw.pages.dev/> (HTTP 200; derived, not primary).

### 3. Other public imaging material (not multispectral)

- Internet Archive `TheVoynichManuscript` item: derived JP2 zip (33.1 MB), PDF (56.2 MB), DjVu/EPUB - a third-party derivative, not an authoritative image source.
- Chemical analysis of inks and pigments: the catalog page's old PDF link now redirects to HTML; the working file is <https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf> (HTTP 200, 6,059,189 B). Related to imaging but not an MSI dataset.
- The 2016 Yale University Press facsimile and the 2017 Siloe facsimile are print/reading-room only.


======================================================
FILE: wave1/e2-lit/REPORT.md
# E2 literature - REPORT
## Results

- Sources: arXiv 22 entries (11 in window); Crossref 98 unique Voynich-titled records, 45 dated 2024+, merged into 30 distinct works after de-duplication and exclusions; VEILLE contributed 4 further items; Google News RSS 53 press items in window (2024: 11, 2025: 3, 2026: 39).
- Inventory: 14 peer-reviewed/book/review items (A1-A14), 27 preprint/report items (B1-B27), 3 community GitHub analyses (C1-C3), 7 press clusters (D1-D7), plus 3 background decipherment methods.
- Independent replication: 0 full replications; 1 partial (Greshko's Naibbe cipher - blind attacks failed up to 20k units in Frostbyrne, while this project's solver read Naibbe text at 96% without tables given 41k letters of fitting); 1 underlying-observation replication (Currier A/B via Parisel, original observation 1976).
- Convergent findings: no support for 1-1 letter substitution; calibrated tests cannot separate two-key ciphers from the Timm-Schinner copying model; a structured copying/pastiche generator is the strongest current account; no generator reproduces the edge-glyph coupling, the within-line word dependency, or the hapax-rich vocabulary.
- Divergent/unresolved: natural language is neither excluded nor supported; a two-key nomenclator with heavy miscopying survives for Arabic/Hebrew only; binding order is challenged by Layfield & Davis.


======================================================
FILE: wave20/q49/REPORT.md
# REPORT - Q49: the reopening gate for stopped leads
## Results

### 1. The 12 Dec and 15 Dec formulations are one gate (A1)

Every exact phrase was found in every document (A1 in data/q49_out.json):

| Document | R1 | R2 | R3 |
|---|---|---|---|
| PISTES.md (12-16 Dec) | "preuve nouvelle" | "prédiction distincte" | "contrôles positifs" |
| BILAN_FINAL.md (12 Dec) | "mêmes pages", "passage parallèle authentifié" | "prédiction différente", "prédit un passage entier sans retouche" | "contrôle positif" |
| DECISIONS.md (15 Dec) | "fait nouveau", "mêmes pages", "indépendance" | "concurrentes" | "contrôle positif" |

The mapping is one-to-one: DECISIONS question 2 is R2; question 3 is R3 plus R1
(independence of the observations); the "already-discarded lead" rule ("nommer le fait
nouveau... une autre fenêtre ou un autre seuil sur les mêmes pages ne suffit pas") is R1; the
Bilan's three stop reasons are R2+R3 (its reason 1), R1 (its reason 2, same pages reused),
and R1+R2 (its reason 3, no anchor imposes a meaning). The framework has not changed between
12 and 15 December; it has only been rewritten.

### 2. The three conditions are independent (A2)

Each witness realizes one pattern with exact probabilities (src/q49.py, A2 in the JSON):

| Witness | R1 | R2 | R3 | Exact numbers |
|---|---|---|---|---|
| W1: correct design, sign-flipped implementation | MET | MET | **NOT MET** | n = 23, design threshold 16, alpha = 0.047, design power 0.928; buggy threshold 7, control power 3.7e-7 |
| W2: calibrated instrument, empty contrast | MET | **NOT MET** | MET | n = 20, threshold 15, control power 0.804, separation exactly 0 |
| W3: post-hoc event after seeing x = 17 | **NOT MET** | MET | MET | likelihood ratio 188.9, detector control power 0.804 |

No condition implies another: R2 without R3 is a design whose implementation fails its
control; R3 without R2 is a working instrument applied to a contrast where both hypotheses
predict the same distribution; R1 without the others is a post-hoc event that separates
perfectly in sample. Removing any one condition from the gate would admit one of these three
proposals, so the gate is minimal.

### 3. The junction test meets R3 only for a dense signal (A3)

From the published calibration of LIMITE_JONCTION.md (229 matched interruptions, exact
Clopper-Pearson 95 % intervals):

| Calibration | Rate | 95 % CI | R3 (lower bound >= 0.8) |
|---|---|---|---|
| 1 interruption in 10 is a true cut | 16/500 = 0.032 | [0.018, 0.051] | **NOT MET** |
| 1 in 2 is a true cut | 441/500 = 0.882 | [0.850, 0.909] | MET |
| Macer words recovered at the two-notice threshold | 2325/3393 = 0.685 | [0.669, 0.701] | **NOT MET** |
| ordinary-space junctions giving an attested word (false positive) | 3/3606 = 0.0008 | [0.0002, 0.0024] | - |

The method is specific and it does recover a dense planted signal. At the sparse rate an
"occasional cut" hypothesis would have, it is powerless. Since only the two injection points
are published, the minimum detectable cut rate is bracketed strictly between 10 % and 50 %:
no model-free value inside the bracket can be claimed. Any reopening of the Espaces lead that
predicts occasional cuts below 10 % is therefore not testable with this method, whatever the
result.

### 4. The gate on the record (A4)

Codes and quotes are in data/cases.json; the verdict is computed from the codes.

| Case | R1 | R2 | R3 | Verdict |
|---|---|---|---|---|
| L1 Dessins et inscriptions | NOT MET | NOT MET | MET | STAY STOPPED |
| L2 Espaces | NOT MET | NOT MET | NOT MET | STAY STOPPED |
| L3 Lecture | NOT MET | NOT MET | MET | STAY STOPPED |
| P1 positive control: post-S101 reopen | MET | MET | MET | **REOPEN** |
| N1 negative control: ring order after 158-160 | NOT MET | NOT MET | NOT MET | STAY STOPPED |

- **L1**: the ranking method has a working positive control (16 balanced artificial cases
  recovered; 2/256 reassignments equal it; identical-legend negative control scores 0.5), but
  only one motif was evaluable on real data (35/192 reassignments at least as high), and a
  third admissible occurrence of okchdy does not exist in the 60 windows. Missing: new data,
  not a new statistic.
- **L2**: the junction test is powerless at sparse rates (A3), and the multiple-stem
  inventory is the repo's own example of post-hoc stops ("Toutes ces recherches ont été
  choisies après observation. Aucune n'établit une frontière de mot", MULTIPLES.md).
- **L3**: two masked readers reached 20 agreements and 2 abstentions on 22 witnesses, so R3
  is met, but the announced criterion abstains on f106r.45 and no key states exceptions and
  predicts a passage. Missing: a specialist reading with criteria fixed in advance, or
  another photograph (LECTURES_RAPPORT.md), and a key that predicts before adjusting.
- **P1**: the only explicit reopen in PISTES.md was driven by historical witnesses, with
  predictions on drawings and encoded doubles. R3 is coded from controls documented in the
  reopened program (constructed Lapidario example, ranking control) - a retrospective
## Verdict

**Q49 is CLOSED as a decision criterion** (the status of Q46 and Q47, "addressed as a
criterion"):

1. The three conditions form a well-defined, minimal gate: the three are pairwise
   independent (A2), and the 12 Dec and 15 Dec formulations are the same gate (A1).
2. On the current record, none of the three leads stopped on 12 Dec satisfies it: all three
   fail R1 and R2, L2 also fails R3. The gate keeps them stopped, and the positive and
   negative controls behave as required (A4).
3. **What is missing, and why no further progress is possible from text alone.** R1 excludes
   by definition any reanalysis of the same pages, which is all a text-only study can produce:
   the missing pieces are a third admissible occurrence (L1), a dense-signal or otherwise
   more sensitive junction design (L2), and a specialist reading or another photograph (L3).
   R3 can only be satisfied where a positive control of the relevant effect class exists - for
   the junction test it does not below a 10 % cut rate. R2 is the only condition that text
   analysis can still improve, and it is not satisfied by any of the three leads. The
   framework therefore answers Q49 completely as a criterion, and the remaining work is
   external by construction: new observations, not new statistics on the same pages. This
   matches E4's conclusion (external witnesses, control corpora and mechanism challenges are
   the bottleneck) and Q47's (restart conditions reduce to one external-information gate).


======================================================
FILE: wave20/q50/REPORT.md
# Q50 - A third admissible occurrence of `okchdy`
## Results

### C1 - admissibility census (decision: blocked)

Exact `okchdy` occurrences: 27 tokens at 26 loci in ZL, 20 tokens at
20 loci in IT, union 27 loci (7 ZL-only loci, 1 IT-only, 19 shared).

| Criterion | ZL | IT |
|---|---|---|
| exact `okchdy` tokens | 27 | 20 |
| ... in L-type loci | 4 | 2 |
| ... satisfying A2 (simple Ln/Lt) | 2 | 2 |
| ... satisfying A1-A4 (admissible) | **2** | **2** |

The admissible occurrences are exactly the two known windows:
**f78r.2** (`@Lt`, position 1841,360) and **f83v.34** (`@Ln`, position
2252,2062). Every other locus fails at least one criterion:

- 25 loci are not simple Ln/Lt labels (A2): 23 are running paragraph
  text (`P0`/`Pb`/`P1`), circular (`Cc`) or radial (`Ri`/`Pr`) loci and
  2 are Rosette `L0` labels.
- 2 additional Rosette loci carry `okchdy` as a label but are `L0`,
  two-word at fRos.90 (`okchdy kary`) and ZL-only: A2, A3 and A4 all
  fail. The four label occurrences in ZL are:

| Locus | Type | Text | IT | Position |
|---|---|---|---|---|
| f78r.2 | Lt | okchdy | okchdy | yes (1841,360) |
| f83v.34 | Ln | okchdy | okchdy | yes (2252,2062) |
| fRos.90 | L0 | okchdy kary | absent (no fRos page in IT) | no |
| fRos.125 | L0 | okchdy | absent | no |
- The closest near-miss in the baths is **f84v.46** (`@Pb`,
single token `okchdy`, concordant in ZL and IT), but it is paragraph
type (A2 fails) and has no verified position (A4 fails).
- 8 loci fail A3 (7 ZL-only, 1 IT-only: f73v.22).

No occurrence passes A2 outside the two known ones: in the entire
manuscript, `okchdy` never appears in another `Ln` or `Lt` label.

### C2 - base rate of conduit+opening (C&J) among the 60 windows

Consensus columns of `features.csv` (1 = both masked readers present):
C in 25/60 windows, J in 22/60, C&J in **22/60**. Base rate
p_CJ = 0.367. Probability that k further windows all show C&J
(without replacement):

| k | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| P(k) | 0.367 | 0.131 | 0.0450 | 0.0150 | **0.00482** | 0.00149 |

The minimal k reaching the source's per-feature alpha 0.0125 is
**k = 5**. A single third admissible occurrence - the object Q50 asks
for - would bring P = 0.37, i.e. no evidence at all. The two known
windows show H,C,J,B,E,R = 0,1,1,0,1,0 (f78r.2) and 1,1,1,1,1,0
(f83v.34); they are 2 of the 22 windows carrying C&J.

### D1-D2 - near variants and family

- Label tokens with the `okchd` stem (ZL): f78r.1 `okchdldlo`,
f78r.2 `okchdy`, f83v.34 `okchdy`, fRos.11 `okchdarar`, fRos.90
`okchdy`, fRos.125 `okchdy` (IT: only the three f78r/f83v ones).
- Family `o·X·ch·d·y` in L*: ZL 13 tokens, IT 4. The four IT-concordant
family occurrences are f77r.49 `otchdy`, f78r.2 `okchdy`, f80r.2
`olchdy`, f83v.34 `okchdy` - all four inside the 60 windows. The
nine ZL-only ones are 7 Rosette `L0` labels plus f67v2.1 and
f68r1.23. At family width as well, nothing concordant exists outside
the 60 windows.

### D3 - exploratory label share of `okchdy`

In ZL (37,799 tokens, 758 in L loci, p = 0.0201): `okchdy` occurs 27
times, 4 in L loci. Binomial tail P(X>=4) = 0.00196, and the share
4/27 ranks at the 98.7th percentile of the 77 frequency-matched word
types (22-33 occurrences). Under the pre-registered exploratory rule
this looks label-enriched. **Sensitivity:** without the Rosette page
(21 occurrences, 2 labels, p_L = 0.0162) the binomial tail is 0.0447,
not significant. The apparent enrichment is carried by the two
Rosette `L0` labels; it is fragile and no Q50 claim rests on it.


======================================================
FILE: wave20/q53/REPORT.md
# Q53 - Message-or-generator test in Italian and other languages

======================================================
FILE: wave20/q56/REPORT.md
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


======================================================
FILE: wave20/q58/REPORT.md
# REPORT - Q58: content without order, and text without message

======================================================
FILE: wave20/q59/REPORT.md
# Q59 - Green share and drawing size against words
## Results

### 1. Word by word

| trait | transcr. | top word | pages of word | with trait | p quire x lang. | p bifolio |
|---|---|---|---:|---:|---:|---:|
| GREEN | ZL | `qokar` | 15 | 12 | 0.843 | 0.885 |
| GREEN | IT | `aiin` | 45 | 29 | 0.829 | 0.914 |
| DRAWING | ZL | `cheol` | 26 | 20 | 0.193 | 0.145 |
| DRAWING | IT | `ykar` | 13 | 12 | 0.165 | 0.120 |

No word is linked to either trait. The smallest raw word p is 0.002 (`cheol`, drawing, ZL), but the max-statistic null reaches it in 14-19 % of permutations, and the top word changes between ZL and IT.

### 2. Starts and ends of words

| trait | transcr. | top unit | share with / without | z | p quire x lang. | p bifolio |
|---|---|---|---|---:|---:|---:|
| GREEN | ZL | start `aii` | 1.45 % / 0.48 % | 3.67 | 0.060 | 0.078 |
| GREEN | IT | end `ody` | 2.70 % / 4.51 % | -2.83 | 0.753 | 0.851 |
| DRAWING | ZL | start `aii` | 1.38 % / 0.55 % | 3.07 | 0.522 | 0.555 |
| DRAWING | IT | end `e` | 0.14 % / 0.55 % | -3.12 | 0.447 | 0.454 |

No unit passes the decision rule. The closest case is start `aii` against green in ZL (p 0.06 / 0.078), which does not reach 0.025 and has no IT counterpart (the IT top unit is different).

### 3. Global classifier

| trait | transcr. | gain (bits/page) | mean of null | p quire x lang. | p bifolio |
|---|---|---:|---:|---:|---:|
| GREEN | ZL | -1.660 | -1.717 | 0.414 | 0.678 |
| GREEN | IT | -1.695 | -1.719 | 0.467 | 0.724 |
| DRAWING | ZL | -1.541 | -1.939 | 0.055 | 0.047 |
| DRAWING | IT | -1.367 | -1.891 | 0.024 | 0.031 |

Every gain is negative: the classifier predicts the trait *worse* than the plain trait frequency, exactly as in the Codex blue/red results (gains -1.19 to -1.61 there). No trait passes 0.025 in both families in ZL. The single IT value below 0.025 (drawing, quire x language 0.024) fails the bifolio family (0.031), has a negative gain (the null mean is -1.89, so the p reflects an unbalanced null, not predictive skill), and has no significant ZL counterpart; with 8 such tests it is not evidence of a link.

Currier language control: gain **+0.674 bits**, p = 0.002 (27 B pages) - the only positive gain, as expected since Currier language depends on the text by definition. It also reproduces the Codex published control (+0.67, p 0.002) exactly.

## Verdict

**Q59 is closed for the two named traits: no link found.** With the same method and sample as the Codex blue/red study, neither the green share nor the drawing size of a herbal page is announced by a word, a word start or a word end beyond chance: no p reaches 0.025 in both permutation families in ZL in any of the six tests, all global gains are negative, and the IT top units/words differ from ZL. The exact replication of the original blue/red results validates the pipeline. The result does not extend to root, leaf or flower *shapes*, which need judgement on the image, nor to the meaning of any word. A link weaker than the power table would still be invisible.


======================================================
FILE: wave21/q60/REPORT.md
# Q60 - Label-object association: a different design
## Methods (summary; full detail in PRE-REGISTRATION.md)

- **D1**: token similarity = Jaccard of character-bigram sets (with `^`/`$`
  boundaries). Statistic Delta = mean similarity of same-kind pairs minus
  different-kind pairs, pooled over the contrast's pages. Null: kinds shuffled within
  page, 10,000 permutations, seed 20261217, one-sided.
- **D2**: per held-out page, add-0.5-smoothed character-bigram models per kind trained
  on the other pages; each token ranked among the 6 kinds; normalised rank
  r = (rank-1)/5; T = mean r (smaller is better). Null: kinds shuffled within page,
  10,000 permutations, one-sided.
- **Claim rule**: p < 0.025 in both ZL and IT. Otherwise suggestive (p < 0.05 in one
  transcription) or nothing.

## Results

### D1 - pairwise similarity (primary; Jaccard)

| Contrast | pages | pairs ZL/IT | ZL Delta [null 95%] | p | IT Delta [null 95%] | p |
|---|---:|---:|---:|---:|---:|---:|
| container/fragment | 11 | 1955/2019 | -0.0032 [-0.018, 0.016] | 0.574 | 0.0113 [-0.015, 0.019] | 0.133 |
| nymph/tube | 6 | 805/870 | 0.0100 [-0.025, 0.019] | 0.108 | 0.0128 [-0.026, 0.018] | 0.061 |

### D2 - held-out kind prediction (primary)

| Transcription | tokens | T | null mean [95%] | p |
|---|---:|---:|---|---:|
| ZL | 286 | 0.325 | 0.323 [0.304, 0.342] | 0.571 |
| IT | 292 | 0.336 | 0.338 [0.319, 0.358] | 0.402 |

**No claim.** Neither design passes in either transcription. In D2 the absolute T is
well below 0.5, but the permutation null has the same mean: the raw rank is dominated
by section style (some kinds always score better for every token), and the true kind
adds nothing on top of it.

### Sensitivities (pre-declared, no claim)

All 30 sensitivity rows are in `data/test_results.csv`. Only two have p < 0.05, both
in the same sensitivity: **S4 (prefix similarity), nymph/tube**, ZL Delta = 0.0176,
p = 0.038; IT Delta = 0.0268, p = 0.008. The same contrast is directionally positive
in the primary analysis (0.108 / 0.061). ZL does not reach 0.025 and S4 is a
sensitivity, so this is reported as **suggestive only** - a direction worth a fresh,
independent test, not a result. The container/fragment contrast is flat in every
variant (p >= 0.08).

### Controls (100 seeds, B = 999, rejection rate at alpha = 0.05)

| Control | ZL: D1-C1 / D1-C2 / D2 | IT: D1-C1 / D1-C2 / D2 |
|---|---|---|
| N1 null (i.i.d. tokens) | 10% / 3% / 9% | 8% / 3% / 7% |
| N2 page style only | 5% / 3% / 11% | 6% / 3% / 2% |
| P1 planted kind vocabularies | 97% / 96% / 100% | 99% / 89% / 100% |
| R1 container random split | 5% | 6% |

- **Calibration:** pooled over the 12 null/page cells, the rejection rate is 5.8%
  (70/1200) against the nominal 5% - consistent with nominal, though individual
  cells fluctuate up to 11%. The tests are therefore at most mildly anti-conservative
  at alpha = 0.05; at the claim threshold (0.025 in both transcriptions) no claim
  arises anyway, so the negative conclusion is not threatened by this.
- **Power:** 89-100% on planted kind-specific vocabularies. The negatives exclude a
  moderate-to-strong object-specific vocabulary; they do not exclude a weak one.
- **R1:** random splits of one kind are calibrated (5%/6%).


======================================================
FILE: wave21/q61/REPORT.md
# Q61 - Zodiac: label form vs ring of its figure, and figure stance
## 4. Results

### 4.1 Ring inventory reproduced

299 Lz labels on the 12 pages: 108 inner, 190 elsewhere, 1 central star; 290 readable after the exclusion rule (107 inner, 183 rest) - identical to the Codex protocol (108/190) and result (290 labels, 107 inner). Our parser was written independently from the shared ZL file.

### 4.2 No form-ring link (A1, A2), in two transcriptions

| Test | ZL | IT replication | Codex published |
|---|---|---:|---:|
| A1 max-unit p | **0.5005** | **0.8446** | 0.5047 |
| Top unit | fin `edy`, 8 inner vs 3 rest (raw p 0.031) | fin `al`, 15 vs 13 (raw p 0.072) | fin `edy`, 8 vs 3 |
| A2 sum z^2 p | **0.9075** (obs 46.6) | **0.7256** (obs 57.5) | - |

No unit of form distinguishes the inner ring in either reading. The top ZL unit is the same as in the Codex study, with the same carriers and raw p; its permutation p is ~0.5 because 65 units were tried. IT, an independent reading of the same labels, finds nothing either. The negative control (ring permuted across pages, A1) gives p = 0.263: the stratified test is not hiding a page-level artifact.

### 4.3 The only ring-linked feature is length (A3), in two transcriptions

| Measure | ZL | IT replication | Codex published |
|---|---:|---:|---:|
| Mean signs inner / rest | 6.08 / 6.92 | 6.04 / 6.91 | 6.08 / 6.92 |
| Difference | -0.834 | -0.877 | -0.84 |
| Permutation p (two-sided) | **0.0015** | **0.0014** | 0.0028 |
| Pages with inner shorter | 9 of 12 (sign p 0.146) | - | - |
| Words per label inner / rest | 1.10 / 1.21 (p 0.087) | - | - |

The length deficit of inner-ring labels is the only reproducible ring effect. It clears the Bonferroni threshold in both transcriptions, but it is not consistent page by page (9/12, sign test not significant), and it is exactly what layout would produce: the inner ring is a smaller circle. Note that A2 (my aggregate) turned out **less** powerful than A1 for a sparse injected unit (below), so its null result adds little.

### 4.4 Layout diagnostic (A4, descriptive)

Mean angular gap to the nearest label on the same ring: inner 68.6 clock-minutes, middle 48.0, outer 41.6, top row 30.0; mean length 6.08, 6.84, 6.93, 7.0. The inner ring has the *largest* angular spacing and the *shortest* labels. The registered global Spearman test gives rho = 0.187, p = 0.59: no detected association between available angular space and length. Per ring (descriptive only): outer +0.37 (n=153), inner +0.34 (n=107), middle +0.19 (n=25), top -0.70 (n=5). The global statistic mixes between- and within-ring variation, so this is weak either way. Arc length = radius x angle, and radii are not in the text: the layout explanation can be neither confirmed nor excluded from text alone.

### 4.5 Power and controls

Power (share of 200 trials detected) for A1, ZL, against an injected unit:

| Unit carried by | This run | Codex |
|---|---:|---:|
| 40% / 5% | 1.00 | 1.00 |
| 25% / 5% | 0.94 | 0.95 |
| 15% / 3% | 0.605 | 0.58 |

A2's power for the same injected unit is 0.53 / 0.01 / 0.00: summing z^2 dilutes one sparse signal across 65 units. The A1 machinery is the sensitive one, and it would have seen a moderate unit-level link (25%/5%) 94% of the time. What Q61-A establishes is therefore the absence of a unit-level link of moderate or large size; a 15%/3% link could be missed.

### 4.6 Part B - figure stance

**What the text says.** Only f71v: 1 naked + 4 clothed on the inner/middle ring, 2 naked + 8 clothed on the outer ring. That is 3 naked and 12 clothed. The two Codex AI readers, on f71v alone, agreed on exactly 12 clothed and 3 naked figures. No other page's stance can be obtained from any transcription.

**What the Codex reader data contain.** 89 figures annotated on 5 of the 12 pages; 84 read by both readers, 83 agree (98.8%). Three of those five pages are uniform (f70v2 all naked, f71r all dressed, f72r1 all naked); only f70v1 (7/5) and f71v (12/3) mix. After keeping agreed figures on mixed pages: 27 labels. Seven pages have no stance data at all.

**Power extrapolation** (design calculation on the real unit matrix, stance minority 0.3, injected unit 40%/5%, units refiltered per subsample):

| Scenario | Labels | Power |
|---|---:|---:|
| 2 mixed pages (Codex sample) | 27 | 0.20 |
| 5 mixed pages | 54 | 0.49 |
| 12 mixed pages | 130 | 0.95 |
| 40% of pages mixed, 5 pages | ~120 | 0.48 |
| 40% of pages mixed, 12 pages | ~290 | 0.95 |

With the actual mixed-page sample the test has ~20% power: it cannot detect even a strong stance-linked unit. Adequate power would need roughly 130+ labels from mixed pages, i.e. per-figure stance on essentially all 12 pages - and the readers would still be AI runs of the same model, not independent experts.

## 6. Verdict on Q61

- **Clause A (label form vs ring): closed, negative.** No form-unit link in two transcriptions; the sole ring-linked feature is label length, which text cannot attribute to content or layout. The Codex conclusion replicates.
- **Clause B (figure stance): remains open and cannot be closed from text alone.** Stance is a drawing property; the gap is data (images, independent readers, mixed pages), not method.

Proposed status in the map: keep Q61 "partial", with clause A answered and clause B explicitly data-blocked.


======================================================
FILE: wave21/q62/REPORT.md
# Q62 - Whole-set re-read before another gesture (fabrication procedure)

======================================================
FILE: wave21/q63/REPORT.md
# Q63 - Joint segmentation of signs, spaces, abbreviations and phonetic units
## Verdict by layer

1. **Spaces - best determined.** Witnesses agree on 93.4% of boundaries; the layer is recoverable
   from the corpus's own lexicon better than Latin/Italian; its transition signature matches natural
   language. Residual ambiguity: 3-7% of boundaries plus strength differences, and 22.1% of
   character-identical lines segmented differently.
2. **Signs - conventional, not derivable.** EVA's inventory is a transcription convention. BPE at
   the sign scale recovers only 55% standard glyphs, and no character is deterministic (E4b), so
   statistics cannot decide which multi-character codes are single signs.
3. **Abbreviations - not identifiable from text.** Split statistics have no power (E4), no
   deterministic components exist (E4b), and the Codex null-sign / two-letter tests already excluded
   some families. A brevigraph inventory needs palaeographic or external evidence.
4. **Phonetic units - not testable from text alone.** No sign-sound correspondence can be verified
   without an external anchor; E5 only shows the space layer is compatible with linguistic
   boundaries.


======================================================
FILE: wave21/q64/REPORT.md
# Q64 - Resource scaling after calibration: larger lexicons, other languages, abbreviation models, bigger budgets
## Results

Held-out split, identical metrics and evaluator as C2:

| ID | token acc | char acc | LM score | atoms |
|---|---|---|---|---|
| R1 replicate | 0.0355 | 0.2278 | -30,580 | 315 |
| R2 big budget | **0.0620** | 0.2382 | -30,423 | 315 |
| R3 oracle LM | 0.0215 | 0.2306 | -29,543 | 315 |
| R4 oracle + big | 0.0537 | 0.2397 | -29,248 | 315 |
| R5 merges 600 | 0.0168 | 0.2286 | -27,171 | 612 |
| P1 oracle mapping (control) | **0.7111** | 0.7825 | - | 315 |

R1 reproduces the published C2 metrics exactly (0.035485, 0.227793), so the
pipeline is deterministic.

## What we established instead

1. Resource scaling of the kind Q64 lists (6.4x search budget, 2x atom
   inventory, an oracle in-domain lexicon, and the combination) moves held-out
   token accuracy at most to 0.062, against a 0.60 bar; the plateau in
   character accuracy shows the mapping bottleneck is untouched.
2. The calibration pipeline has power for the token metric (oracle mapping
   0.711) but not for the char metric at 0.80 (ceiling 0.783).
3. Maximising the LM score selects worse decipherments, so "more data / a
   better LM" can make the result look better by likelihood while being worse
   in accuracy.


======================================================
FILE: wave21/q69/REPORT.md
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

======================================================
FILE: wave2/b6-line-grammar/REPORT.md
# B6 line grammar: position classes in the Voynich text and three generator controls
## Results

### T1 - suffix class x position (ZL, N = 33,243)

| suffix | first | second | middle | penult | last | total |
|---|---|---|---|---|---|---|
| edy | 351 | 444 | 2,469 | 469 | 215 | 3,948 |
| dy | 153 | 170 | 1,255 | 221 | 371 | 2,170 |
| aiin | 463 | 325 | 1,861 | 457 | 314 | 3,420 |
| ey | 370 | 520 | 2,209 | 301 | 128 | 3,528 |
| ol | 378 | 424 | 1,841 | 297 | 156 | 3,096 |
| ar | 258 | 237 | 1,334 | 298 | 175 | 2,302 |
| al | 115 | 156 | 1,058 | 221 | 221 | 1,771 |
| or | 362 | 276 | 1,002 | 185 | 100 | 1,925 |
| in | 252 | 169 | 1,089 | 210 | 173 | 1,893 |
| other | 896 | 912 | 4,662 | 961 | 1,759 | 9,190 |
| total | 3,598 | 3,633 | 18,780 | 3,620 | 3,612 | 33,243 |

V = **0.1127**, chi2 = 1,689.2 (df 36, p < 1e-300), NMI = **0.0117**
(MI = 0.0364 bits, H(suffix) = 3.100 bits). Expected count in the last column is
10.9% of the row total: -edy appears 215 times at line end instead of ~429
(0.50x), -dy 371 instead of ~236 (1.57x), `other` 1,759 instead of ~999 (1.76x).
Largest standardized residuals: other/last +30.0, ey/last -14.6, edy/last -11.7,
or/first +11.6, ol/last -10.9, dy/last +9.6, edy/middle +8.2, ey/middle +7.8,
ey/second +7.7, al/first -6.0, dy/first -5.9, aiin/first +5.4, ol/second +5.2,
aiin/penult +4.9, ar/last -5.2.

### T2 - first word: paragraph-initial vs continuation line (ZL, N = 4,064)

Paragraph-initial lines are 6.4% of the first-word sample. V = **0.1204**,
chi2 = 59.0 (df 9, p = 2.1e-09), NMI = 0.0031. Residuals: -dy +5.2 and -ar +2.5
are enriched in paragraph-initial position; -ey -3.1, -aiin -2.7, -edy -2.1 and
-in -1.8 are depleted.

### T3 - continuation lines only (removes the paragraph-initial confound)

V = **0.1148**, chi2 = 1,635.9 (df 36), NMI = 0.0122, N = 31,021. Same effect
without any paragraph-start words.

### T4 - replication on IT2a (N = 32,844)

V = **0.1214**, chi2 = 1,935.8 (df 36), NMI = 0.0134. Per-suffix line-final odds
ratios agree with ZL: Spearman rho = **0.988** (p = 9.3e-08) over the ten classes.

### Controls

| table | observed V | shuffle max (p99) | Markov max (p99) | self-citation max (p99) |
|---|---|---|---|---|
| T1 position (ZL) | **0.1127** | 0.0224 (0.0208) | 0.0216 (0.0213) | 0.0222 (0.0208) |
| T2 first word (ZL) | **0.1204** | 0.0817 (0.0711) | 0.0792 (0.0694) | 0.0784 (0.0759) |
| T3 continuation (ZL) | **0.1148** | 0.0237 (0.0217) | 0.0227 (0.0223) | 0.0226 (0.0225) |
| T4 position (IT) | **0.1214** | 0.0236 (0.0212) | - | - |

The generators sit essentially on the shuffle floor for the position table:
none of them produces position structure. For the first-word table the noise
ceiling is higher (small N, df 9), and the generators are again at that ceiling.

### Per-suffix line-final odds ratios (last vs middle, ZL, 99.5% bootstrap CI)

| suffix | OR | 99.5% CI | outside all generator ranges? |
|---|---|---|---|
| dy | 1.60 | 1.34-1.90 | yes (confirmed) |
| other | 2.87 | 2.61-3.18 | yes (confirmed) |
| ey | 0.28 | 0.21-0.35 | yes (confirmed) |
| ol | 0.42 | 0.32-0.53 | yes (confirmed) |
| or | 0.51 | 0.37-0.66 | yes (confirmed) |
| ar | 0.67 | 0.52-0.84 | yes (confirmed) |
| edy | 0.42 | 0.34-0.51 | no (inside self-citation range 0.17-5.16) |
| aiin | 0.87 | 0.72-1.02 | no (CI includes 1) |
| in | 0.82 | 0.64-1.01 | no (CI includes 1) |
| al | 1.09 | 0.86-1.33 | no (CI includes 1) |

### Where the effect lives

Cramer's V of column subsets of T1: last vs middle **0.228**, first vs middle
0.104, second vs middle 0.066, penultimate vs middle 0.057; whole table without
the last column 0.068, without the first column 0.126. The grammar is dominated
by line edges, the last word most of all, with weaker second and penultimate
effects.

### Inside the `other` class
## Verdict

Position grammar is real, replicates across both transcriptions, and **exceeds
all three generators**:

- T1: V = 0.1127 is above the pre-registered 0.10 floor and 5x the highest
  control value (0.0224); with the +0.02 margin it exceeds Markov and
  self-citation. Verdict: *exceeds generators*.
- T2: V = 0.1204 passes the 0.08 floor, exceeds the shuffle maximum 0.0817
  and each generator's maximum + 0.02 (0.0992 Markov, 0.0984 self-citation).
  Verdict: *exceeds generators*, but with a smaller margin than T1 - this is
  the weaker of the two positive results.
- T3: same as T1 (V = 0.1148). Verdict: *exceeds generators*.
- T4: V = 0.1214 passes GRAMMAR on IT and the ZL/IT odds ratios correlate at
  rho = 0.988 >= 0.7. Verdict: *replicated*.

The honest counterweight: NMI is only 0.0117 for T1, i.e. position explains
about 1.2% of suffix entropy. The effect is highly reliable and not reproduced
by simple generators, but it is a weak constraint, not a language-like
positional morphology. Six of the ten suffix classes show confirmed line-final
effects; -edy is strongly line-final-depleted (OR 0.42) but its generator range
is wide under self-citation, so it misses the strict confirmation rule.


======================================================
FILE: wave2/c2-solver/REPORT.md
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


======================================================
FILE: wave2/e1-bounds/REPORT.md
# E1 bounds - REPORT
## Results

### 1. Detectable effect size at 38,000 words

| statistic | alpha=0.01 critical Delta | null SD of Delta | power at 0.005 bits | registered MDE |
|---|---|---|---|---|
| S_edge | 0.00237 bits | 0.00105 | 0.855 | **<= 0.005 bits** |
| S_dep | 0.00146 bits | 0.00059 | 0.885 | **<= 0.005 bits** |

Power reaches 1.00 at 0.01 bits for both statistics. At 38k words, an injected coupling of 0.005 bits is detected with ~85-89% power; the exact MDE below 0.005 was not refined (pre-registered grid). For a *difference between two corpora* the practical scale is larger, of order 0.01 bits.

### 2. Statistic x corpus (full size; Delta in bits, p from 999 permutations, norm = Delta/min(H), CI99 = line bootstrap)

| corpus | words | edge n | edge Delta | p | norm | CI99 | dep n | dep Delta | p | norm | CI99 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ZL | 38,718 | 34,073 | 0.2400 | 0.001 | 0.099 | [0.2464, 0.2711] | 33,366 | 0.1800 | 0.001 | 0.073 | [0.1754, 0.1980] |
| IT | 37,759 | 33,918 | 0.2347 | 0.001 | 0.098 | [0.2406, 0.2650] | 32,566 | 0.1658 | 0.001 | 0.069 | [0.1600, 0.1813] |
| NAIBBE | 81,395 | 76,521 | 0.2793 | 0.001 | 0.112 | [0.2774, 0.2941] | 79,243 | 0.0043 | 0.001 | 0.002 | [0.0048, 0.0073] |
| TIMM | 38,000 | 33,589 | 0.2040 | 0.001 | 0.060 | [0.2355, 0.2633] | 32,718 | 0.0055 | 0.001 | 0.002 | [0.0115, 0.0195] |
| LATIN | 20,547 | 17,657 | 0.5802 | 0.001 | 0.189 | [0.5835, 0.6296] | 18,395 | 0.0318 | 0.001 | 0.010 | [0.0338, 0.0504] |

All p-values are the 999-permutation floor (0.001): every corpus has non-zero coupling of both kinds. Magnitude, not significance, carries the information. Raw MI and permutation null mean, e.g.: ZL edge 0.2707/0.0307, ZL dep 0.2048/0.0248; Naibbe dep 0.0063/0.0020; Latin dep 0.0530/0.0212.

### 3. Equal-size control (first 20,000 words)

| corpus | words | edge Delta | dep Delta |
|---|---|---|---|
| ZL | 20,007 | 0.2393 | 0.1629 |
| IT | 20,009 | 0.2326 | 0.1460 |
| NAIBBE | 20,006 | 0.2772 | 0.0043 |
| TIMM | 20,003 | 0.2813 | 0.0089 |
| LATIN | 20,005 | 0.5806 | 0.0308 |

The ranking is unchanged. TIMM's edge estimate is unstable across samples (0.204 full vs 0.281 truncated); its dep estimate is stable and near zero. ZL and IT stay 5x above Latin and 15-40x above the generators on dep.

### 4. Post-hoc line-length-matched sensitivity

Re-splitting every corpus into ZL-like line lengths (same seeded length sequence) removes the objection that Voynich lines and Gutenberg lines are different units:

| corpus | edge Delta | dep Delta |
|---|---|---|
| ZL | 0.2400 | 0.1567 |
| IT | 0.2347 | 0.1422 |
| NAIBBE | 0.2793 | 0.0029 |
| TIMM | 0.2040 | 0.0055 |
| LATIN | 0.5802 | 0.0291 |

The conclusions do not change. ZL's dep drops from 0.180 to 0.157 (part of its dependency is carried by the actual manuscript line breaks), but it remains ~5x Latin and ~30-50x the generators.

### 5. Pre-registered decision rules (approximate 99% CIs for differences, independent percentile half-widths in quadrature)

| comparison | statistic | difference ZL - C | approx. 99% CI | rule 3 |
|---|---|---|---|---|
| ZL - IT | edge | +0.0054 | [-0.012, +0.023] | not distinguished |
| ZL - IT | dep | +0.0142 | [-0.001, +0.030] | not distinguished |
| ZL - NAIBBE | edge | -0.0392 | [-0.054, -0.024] | distinguished (ZL lower) |
| ZL - NAIBBE | dep | +0.1757 | [+0.164, +0.187] | distinguished (ZL higher) |
| ZL - TIMM | edge | +0.0360 | [+0.017, +0.055] | distinguished (ZL higher) |
| ZL - TIMM | dep | +0.1745 | [+0.163, +0.187] | distinguished (ZL higher) |
| ZL - LATIN | edge | -0.3401 | [-0.366, -0.314] | distinguished (ZL lower) |
| ZL - LATIN | dep | +0.1481 | [+0.134, +0.162] | distinguished (ZL higher) |

**H_edge (ZL edge coupling exceeds Latin and Naibbe): refuted.** Both predicted inequalities are reversed: Latin has 2.4x ZL's edge coupling, and Naibbe slightly more than ZL. Edge coupling is a generic property of every corpus tested, strongest in natural language.

**H_dep (ZL within-line dependency exceeds Latin and Naibbe): supported.** ZL is 5.7x Latin, 42x Naibbe and 33x the Timm-style generator, and every gap is far above the MDE with a difference CI excluding zero. IT replicates ZL and is not distinguishable from it.

By the strict pre-registered rule 2 (|Delta_C - Delta_ZL| <= MDE = 0.005 bits) no corpus "reproduces" either ZL effect. That strict verdict hides the qualitative split: edge coupling is of the same order in all corpora (0.20-0.58 bits), while dep splits the corpora into two groups - Voynich 0.16-0.18 bits versus everything else <= 0.032 bits.


======================================================
FILE: wave2/e3-replication/REPORT.md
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


======================================================
FILE: wave3/a2-kircher/REPORT.md
# REPORT.md - A2 kircher: Voynich-related correspondence in Kircher's archives
## Results (numbers)

1. **Microfilm, verified.** Both orderings of the VFL inventory list `APUG 557 - roll 3550 - position 07` (fondo-order PDF p. 42 of 43; author A-Z PDF p. 29 of 43) and `APUG 562 - 3550 - 08`. The extent field is empty and both rows share MANUS no. 223571. **Control:** the same roll 3550 lists six unrelated FC manuscripts at positions 01-06, so position 07 is a specific slot and not a search artefact.
2. **Call numbers, verified.** EMLO records Baresch's letter as **557, fols 353r-354v** (27 Apr 1639, Archivio della Pontificia Università Gregoriana). voynich.nu gives **557 f. 353** (letters; Fletcher 1972 n.51: "PUG 557 f. 353. Prague, 27 April, 1639"). A third source, Neal's edition, ends "Pragae Anno Domini 1639. 27 die Aprilis".
3. **Folio 354r, unresolved.** Of **6** digitisation targets tested through the Wayback availability API, **5** exist (353r, 353v, 354v, 127r, 562/138r) and **1** does not: **354r returns an empty snapshot object**. Rechecked later with the same result. A further **5** targets (92r, 71r, 128r, 126r, 151r) all exist, and 568/288r exists. This is evidence of "no archived capture", **not** that the leaf is blank. The direct IMSS server now times out.
4. **Date conflict.** **27 April 1639** is supported by EMLO, Fletcher's note and Neal's edition (3 sources); **21 April 1639** by the voynich.nu chronology (1). Same document, two dates - keep 27 April as the primary reading, note 21 April.
5. **Other APUG letters.** EMLO independently confirms 557 f. 127r-v (Marci, 12 Sep 1640), 557 f. 64r-v (Marci, 12 Jan 1641), 562 f. 138r-v (Kinner, 4 Jan 1666); voynich.nu adds 562 f. 151 (5 Jan 1667); archived images exist for 92r, 71r, 128r, 126r. In total the Voynich-related chain has **11 documented surviving pieces**: **9 in APUG** (1 Baresch, 6 Marci, 2 Kinner), **1 at Yale** (MS 408A folder A), **1 at Prague** (VI B 12b f. 73). A **12th** APUG item, 568 f. 288r (`Literae incognitae`), is a possible but unattributed lead.
6. **Cover letter year.** Yale's EAD allows 1665 or 1666; EMLO and the 2024 edition give 19 Aug 1666; voynich.nu argues 19 Aug 1665. The edition also prints a 10 Sep 1665 Marci letter. **0 of these sources reconcile the two years**; both must be kept.
7. **Collection state.** The APUG project page states that the rebindings/restorations up to 1954-57 disordered the documents and lost the correspondence with the old index; 557's index also covers 568. **ICCU records 557A-B (458 leaves, two volumes, 1955 restoration) could not be rendered**: Manus Online is a JavaScript-only Liferay portal with no archived snapshot, so these figures remain A-grade, not independently verified here.


======================================================
FILE: wave3/a3-marginalia/REPORT.md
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


======================================================
FILE: wave3/b3-labels/REPORT.md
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

======================================================
FILE: wave3/b5-sections/REPORT.md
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

======================================================
FILE: wave3/c4-battery/REPORT.md
# C4 Discriminative Feature Battery
## Results

### 1. Primary matrix (equal-size sample)

| corpus | F1 h2 | F2 Hword | F3 zipf | F4 MI within | F5 MI break | F6 edge | F7 pos NMI | F8 hapax | F9 h1 | F10 mean len |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL | 2.225 | 10.033 | 1.059 | 0.173 | 0.013 | 0.263 | 0.0142 | 0.680 | 3.902 | 4.292 |
| IT | 2.231 | 10.108 | 1.046 | 0.157 | 0.004 | 0.252 | 0.0158 | 0.682 | 3.900 | 4.365 |
| NAIBBE | 2.105 | 10.144 | 0.888 | 0.005 | 0.001 | 0.266 | 0.0052 | 0.572 | 3.856 | 4.833 |
| TIMM | 3.339 | 12.416 | 0.473 | 0.009 | 0.013 | 0.281 | 0.0011 | 0.579 | 4.086 | 5.313 |
| SHUF_V | 2.225 | 10.033 | 1.059 | -0.003 | 0.007 | 0.263 | 0.0009 | 0.680 | 3.902 | 4.292 |
| LATIN | 3.138 | 10.875 | 0.857 | 0.031 | 0.009 | 0.581 | 0.0027 | 0.610 | 3.990 | 6.004 |
| ITALIAN | 3.084 | 10.401 | 0.927 | 0.071 | 0.081 | 0.436 | 0.0019 | 0.685 | 4.005 | 4.632 |

Reading the strongest rows: the Voynich h2 (2.22) is far below the language values
(3.08-3.14) and closest to Naibbe ciphertext (2.11); Voynich word entropy
(10.03-10.11) is at the bottom of the control range; its Zipf slope (1.05-1.06) is
steeper than every control (max 0.93); its within-line boundary MI (0.16-0.17) is
2.4x the highest control (Italian 0.071), 5.5x Latin and ~30x Naibbe/Timm; its
position NMI (0.014-0.016) is ~3x the highest control (Naibbe 0.0052).

### 2. Nearest-profile verdicts (pre-registered rule, margin 1.0)

| matrix | SHUFFLE | CIPHER | LANGUAGE | GENERATOR | verdict | margin |
|---|---|---|---|---|---|---|
| equal-size sample (primary) | **3.44** | 3.91 | 4.83 | 6.85 | undecided | 0.47 |
| full size | **3.38** | 3.60 | 5.00 | 6.61 | undecided | 0.22 |
| size-matched 11,554 tokens (post-hoc) | **3.49** | 4.09 | 4.56 | 6.85 | undecided | 0.60 |
| ZL-length rewrap (F4, F5, F7 only) | 3.20 | 3.01 | **2.13** | 3.06 | undecided | 0.88 |

Every verdict is **undecided**: no class is closer by the pre-registered margin. In
the full 10-feature space the nearest individual corpus to the Voynich profile is
SHUFF_V (3.44), then NAIBBE (3.91), ITALIAN (4.77), LATIN (5.74), TIMM (6.85).
SHUF_V is nearest largely by construction: it shares F1, F2, F3, F8, F9 and F10
exactly with ZL, so it is a trivial neighbour and not independent evidence. Among
the independent corpora the nearest is NAIBBE, but only 0.9 z-units ahead of Italian
and well inside the undecided margin. When only line-dependent features are compared
on ZL-length-rewrapped text, LANGUAGE becomes nearest (2.13) - again without reaching
the margin.

Per-feature nearest corpus (primary matrix): F1 SHUF_V, F2 SHUF_V, F3 SHUF_V,
F4 ITALIAN, F5 LATIN, F6 SHUF_V, F7 NAIBBE, F8 SHUF_V, F9 SHUF_V, F10 SHUF_V.
Leave-one-feature-out reruns keep the verdict undecided in 9 of 10 cases (dropping F7
gives SHUFFLE); no feature is decisive.

### 3. Is Voynich inside the range of the independent controls?

Controls: NAIBBE, TIMM, LATIN, ITALIAN (SHUF_V excluded).

| feature | ZL | IT | control range | ZL outside? |
|---|---|---|---|---|
| F1 h2 | 2.225 | 2.231 | 2.105 - 3.339 | no |
| F2 H word | 10.033 | 10.108 | 10.144 - 12.416 | **yes (below)** |
| F3 Zipf | 1.059 | 1.046 | 0.473 - 0.927 | **yes (above)** |
| F4 MI within | 0.173 | 0.157 | 0.005 - 0.071 | **yes (above)** |
| F5 MI break | 0.013 | 0.004 | 0.001 - 0.081 | no |
| F6 edge | 0.263 | 0.252 | 0.266 - 0.581 | **yes (below)** |
| F7 pos NMI | 0.0142 | 0.0158 | 0.0011 - 0.0052 | **yes (above)** |
| F8 hapax | 0.680 | 0.682 | 0.572 - 0.685 | no |
| F9 h1 | 3.902 | 3.900 | 3.856 - 4.086 | no |
| F10 mean len | 4.292 | 4.365 | 4.632 - 6.004 | **yes (below)** |

The Voynich value lies outside the control range on 6 of 10 features (both
transcriptions agree), inside it on 4. On F4 and F7 it is far outside - no control
comes close.

### 4. Secondary statistics and permutation tests (primary matrix)

Boundary MI, edge coupling: effect in bits, p from 199 permutations (floor 0.005).

| corpus | F4 Delta | F4 p | F4 norm | F5 Delta | F5 p | F6 Delta | F6 p |
|---|---|---|---|---|---|---|---|
| ZL | 0.173 | 0.005 | 0.072 | 0.013 | 0.010 | 0.263 | 0.005 |
| IT | 0.157 | 0.005 | 0.067 | 0.004 | 0.200 | 0.252 | 0.005 |
| NAIBBE | 0.005 | 0.005 | 0.002 | 0.001 | 0.440 | 0.266 | 0.005 |
| TIMM | 0.009 | 0.005 | 0.003 | 0.013 | 0.030 | 0.281 | 0.005 |
| SHUF_V | -0.003 | 0.985 | -0.001 | 0.007 | 0.105 | 0.263 | 0.005 |
| LATIN | 0.031 | 0.005 | 0.009 | 0.009 | 0.145 | 0.581 | 0.005 |
| ITALIAN | 0.071 | 0.005 | 0.024 | 0.081 | 0.005 | 0.436 | 0.005 |

Position table (F7):

======================================================
FILE: wave3/c5-schwartz/REPORT.md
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


======================================================
FILE: wave4/a4-people/REPORT.md
# REPORT.md - A4 people and libraries
## Results (numbers)

1. **Four dossiers** delivered (Baresch, Horčický de Tepenec, Marci, Kircher),
   with **25 archive pointers** in `data/archive-pointers.csv`: 10 Tepenec, 6 Marci,
   5 Kircher, 4 Baresch. Grades: **5 D, 16 A, 3 A/S, 1 S**. Four pointers (Baresch
   APUG letter, Marci NKP printed works, Kircher APUG letters, Kircher scattered
   letters) were checked online in this run; the rest are marked as documented in
   scholarly sources or unverified.
2. **Baresch (1580/85-1650/55).** Profession: jurist, relator at the Highest Prague
   Burgrave court 1630-1646 (**A**), and alchemist; the Wikipedia label "antique
   collector" is unsupported (**S**). Exactly **1** extant letter (APUG 557 f.
   353r-354v, dated 27 April or 21 April 1639 depending on the source). **0**
   library catalogues: the only statement about his library is Marci's of 1662; its
   fate is Marci's library -> Sagan -> disappeared.
3. **Horčický de Tepenec (1575-25 Sep 1622).** **8** books with his numbered ex
   libris are known, incl. the Voynich MS (no. 19), preserved in **6** institutions
   (Strahov 2, NK ČR 3, Olomouc 1, Charles University 1, Beinecke 1). His autograph
   testament is **Národní archiv, Jesuitica XLVI 4** (**D/A**), with **no book list**;
   **0** estate inventories survive (probably destroyed in the 19th c.). **4**
   relevant pages were located in the Viennese Hoffinanz index books (Bücher 687,
   689, 699) plus the nobilitation request (NA, Stará manipulace S 209 h 187). The
   "botanical garden" is the Jesuit garden at Smíchov, which he managed.
4. **Marci (13 Jun 1595-10 Apr 1667).** **Rector in 1662** of the Charles-Ferdinand
   University (**A**, two Wikipedia source families), protector of the secular
   faculties 1654. His papers: the library went to his son Johannes Ludwig, then to
   the Augustinian house at **Sagan (Żagań)**, and **disappeared without trace**
   (**A** - Smolka 2016 via Zandbergen); the original will is in the **Strahov
   diplomatary** (**A** - Ryba 1969); his letters to Kircher are in **APUG**. The
   2024 edition prints **61 letters (1640-1666)**: **38 Marci -> Kircher**, **1
   Kircher -> Marci**, **16 Caramuel-related**, 2 Kinner, 1 Schönborn, 1 Friesen,
   2 other. The claim that Kircher's letters to Marci "never survived" needs
   qualifying: one Kircher->Marci letter (9 Dec 1656) is printed, so only the
   letters received by Marci are lost.
5. **Kircher (2 May 1602-27 Nov 1680).** His correspondence catalogue contains
   **2,686 records**, of which **2,259 letters** are at **APUG** (Carteggio
   Kircheriano 555-568) and most of the remaining **422** in other European
   archives; **55** further Kircher-related letters. His museum, founded 1651 from
   the Donnini donation, was catalogued by De Sepi (1678) and Bonanni (1709) and
   definitively dispersed by the 1913 decree (objects now in the Museo Nazionale
   Etrusco, Museo Nazionale Romano, Castel Sant'Angelo/Palazzo Venezia, and the
   Pigorini/ Museo delle Civiltà).
6. **Discrepancies recorded rather than resolved:** Baresch letter 27 vs 21 April
   1639; Marci cover letter 1665 vs 1666; Tepenec's birthplace Krumlov vs
   Bojanovice; Tepenec death September vs August 1622 (one source); Marci dean
   "eight times" vs "continuously"; Kircher born 1601 vs 1602; Marci "studied under
   Kircher" (impossible as stated - S).


======================================================
FILE: wave4/b4-label-registers/REPORT.md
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

======================================================
FILE: wave4/b7-paragraphs/REPORT.md
# B7 paragraph structure: initial and final word slots in the Voynich text
## Results

### 1. Segmentation and paragraph lengths

ZL: 740 paragraphs, mean **5.56 lines** (sd 3.93, CV 0.707, median 4, Q1-Q3 3-6,
max 32), mean **46.98 words** (sd 34.99, CV 0.745, median 39, Q1-Q3 28-55, max
368). 9.9% are 2-line, 11.0% have >= 10 lines, none is 1-line in ZL.
IT: 772 paragraphs, mean 5.33 lines (CV 0.730) and 44.57 words (CV 0.768),
3.6% 1-line.

ZL/IT agreement, matching paragraphs by start locus: 724 matched (16 ZL-only,
48 IT-only), Spearman **rho = 0.930** for word counts and 0.937 for line counts,
mean absolute difference 3.24 words on a mean of 47.2 (6.9%), identical line
count for 92.7%.

Exploratory (not pre-registered): under the boundary shuffle the word-count CV
would be 0.908 (95th pct 0.953); the observed 0.745 means paragraph lengths are
more even than random cuts of the same lines. The Latin comparison: Caesar's
paragraph CV 0.438 [0.412, 0.461] (Voynich above), Augustine's 0.797 [0.738,
0.863] (Voynich within).

### 2. Paragraph-initial words

740 initial tokens, 576 types (IT: 772, 584; 470 types shared; 9 of the top 10
agree). Initial-word entropy is 8.94 bits versus 9.22 for cont_init and 10.21 for
all words.

**Gallows.** 608/740 initial words start with a gallows letter (82.2%, 95% CI
79.2-84.8): p 331, t 169, k 77, f 31. Only 293/3,377 cont_init words do (8.7%,
95% CI 7.8-9.7) and 8.0% of all words. **OR = 48.5** (bootstrap 95% CI
38.7-59.9; null mean 3.03, null 95th pct 3.32). IT: OR 45.9 [36.9, 58.1], null
3.11.

Top initial words (ZL), with enrichment over their overall frequency: pol 10
(26x), tchedy 10 (14x), tol 8 (8.7x), pchedar 7 (33x), polaiin 7 (41x), pcheol 6
(26x), pchor 6 (23x), pchedy 5 (6.5x), pcheor 5 (47x), polchedy 5 (34x). All ten
start with p or t.

**S1 = 0.9027** (bootstrap median 0.918, 95% CI 0.902-0.931; resampling with
duplicated paragraphs inflates TVD, so the interval is indicative only) against a null mean
of 0.6539, 95th pct 0.671, 99th pct 0.679, max 0.684: **p = 0.000999**, excess
0.249, normalised excess 0.72. Length-matched null 0.6898 (95th pct 0.707),
p = 0.000999. IT: S1 = 0.8999, null 0.6561, p = 0.000999. First-letter TVD is
0.736 against a null of 0.221.

The pre-registered null is conservative: the first line of every page is always a
block start, in the observed data and in the null, and those lines are
gallows-rich. A global shuffle ignoring pages (exploratory) gives a null of
0.599, i.e. an excess of 0.30.

### 3. Paragraph-final words

740 final tokens, 512 types. Top finals: daiin 30 (4.05% of finals vs 2.35%
overall, 1.7x), chedy 11, shedy 11, chey 9, cheody 7 (4.0x), dy 7, qokeey 7,
okaiin 5, okain 5, olor 5 (8.7x). Only 3.6% of finals start with a gallows letter.

**S3 = 0.7042** against a null mean of 0.6150, 95th pct 0.631, 99th pct 0.638:
**p = 0.000999**, excess 0.089, normalised excess 0.23. IT: 0.6974 vs 0.6079,
p = 0.000999.

**S4**: the top-10 initial and top-10 final sets are disjoint, Jaccard 0, against
a null mean of 0.114 (central 95% 0.053-0.176, max 0.25): **p = 0.002**, below
the null. At type level only 27 of the 576 initial types ever occur as a final.

### 4. Confirmatory summary

| test | ZL observed | ZL null (mean [95%]) | p | Holm | IT observed | IT null | replicated |
|---|---|---|---|---|---|---|---|
| S1 initial TVD | 0.903 | 0.654 [0.671] | 0.001 | 0.004 | 0.900 | 0.656 | yes |
| S2 gallows OR | 48.5 | 3.03 [3.32] | 0.001 | 0.004 | 45.9 | 3.11 | yes |
| S3 final TVD | 0.704 | 0.615 [0.631] | 0.001 | 0.004 | 0.697 | 0.608 | yes |
| S4 initial/final overlap | 0.000 | 0.114 [0.053-0.176] | 0.002 | 0.004 | 0.000 | 0.102 | yes |

All four thresholds, the Holm correction and the IT replication criterion are
met. The gallows test was pre-registered one-sided for enrichment; the depletion
side is not tested (p_less = 1).

### 5. Latin control

Word-matched subsamples (whole paragraphs, matched to the Voynich word count;
2.5-97.5 percentiles), Voynich value and position:

======================================================
FILE: wave4/c6-robustness/REPORT.md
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


======================================================
FILE: wave4/d3-page-order/REPORT.md
# D3 page order - REPORT

======================================================
FILE: wave4/d4-scribes/REPORT.md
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


======================================================
FILE: wave5/a5-archive-packets/REPORT.md
# REPORT - A5 archive packets
## Results

- **Packet A (APUG):** 1 letter; **7 core items - 1 Baresch + 6 Marci - totalling 12 faces** (Baresch bifolium: 4 faces, f. 354r included; Marci: 8 faces across 6 letters). Plus 4 optional context items (2 Kinner letters, index leaves, 568 f. 288r), an 8-point attachment checklist, and the physical-description questions for f. 353-354.
- **Packet B (Beinecke):** 1 letter; **6 request lines** (B1 Rosettes MSI, B2 other MSI inventory, B3 new-MSI proposal, B4 bulk full-resolution download, B5 seven missing TIFFs, B6 digital-library link), an 11-point checklist, and citations to the IIIF record 2002046 and the 2014 Lazarus release.
- **Why the requests are bounded this way:** public MSI covers only **10 pages of the 213 IIIF canvases (4.7%)**, i.e. **203 canvases (~95.3%) without MSI**; the public MSI release is **45.16 GB**, while the visible-light set is **2,507,397,713 px (~2.51 GP)**. The letters therefore ask for existing data first, and only conditionally for new capture.
- **Validation:** `src/check_register.py` ran **39 checks, 0 failures, PASS** (V1 11, V2 11, V3 5, V4 12).
- **Deliverables:** `PACKETS.md` (2 letters, 2 item tables, 2 citation blocks, 2 checklists), `REPORT.md`, `data/request_register.json` (11 APUG items), `src/check_register.py`.


======================================================
FILE: wave5/b8-neighbors/REPORT.md
# B8 neighbor structure - REPORT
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


======================================================
FILE: wave5/b9-paragraph-chain/REPORT.md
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

======================================================
FILE: wave5/c7-ciphers/REPORT.md
# C7 cipher families: which cipher or generator family reproduces the Voynich anomaly profile?
## Results

### Main table (all corpora, same Latin text and line structure)

| corpus | h2 | F4 MI within | F5 MI break | F7a suffix | F7b lastglyph | M1 | M2 | M3 | M4 | passes |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL (target) | 2.2246 | **0.1727** | 0.0131 | **0.0142** | **0.0226** | - | - | - | - | - |
| IT (target) | 2.2312 | **0.1572** | 0.0037 | **0.0158** | **0.0243** | - | - | - | - | - |
| LATIN (control) | 3.1377 | 0.0288 | 0.0304 | 0.0021 | 0.0012 | no | no | no | yes | 1 |
| HOM | 3.6124 | 0.0099 | 0.0180 | 0.0025 | 0.0016 | no | no | no | yes | 1 |
| NOM | 3.6698 | 0.0009 | 0.0199 | 0.0021 | 0.0012 | no | no | no | yes | 1 |
| VIG | 4.2673 | 0.1488 | 0.1248 | 0.0033 | 0.0011 | **yes** | no | no | no | 1 |
| TRANS | 3.9816 | 0.0025 | 0.0061 | 0.0031 | 0.0015 | no | no | no | yes | 1 |
| NAIBBE | 2.1054 | 0.0040 | 0.0025 | 0.0031 | 0.0019 | no | no | **yes** | yes | 2 |
| TIMM | 3.3383 | 0.0077 | 0.0085 | 0.0011 | 0.0011 | no | no | no | yes | 1 |
| RUGG | 2.7512 | 0.0049 | 0.0040 | 0.0004 | 0.0004 | no | no | no | yes | 1 |

Permutation detail: F4 is significant at the 0.002 permutation floor for
every corpus except NOM (p = 0.30) and TRANS (p = 0.014). F5 is significant only for ZL
(p = 0.004), LATIN (0.002), HOM (0.020), NOM (0.014) and VIG (0.002); it is not
significant for IT (0.19), TRANS (0.19), NAIBBE (0.27), TIMM (0.13) or RUGG
(0.14). Magnitude, not significance, carries the comparison.

### Verdict

**No family reproduces the anomaly profile.** None reaches even a partial
match (three of four criteria). The decisive failures:

- **Position effects (M2) fail for every family.** The best family value is
  NAIBBE F7b = 0.0019, 12x below ZL (0.0226) and 13x below IT (0.0243); the
  Latin control itself is 0.0012. No cipher or generator tested creates
  position structure anywhere near the Voynich's.
- **Within-line dependency (M1) is reached only by VIG (0.1488)**, and that is
  a key-periodicity artefact, not preserved plaintext structure: the repeating
  key makes the shift difference between adjacent words a function of word
  length, and F4 falls monotonically with key length - 0.1964 (key of 3),
  0.1488 (7), 0.1119 (12), 0.0069 (random 200-letter key) - while h2 rises to
  4.27 and F5 to 0.125 (exploratory, post hoc; see below).
- **The entropy signature (M3) is reached only by NAIBBE (h2 2.105)**, which
  nonetheless has essentially no within-line dependency (0.0040), no position
  effects (F7b 0.0019) and no across-break dependency (0.0025).

Descriptive profile distance to ZL (pre-registered formula, ranking only):
NAIBBE 1.36, RUGG 1.49, TIMM 1.75, HOM 1.92, NOM 2.00, TRANS 2.23, VIG 3.18.
The ranking is dominated by the h2 term for NAIBBE/RUGG and is not evidence of
a match - every family is far from the target on F4 and F7b. The Latin control
(d = 1.60) would rank between TIMM and HOM, which shows the ranking is not
discriminative.

### Family-by-family reading

- **HOM** (context-free homophonic, 68 homophones): F4 drops from the Latin
  plaintext's 0.0288 to 0.0099 and F7b from 0.0012 to 0.0016 (noise level).
  Homophone variation is noise on both boundary glyphs; homophony cannot create
  dependency, only dilute it.
- **NOM** (HOM + 40 word codes): F4 0.0009 - the code words remove the most
  frequent words' internal structure, so the boundary pair is even less
  informative. h2 rises to 3.67 (code groups add high-entropy symbols).
- **VIG**: see above. It is the only family to pass M1, and the only one to
  fail M4.
- **TRANS** (columnar, width 7): F4 0.0025, F7b 0.0015. Transposition destroys
  word-internal order, so both boundary glyphs become near-random draws from
  the global letter distribution.
- **NAIBBE**: h2 2.105 (the only family inside M3) and F5 0.0025, but
  F4 0.0040 and F7b 0.0019. Its F4 agrees with the wave-2 E1 measurement of the
  same cipher (0.0043), an independent cross-check. The respacing into 1-2
  letter tokens removes real word units, so there is little for a boundary
  statistic to find.
- **TIMM**: h2 3.34, F4 0.0077, F7b 0.0011. Copying whole words from a recent
  window does not couple the *last glyph of one word* to the *first glyph of
  the next*; the F4 value agrees with E1's 0.0055-0.0089 range.
- **RUGG** (caricature): h2 2.75, F4 0.0049, F7b 0.0004. Reading a grille that
  slides one column at a time produces repeated syllables but almost no
  boundary-glyph or position structure.

### Exploratory (post hoc, not part of the verdict)

1. **Vigenere key length** (data/exploratory.json): F4 0.1964 / 0.1488 / 0.1119
   / 0.0069 for keys of length 3 / 7 / 12 / 200 random letters; F5 follows the
   same pattern (0.1763 / 0.1252 / 0.1014 / -0.0196). The M1 pass is an artefact
   of short-key periodicity interacting with word lengths, and it vanishes

======================================================
FILE: wave5/d2-ink/REPORT.md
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


======================================================
FILE: wave5/d5-pen-pilot/REPORT.md
# D5 Pen Pilot - Report
## 4. Results

### 4.1 Stimulus set

64 words: 16 of 2 glyphs, 24 of 3, 24 of 4; ZL frequency 24 to 546; 13 distinct initial glyphs (o 16, d 8, a 7, k 6, s 6, ch 4, qo 4, sh 4, cth 3, t 2, l 2, y 1, ckh 1). The ZL corpus contributes 36,033 clean tokens (7,075 distinct) and IT 36,074 (7,664 distinct). GC was not used for selection: its 9,067 clean tokens are in the v101 alphabet.

### 4.2 Noise bound from a real Voynich page

On f76v, 5,691 text-like components: median core depth 0.3926; robust SD across components 0.082 (plain SD 0.0735); median within-component standard error 0.011. This is an **upper bound** for the pilot, because the Yale JPEG is compressed and at moderate resolution while the pilot scans at 1200 ppi. It is used as the pessimistic sigma in the simulation.

### 4.3 Detector simulation

Rank-1 exact-boundary hit rate for R1 (jump only), 4,000 lines per cell:

| sigma | J = 0.05 | 0.10 | 0.15 | 0.20 | 0.30 | J for 60% hit |
|---|---|---|---|---|---|---|
| 0.03 | 0.33 | 0.51 | 0.71 | 0.85 | 0.97 | 0.12 |
| 0.05 | 0.27 | 0.43 | 0.58 | 0.72 | 0.91 | 0.16 |
| 0.08 | 0.24 | 0.34 | 0.46 | 0.57 | 0.77 | 0.22 |

At J = 0 the hit rate is 0.14, the chance value 1/7. R2 is lower than R1 in every simulated cell, for example 0.58 versus 0.72 at sigma = 0.05 and J = 0.20. **This is a negative result for study 161's exact shape rule**: the fade penalty costs more than it gains in these profiles, which is why R1, not R2, is the primary rule in the protocol, while R2 is retained as the direct replication of 161.

With the noise of the existing Yale scan, a dip must raise depth by roughly 0.2 for the rule to work about two thirds of the time. Whether real quill dips reach that is what S2 measures.

### 4.4 S1 power

- E1 threshold 20 of 72 hits: exact type-I error 0.0021 at chance 1/7; power 0.70 at a true hit rate of 0.3, 0.99 at 0.4, 1.00 at 0.5.
- Writer gate (at least 4 of 6 writers with 5 of 12 hits): null probability 2.2e-6; power 0.91 at a per-writer rate of 0.5.
- Specificity (Wilcoxon on 36 dip-sham z-differences, alpha 0.01 one-sided): power 0.98 at a standardized difference of 0.8, 0.70 at 0.5.

### 4.5 S2 power

8 writers, 2 sessions, 24 cells, 2 replicates, 384 groups (16 per cell). Simulated with writer intercept SD 0.03, contrast heterogeneity SD 0.03, session SD 0.01 and residual SD 0.05; cluster-robust tests with 7 df. Power at an effect of 0.04: 0.84 (dip main), 0.93 (dip x pause), 0.87 (dip x angle), 0.87 (dip x pressure). At 0.03: 0.60, 0.61, 0.66, 0.64. At 0.02: 0.31, 0.38, 0.39, 0.32. Null rejection rates 0.03-0.06.

The pilot is therefore powered for effects of about 0.04 and is explicitly underpowered for 0.02. This is a pilot: it sizes the effect, it does not prove a small one.

### 4.6 Writing burden

Per writer: 12 lines x 8 words + 48 groups x 3 words = 240 word tokens (about 20 minutes of actual writing), spread over two sessions of 45-60 minutes each, plus 60 minutes of training; 8 writers = 1,920 tokens. Validation events: 72 real dips and 72 controls (36 sham, 18 rotate, 18 retrace); S2: 384 controlled events.

### 4.7 The repository draft v1.1 is underpowered

The draft requires 3 of 4 refills per writer for at least 5 of 6 writers. With a per-refill hit rate of 0.5, each writer passes with probability 0.3125, and the whole rule passes with probability 0.013. At 0.7 the power is 0.32; even at 0.8 it is 0.70. The pooled criterion adopted here (20 of 72) has 0.99 power at 0.4. This is why PROTOCOL.md keeps the draft's blinding but replaces its success rule.

### 4.8 Design decisions locked

- 8 calligraphers: 2 development + 6 validation, right-handed.
- 12 lines per writer; 72 validation dips; E1 threshold 20/72; writer gate 4/6.
- R1 primary, R2 as the 161 replication, width-only as the contrast control.
- Pre-controls C0-C4 on the development writers, including a real-dip pre-control at 8/24.


======================================================
FILE: wave6/b10-meter/REPORT.md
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


======================================================
FILE: wave6/d6-fullres/REPORT.md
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


======================================================
FILE: wave6/f0-matrix/REPORT.md
# REPORT.md - F0 decision matrix
## Results (numbers)

The full matrix is in DECISION_MATRIX.md. Summary:

- **Six families, six statuses.** Natural language: strained. Verbose cipher: strained. Hoax/meaningless: strained. Constructed language, shorthand, glossolalia: plausible but untested, with no control corpus ever run for any of them.
- **No family is established or refuted.** The one hard constraint that survived every wave: no tested cipher or generator family reproduces the anomaly profile (wave5/c7-ciphers: seven families, none reaching even three of four criteria; position NMI fails for all, best 0.0019 vs 0.0226).
- **The strongest single fact for the "language" side** is the replicated position grammar: line V = 0.1127/0.1214 (ZL/IT), paragraph-initial gallows OR 48.5 (wave2/b6-line-grammar; wave4/b7-paragraphs).
- **The strongest single fact against simple language** is the word-level profile: G = 0.046 bits (Latin 0.443), no lag-2, no paragraph chain, no formulaic pairs (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- **The strongest single fact against a pure cipher** is within-line dependency 0.180 vs Naibbe 0.004 (42x), and the information bound: a substitution layer cannot create more dependency than its plaintext has (wave2/e1-bounds; wave5/c7-ciphers).
- **Five most surprising facts with effect sizes** (DECISION_MATRIX.md section 4): (1) S_dep 0.1800 bits, 5.7x Latin, 42x Naibbe, no family within 12x on position NMI; (2) paragraph-initial gallows OR 48.5 (82.2% vs 8.7%); (3) word-level Markov gain 0.046 = Naibbe exactly, suffix-class capture 2.66-3.25, no lag-2; (4) line-final -dy: pooled OR 0.838 but 2.186 on Currier A vs 0.695 on B; (5) text features recover Currier A/B (ARI 0.857) but the BIC-best k=6 solution is unstable (ARI 0.294, 47th percentile of a structureless null) and tracks sections, not the five hands.


======================================================
FILE: wave6/x1-refill-visibility/REPORT.md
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


======================================================
FILE: wave6/x2-ink-bound/REPORT.md
# X2 - Independent replication and extension of the ink bound
## 4. Results

### 4.1 The inequality, re-derived

For `M > 0`: `n_min = ceil(M/C) - 1`; for `M = 0`: `n_min = 0`. Edge cases (all exact, `src/check-bound.mjs`):

| case | value |
|---|---|
| `M = 0`, `C = 30` | 0 |
| `M = C = 30` | 0 (no refill imposed) |
| `M = 31`, `C = 30` | 1 |
| `M = (n+1)C`, `n = 0..5` | `n` |
| `M = (n+1)C + 1`, `n = 0..5` | `n+1` |
| `C = 1`, `M = 7` | 6 |
| `M = 40/3`, `C = 10/7` | 9 |

A refinement: a dip can add at most `C - r` when the residual is `r`, so with known residuals
`M <= (n+1)C - sum(r_i)`. The bound is tight: the writer can empty the pen exactly at each refill, and
the exhaustive program attains `n_min` for every pair tested. Positions with exactly one addition:
`p in [max(0, M-C), min(M, C)]` in cumulative deposit (segment 1 needs `p <= C`, segment 2 needs
`M - p <= C`). For `M = 40`, `C = 30`: `[10, 30]`, 21 integer positions. If `M <= C` the whole
`[0, M]` is possible; if `M > 2C` the window is empty, as the bound requires two additions.

### 4.2 Agreement with the source's numbers

| item | source | mine | verdict |
|---|---|---|---|
| `bound` at `(0,1),(30,30),(31,30),(60,30),(61,30),(40,60)` | `0,0,1,1,2,0` | `0,0,1,1,2,0` | agree |
| single-refill window, `M=40`, `C=30` | `[10,30]` | `[10,30]` | agree |
| sensitivities `e = 0,10,14,15,20 %` | `1,1,1,0,0` | `1,1,1,0,0` | agree |
| forcing threshold, equal errors | `e < 1/7` | first zero at `e = 0.142858` on a `10^-6` grid (`1/7 = 0.1428571...`) | agree |
| exhaustive pairs / windows (`C=1..30`, `M=1..3C+2`) | `1455 / 465` | `1455 / 465` (`sourceRanges`) | agree |
| their `bounds.js` executed unchanged | `PASS: 1455 ... 465 ...` and the five sensitivities | reproduced verbatim | agree |

My verification is wider than theirs: 7 500 pairs (`C = 1..60`, `M = 0..4C+2`) with 0 mismatches against the
dynamic program, and 2 460 window cases (`C = 1..40`, `M = 1..3C`) with 0 mismatches. No disagreement was found.

### 4.3 Extension (a): variable speed

The inequality involves only the total deposit `M`, so no speed profile can change it. What speed changes
is the distance location of the window: with cumulative deposit `D(s) = int_0^s q(v) du`, the ink window
`[M-C, C]` maps to `[D^-1(M-C), D^-1(C)]`. On a 20 mm stroke (`q0 = 0.00808026 uL/mm`, `C = 0.75 M` as in the 40:30 example):

| speed profile (mm/s) | total deposit `M` (uL) | distance window (mm) | Jensen gap `M - q(v_bar)L` |
|---|---:|---|---:|
| constant 5 | 0.161605 | `[5.000, 15.000]` | 0 |
| ramp 2 to 8 | 0.178078 | `[3.283, 13.253]` | 0.016472 |
| piecewise 2 then 8 | 0.221256 | `[3.449, 10.914]` | 0.059651 |
| sinusoid 1 to 9 | 0.232342 | `[9.228, 15.935]` | 0.070737 |

All four profiles have the same distance-average speed, 5 mm/s, yet deposits differ by +10.2 %, +36.9 %
and +43.8 % from the constant case. Because `q` is convex in `v`, `M >= q(v_bar) L` (Jensen), with equality only
at constant speed: estimating `M` from an average speed under-counts deposit and can miss a forced refill.
If only a maximum speed is known, `M >= q(v_max) L`: 0.121816 uL for `v_max = 8`, 0.114447 uL for 9.

### 4.4 Extension (b): evaporation, conserved mass

- **Volume form survives.** Total volume entering is at most `(n+1)C`; volume leaving is deposit + evaporation +
  ink left, so `M_v <= (n+1)C`. In 10 000 random trajectories (random cuts, refills, evaporation up to 0.5 per
  volume deposited): 0 volume violations, 0 bookkeeping failures.
- **Localization shrinks.** For `M = 40`, `C = 30` and evaporation 0.2 per unit deposited, the feasible refill
  positions are `[15, 25]` (simulated) instead of `[10, 30]`: the pen runs dry sooner, with
  `p <= C/(1+eps) = 25` and `p >= M - C/(1+eps) = 15`. In general the window is
  `[max(0, M-C+E2), min(M, C-E1)]` for evaporated volumes `E1` before and `E2` after the addition.
- **Mass.** Pigment is conserved: `M_p <= P0 + n c0 C` because each dip adds `c0 (C-V) <= c0 C`. If the initial
  charge is a fresh dip, `P0 <= c0 C` and `M_p <= (n+1) c0 C`. A fully evaporated charge deposits exactly
  `c0 C` pigment (10 volume carrying 30 with `C = 30`, `c0 = 1`) with no refill: equality.
- **Caveat (refinement, not contradiction).** With `C = 30`, `c0 = 1`: dip (P = 30), evaporate 20, dip again
  (P = 50). A following stroke deposits all 50 pigment with no addition during it. The naive mass bound
  `(n+1)c0C = 30` is violated, while `60` counting both charges holds; the volume bound `30 <= 30` holds and says
  nothing. Mass accounting is only safe if every dip is counted, or if `P0` is measured: "one initial charge"
  is not `c0 C` after pre-concentration.

### 4.5 Extension (c): dipped pen with a meniscus

`BORNE.md` counts the exterior ink in the capacity. The checks confirm this is necessary: with interior
`C_int = 30` and meniscus `m = 10`, a pen can deposit 40 without any refill, so the interior-only bound
falsely forces a refill for every `M` in `(30, 40]`. With `C_tot = C_int + m`:

- one-refill window grid: 450 cases (`C_int in {10,20,30}`, `m in {0,5,10}`, `M <= 2 C_tot`), 0 mismatches with
  `[max(0, M-C_tot), min(M, C_tot)]`;

======================================================
FILE: wave6/x3-pause/REPORT.md
# X3 - Pause without added ink: can the inversion be told from a real refill?
## Resume (francais)

En reprenant le modele a deux compartiments de voynich-research (p = 1/3, lambda = ln2/5 s-1), une pause de 5 s sans ajout d'encre predit un excedent de depot (maximum 15,6 nL cumules a 35 mm) puis un deficit local (minimum -0,40 nL par tranche de 5 mm), l'excedent cumule valant encore 11,4 nL a 100 mm. Ce renversement n'est pas propre a la pause : un trempage qui equilibre les compartiments sans ajouter d'encre l'accentue (22,9 nL a 100 mm). Avec le bruit de noirceur du pilote D5 (ecart robuste 0,082 sur une profondeur mediane de 0,3926), un classifieur preinscrit separe les deux histoires sous bruit independant et bec equilibre : erreur equilibree 0,2 % a sigma = 0,05 et 6,0 % a 0,082 pour le plus petit trempage. La fenetre tardive qui porte l'inversion est au niveau du hasard (AUC <= 0,68). Si le trempage ne remplit que le bec, l'erreur reste de 50 % jusqu'a 22 % de la famille. **Verdict : l'inversion elle-meme n'est pas identifiable ; la separation des deux histoires n'est possible que sous conditions, selon le modele de trempage, la duree de pause et le type de bruit.**

## 7. Results

### 7.1 Error rates, equilibrated dip, independent noise (`data/error_rates.csv`)

Balanced error (BER) over 2000 replicates; z = 0 is the dip that adds no ink but
equilibrates, the hardest case.

| sigma_D | z=0 | 0.0069 | 0.0319 | 0.0569 | 0.1069 | 0.1569 | 0.2069 | 0.2569 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| O2 0.011 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| O2 0.03 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| O2 0.05 | 0.0018 | 0.0013 | 0.0007 | 0.0003 | 0.0005 | 0.0010 | 0.0005 | 0.0005 |
| O2 0.082 | 0.0598 | 0.0415 | 0.0205 | 0.0110 | 0.0095 | 0.0075 | 0.0083 | 0.0083 |
| O1 0.05 | 0.0015 | 0.0000 | 0.0003 | 0.0003 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| O1 0.082 | 0.0397 | 0.0277 | 0.0087 | 0.0040 | 0.0040 | 0.0025 | 0.0047 | 0.0047 |

At the pessimistic sigma the errors are almost all *missed* small dips (P(A|B) = 0.10
at z = 0), not false refill calls (P(B|A) = 0.019). When the classifier errs on a
pause, it attributes it to the *smallest* dip (best f at the family boundary in at
least 99.7% of replicates): a pause is never taken for a large refill.

Pre-registered verdict, primary O2: **identifiable** at sigma <= 0.05,
**partially identifiable** at 0.082 (z* = 0.0069, 2.7% of the refill family). O1:
identifiable at every sigma.

### 7.2 Where the information is (`data/ablation.csv`)

| window | AUC range | BER range |
|---|---|---|
| early (0-25 mm) | 0.50-0.55 | 0.48-0.50 |
| late (25-100 mm) | 0.55-0.68 | 0.43-0.50 |
| full (0-100 mm) | 0.99-1.00 | 0.00-0.05 |

**The inversion region carries essentially no information.** The late-window AUC is at
most 0.61 at sigma = 0.05 and 0.58 at 0.082; the early window is pure chance. The full
window works because the curvature over the whole profile is fitted jointly, with the
identical pre-event bins anchoring gain and offset. The pre-registered statement "the
inversion is unobservable if late AUC <= 0.6 at sigma 0.05 or 0.082" is met at 0.082;
at 0.05 the best cell is 0.61, still effectively chance.

### 7.3 Unknown pause duration (`data/family.csv`)

T profiled over {1, 5, 10, 15} s for H_A (3 parameters on each side, plain LR):

| sigma_D | T_true | BER z=0 | BER z=0.0319 | BER z>=0.0569 | P(B\|A) at large z |
|---|---:|---:|---:|---:|---:|
| 0.05 | 5 s | 0.125 | 0.020 | <=0.002 | 0.000 |
| 0.05 | 10 s | 0.134 | 0.025 | 0.008-0.013 | 0.016-0.022 |
| 0.082 | 5 s | 0.169 | 0.070 | 0.001-0.029 | 0.001-0.003 |
| 0.082 | 10 s | 0.224 | 0.126 | 0.053-0.056 | 0.099-0.113 |

A 10 s pause at the pessimistic noise is called a refill 10-11% of the time no matter
the true refill size: that is a confusion floor between a long pause and a dip.

### 7.4 Other noise and dip models

- **Multiplicative noise** (`data/multiplicative.csv`), BER at z = 0 / full dip:
  0.030/0.007 (log-SD 0.076), 0.131/0.035 (0.127), **0.270/0.079** (0.209).
  Multiplicative noise hurts much more than additive because the early, informative
  bins have the largest deposit.
- **Tip-only dip** (`data/tip_only.csv`): the pause and the refill families touch at
  z = 0, so BER is exactly **0.50 for z <= 0.057** at every sigma. At sigma <= 0.05
  separation starts at z = 0.107 (BER 0.0007-0.016); at 0.082 that cell still has
  BER 0.11. The answer to the question then changes from "yes" to "no".
- **Noiseless shape distance** (`data/shape_distance.json`): the pause is closest to
  the smallest dip, at 17.0% relative residual under free gain (10.6% under known
  gain); even noiseless profiles are not identical.

### 7.5 Controls (`data/controls.json`, sigma = 0.05)

- Full refill: called H_B 100% of the time (positive control passes).
- Pause against itself: BER 0.500 (implementation sane); false-refill rate 0.1%.
- No-exchange pause (lambda = 0) and the one-reservoir rival with rate x 1.5 (the
  RIVALES.md mechanism, crossover near 48.66 mm): both called H_A 100%, never H_B.

### 7.6 Exploratory robustness (post hoc, NOT pre-registered)

- **p and lambda unknown to the classifier** (profiled over p in {1/5, 1/3, 1/2},
  lambda in {ln2/10, ln2/5, ln2/2.5}): BER 0.021 at sigma 0.05 and 0.141 at 0.082
  (z = 0); <= 0.002 at large z. The arbitrary model parameters cost little.
- **Correlated noise** (AR(1), 10 mm correlation length, same marginal SD): BER 0.018
## 8. Identifiability verdict

1. **The inversion is not identifiable.** It is shared by pauses and by small dips
   (section 4.2), and the late-window signal is below the noise (AUC <= 0.68). Nothing
   in this work supports reading "surplus then deficit" as evidence of a pause, or its
   absence as evidence of a refill.
2. **The two histories are separable only conditionally.** Under the pre-registered
   primary assumptions (equilibrated dip, iid additive noise, known pause duration) the
   pre-registered verdict is *identifiable* at D5 central noise (BER <= 0.2%) and
   *partially identifiable* at the pessimistic bound (BER 6% for the smallest dip).
3. The separation collapses (BER 0.27-0.50) if the dip fills only the tip, if pause
   duration is unknown and long at pessimistic noise (11% false refills), if noise is
   strongly multiplicative, or if there is no pre-event segment.

The honest one-line answer: **the deposit profile alone does not identify the
mechanism behind the inversion; it separates the two histories only when the dip
equilibrates the compartments, the pause is short or known, the noise is close to
independent, and a preceding segment is available.**


======================================================
FILE: wave7/e4-decisive/REPORT.md
# REPORT.md - E4 decisive tests: what would change our mind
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


======================================================
FILE: wave7/g1-position-dependence/REPORT.md
# G1 position-mediated - REPORT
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


======================================================
FILE: wave7/g2-suffix-grammar/REPORT.md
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


======================================================
FILE: wave7/g3-positional-null/REPORT.md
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

======================================================
FILE: wave8/a6-other-voynich/REPORT.md
# A6 - The "other Voynich manuscript" is the Rohonc Codex
## 5. Results

### 5.1 What the Rohonc Codex is

The Codex is named after Rohonc (today Rechnitz, Austria), where the Batthyány family kept its library; Count Gusztáv Batthyány donated that library to the Hungarian Academy of Sciences in 1838, and the Codex is still in the Academy's Library (REAL-MS repository page: "a rohonci Batthyány Könyvtárból 1838-ban került az MTA Könyvtárába"; call number K 114 appears in the repository file names).

Physical description (press and Wikipedia, REPORTED): 224 leaves or 448 pages of paper, about 12 by 10 cm, 9 to 14 lines per page, more than 80 illustrations (87 in Wikipedia), first and last pages missing, 19th-century leather binding. The paper carries a Venetian-type watermark usually dated to the 1530s, a terminus post quem only (Wikipedia, citing Láng 2011 and others; zenitheye gives the same range).

Scholarly history: initial enthusiasm after 1838 (some hoped for an ancient Hungarian script); in 1866 Károly Szabó proposed it was forged by Sámuel Literáti Nemes, and mainstream Hungarian scholarship kept the forgery verdict for about a century (Wikipedia body). In 2011 Benedek Láng argued against the hoax. In 2018 Levente Zoltán Király and Gábor Tokai published "Cracking the code of the Rohonc Codex" in Cryptologia, proposing a code system and a mostly Catholic prayer/breviary content with an internal date of 1593.

### 5.2 Two different manuscripts

| | Voynich manuscript | Rohonc Codex |
|---|---|---|
| Nickname in the story | the Voynich manuscript | "the other Voynich manuscript" |
| Collection | Beinecke Library, Yale University (MS 408; the shared project data is Yale IIIF manifest 2002046, label "Cipher manuscript") | Library and Information Centre, Hungarian Academy of Sciences, Budapest (K 114) |
| Country | United States (New Haven) | Hungary (Budapest) |
| Script | Voynich script (EVA transcription convention) | Rohonc script, hundreds of distinct signs, probably written right to left |
| Support | (not re-checked here) | paper, Venetian-type watermark of the 1530s |
| Size | (not re-checked here) | 448 pages, about 12 by 10 cm, 9-14 lines/page |
| Date evidence | 15th century (press) | paper 1530s; script before 1571; internal note read as 1593 |
| Content | (not re-checked here) | Christian, military and civic illustrations; partial decipherment claimed |
| Research tradition | international | mainly Hungarian, with Romanian, Indian and other attempts |

The two were never the same object; the nickname exists because both are famous unread European manuscripts. The only connection claimed in the article is typological, not material.

### 5.3 The 1571 letter: what it shows

**Discovery (REPORTED).** During the Hungarian National Archives' digitization of 16th-century Batthyány correspondence, historian Béla Hanák noticed a letter with an unusual enclosure and alerted Codex specialists. The letter is catalogued as P 1314, no. 38149 in the Batthyány family archive.

**The document (REPORTED, year CONFIRMED).** Farkas Porhócs, administrator of the Torony estate, wrote in 16th-century Hungarian to Boldizsár Batthyány (1542-1590), a western-Hungarian magnate interested in botany, medicine and alchemy and a friend of the botanist Carolus Clusius. The letter is dated 28 June 1571, three months before Lepanto. With it were two folios (four pages) covered in Rohonc signs.

**Why it had been missed (REPORTED).** Archivist Béla Iványi, before World War II, summarized the enclosure as two papers in Glagolitic script with "primitive drawings" of Eastern-Slavic-style church towers; the authors call this a striking error.

**Letter content (press English edition of La Brújula Verde, translating the paper's translation; REPORTED wording).** Porhócs reports that the deák does not want to travel up to the lord's main residences:
- "The man says Batthyány would make him write a letter there that, in his own words, he would not know how to write. He fears the other secretaries would laugh at him and never leave him in peace. He also claims to be very ill, with one side of his body burning and the other freezing."
- "Even so, the scribe would be willing to appear before his lord, and to bring 'the books', if Batthyány came down to Torony and the preacher guaranteed that nobody would harm him."
Porhócs sent a sample of the man's writing, composed at Torony, and said he could not send the man himself because he was on the lands of a nobleman named Zrínyi. This matches the abstract's phrase that "We find him in the southern territory of the Kingdom of Hungary in 1571" (Zrínyi lands lay to the south, while Torony is in the west).

**Physical checks by the authors (REPORTED).**
- The letter was folded like an envelope; one sheet fits it exactly, the other retains a fold from being folded to fit.
- Damage to the sheets predates their insertion in the letter.
- The sheets are not stray leaves of the Codex: Codex leaves are 11.5-12 cm high and about 9 cm wide, the new sheets about 10 by 10.2 cm before damage.
- No visible watermark on the new sheets; paper and ink look very similar to the Codex; the writing is a different size with wider spacing.

**What the paper concludes (abstract, CONFIRMED as the paper's claims).**
- The Codex "likely entered the Batthyány Library ... around the year 1571, not in later centuries."
- "The manuscript was in all likelihood produced in Hungary, or at least within the Central European region."
- "Its author was an erudite individual, a deák (scribe), rather than an unlearned genius or a religious sect."
- "Invented before the year 1571, the Rohonc script constitutes an exceptionally early instance of an artificial language system - or, at the very least, an artificial writing - predating most similar efforts by several decades."
- "It is now possible to definitively rule out the hypothesis that the Rohonc Codex is a 19th-century forgery or hoax, as its script has independently survived in at least two distinct contexts, one of which is a dated sixteenth century source."
- "The four newly discovered pages can be read coherently using the same decryption method previously applied to the Codex."

The last two sentences are the authors' claims. The evidence for the hoax conclusion is the existence of the script in a dated, independent context (the 1571 enclosure), not a new physical dating of the Codex itself.

**Dating tension (REPORTED).** The Codex had been placed in the 1590s because of an internal note read as "1560 years since the Ascension of Christ" (= 1593), earthquake references matching events near Vienna in 1590, and apparent dependence on the Károli Bible (1590). The authors suggest slow composition over years or later additions, and argue from internal structure that much of the text existed by 1571 (e.g. chapter-opening formulae already developed on the new sheets, and a "bed" symbol that looks like an abbreviation of a "stretcher" symbol appearing near page 161). They call this their own reasoning, not an independent dating.

### 5.4 Who studies it

- **2026 paper team:** Benedek Láng (historian of science, Eötvös Loránd University, Budapest), Dóra Bobory (historian; author of a 2009 biography of Boldizsár Batthyány), Levente Zoltán Király, Gábor Tokai.
- **2010s decipherment program:** Király and Tokai (2018 Cryptologia paper; Tokai's 2010-2011 articles on imagery, evangelist codes and year numbers).
- **Monographic background:** Benedek Láng, 2011 book on the Codex.
- **Earlier analysts:** Kálmán Némäti (1889 alphabet, 1892 study), Ottó Gyürk (1970 systematic analysis of sign order and numbers), Miklós Locsmándi (1990s computer analysis).
- **Proposed translations:** Attila Nyíri (1996, Sumero-Hungarian), Viorica Enăchiuc (2002, Daco-Romanian), Mahesh Kumar Singh with Bárdi (2004, Brahmi-Hindi). Wikipedia records that each was criticized for inconsistent transliteration; none is accepted.
- **19th-century scholars who examined it:** Ferenc Toldy, Pál Hunfalvy, Albert Mahl, Josef and Konstantin Jireček, Bernhard Jülg, and the painter Mihály Munkácsy.
- **Institutions:** MTA KIK holds the Codex; scans are in the REAL-MS repository (real-ms.mtak.hu/80) and on archive.org; the letter is in the Hungarian National Archives (REPORTED).


======================================================
FILE: wave8/d7-f116v-retry/REPORT.md
# D7 f116v retry - REPORT
## Results

### 1. The four lines, verbatim from ZL3b-n.txt

The exact source lines (line numbers are those of ZL3b-n.txt):

```
8504: # p*clabc* nomon nucor*v
8506: # + nuchicon oladab<yd> + multo<d> + tc + c<h>vc + porta<d> + n +
8507: # fix + marix + mocix + vix + ahra + maria +
8508: <f116v.1,@Lx>     oror.sheey<!valsch vbren so nim gaf mich o>
```

The verbatim four lines are stored in `data/zl-four-lines.txt` (L3 there is byte-identical to source line 8508). Script marking:

| Line | Text as read (comment body for L0-L2; L3 split at its comment) | Script marking |
|------|-----------------|----------------|
| L0 | `p*clabc* nomon nucor*v` | all **L** (2 tokens contain `*` = illegible) |
| L1 | `+ nuchicon oladab<yd> + multo<d> + tc + c<h>vc + porta<d> + n +` | all **L** (4 tokens with uncertain `<...>`) |
| L2 | `fix + marix + mocix + vix + ahra + maria +` | all **L** |
| L3 | `oror.sheey` + comment `valsch vbren so nim gaf mich o` | `oror` **V**, `sheey` **V**; all comment words **L** |

L3 is the only line with Voynich-script text, and it is only its first two
words. S1 says the same: "Only the first two words of line 3 look like
Voynichese."

### 2. Script split (ZL text, glyph slots)

| Measure | Voynich script (V) | Latin script (L) |
|---------|--------------------|------------------|
| tokens | 2 | 23 |
| glyph slots (letters/digits, `*` counted as an illegible slot) | 9 | 104 |

38 tokens in total: 2 V, 23 L, 13 separators (`+`). Four L tokens carry
uncertain `<...>` characters and two L tokens contain `*` (illegible).

### 3. Published readings of the Latin-script words

25 reading rows from 3 sources (24 published readings plus the ZL transcription): L0 3, L1 9, L2 5, L3 8. S0 = ZL, S1 = voynich.nu,
S2 = Ninja wiki. Non-standard characters are Stolfi's glyph codes:
`{8a}` = "a" with faint dot, `{96}` = u/n with macron, `{87}` = c with
serif, `¡` = r-like stroke, `ò` = o-like, `‡` = uncertain glyph,
`8` = d/a ambiguity, `^` = partially obscured.

**L0**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S1 | Stolfi U, 1998 | `p**labo*.pin{8a}n.pati*er` |
| S2 | Ninja wiki, 2016 | `poxleber umen putriter` |
| S2 | Ninja wiki, 2016 | `p**labo* pinŠn pati*er` |

**L1**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S1 | Newbold, 1921 | `michiton oladabas multos te tccr cerc portas` |
| S1 | Brumbaugh, 1978 | `(...)con olada ba` (fragment, anagram) |
| S1 | Stolfi U, 1998 | `nuchiton.ola6{8a}ba8.+.m{96}Lcò8.+.te.+,tar.cev{87},+.porta8.+M++-` |
| S2 | Ninja wiki, 2016 | `michiton oladabas + multos + te + tccr cerc + portas + M +` |
| S2 | Ninja wiki, 2016 | `an chiton olei dabas + multas + tc + tta cere + porta8 + n +` |
| S2 | Ninja wiki, 2016 | `nuchiton ola dabas + miltos + cc + tav terc + noovca8` |
| S2 | Ninja wiki, 2016 | `anthicon ola6..ba8. + m–Lcò8 + + tar cev‡ +` |
| S2 | Ninja wiki, 2016 | `anchiton + mlco8 + + tar tere +` |
| S2 | Ninja wiki, 2016 | `ancicon` |

**L2**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S1 | Stolfi U, 1998 | `siX+*j{96}ariX+moriX+,v¡X+abta+ma+ria+-` |
| S2 | Ninja wiki, 2016 | `fix + man IX + mor IX + vix + altra + matura +` |
| S2 | Ninja wiki, 2016 | `siX + j?ariX + moriX + viX + abta + ma+ria +` |
| S2 | Ninja wiki, 2016 | `sis + marix + mo*ix + + alma + mama` |
| S2 | Ninja wiki, 2016 | `ix + andiix + + abia + ma(+)na +` |

**L3**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S0 | ZL3b-n.txt, 2025 | `valsch vbren so nim gaf mich o` |
## Cautious verdict

- **Supported.** (a) `oror sheey` is the only Voynich-script segment on
  f116v (2 words, 9 glyph slots); everything else is Latin-script
  "Michitonese" (104 glyph slots). (b) On L3 the skeleton `so nim ... mich o`
  is the best-supported reading of the Latin-script words: `so` and `nim`
  each have four supporting readings and `mich`/`o` three to five. (c) The
  Latin word `valde` (Guy) is lexically attested, and `valsch` (ZL) is an
  attested Middle Low German/Dutch word.
- **Not supported.** No complete reading of any line is supported as a whole.
  For L0 and L2 no alternative has independent support: their apparent
  agreements are Stolfi plus the Ninja wiki, which reproduces Stolfi. For L1,
  `michiton oladabas multos ... portas` is the most repeated reading, but its
  two supports are Newbold and a wiki that lists Newbold; `nuchiton` has the
  same weakness against Stolfi. Neither is established.
- **Unresolved.** The L3 word between `nim` and `mich`: `gas` (S1, S2),
  `gaf` (ZL), `geismich` (S2), `geis` (Panofsky). The first two L3 words:
  `val8e/vbrey` (S1, S2) vs `valsch/vbren` (ZL) vs `valsen/ub ren` vs
  `pal8ch/ubven` vs `pals/pbrey`. No dictionary check was spent on them.
- The German reading of L3 ("so nimm ...") is the only interpretation with
  multi-source letter-level support, but the object of `nim` is exactly where
  the sources disagree. Panofsky's "goat's milk" depends on a supplied
  `l` and is not established.


======================================================
FILE: wave8/h1-line-filling/REPORT.md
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

======================================================
FILE: wave8/h2-length/REPORT.md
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


======================================================
FILE: wave8/h3-gc/REPORT.md
# H3 - GC replication of G1 and G3
## Results

### Control: the pipeline reproduces the Wave 7 ZL numbers exactly

| statistic | G1/G3 published (ZL) | this run (ZL) |
|---|---|---|
| G1 word Delta_MI (bits) | 0.1162 | 0.1162 |
| G1 word Delta_CMI cell-null (bits) | 0.1102 | 0.1102 |
| G1 word share | 0.95 | 0.949 |
| G1 glyph S_dep (bits) | 0.1996 | 0.1996 |
| G1 glyph Delta_CMI (bits) | 0.1956 | 0.1956 |
| G1 glyph share | 1.05 | 1.053 |
| G1 reverse I(Pos; word) NMI | 0.0356 | 0.0356 |
| G3 ZL observed MI within (bits) | 0.1728 | 0.1728 |
| G3 ZL POS mean (bits) | -0.0030 | -0.0030 |

The control passes: the GC numbers below are produced by the same code that
reproduces the ZL numbers to the last digit shown (per-cell values differ only
by Monte-Carlo noise).

### G1 - position-mediated dependence on GC

Word level, C = position-class pair, vocabulary >= 5:

| corpus | pairs | V | Delta_MI | CMI | cell-null | Delta_CMI | share | p | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ZL (control) | 29,421 | 894 | 0.1162 | 2.8949 | 2.7847 | 0.1102 | 0.949 | 0.005 | NOT POSITION-MEDIATED |
| GCm | 31,056 | 870 | 0.1509 | 2.8639 | 2.7177 | 0.1462 | 0.969 | 0.005 | NOT POSITION-MEDIATED |
| GCn | 31,087 | 942 | 0.1373 | 2.7517 | 2.6339 | 0.1177 | 0.857 | 0.005 | NOT POSITION-MEDIATED |

Glyph-boundary level (E1's S_dep):

| corpus | S_dep | Delta_dep | CMI | cell-null | Delta_CMI | share | p | verdict |
|---|---|---|---|---|---|---|---|---|
| ZL (control) | 0.1996 | 0.1857 | 0.2188 | 0.0233 | 0.1956 | 1.053 | 0.005 | NOT POSITION-MEDIATED |
| GCm | 0.2270 | 0.2146 | 0.2481 | 0.0220 | 0.2262 | 1.054 | 0.005 | NOT POSITION-MEDIATED |
| GCn | 0.2718 | 0.2306 | 0.3243 | 0.0834 | 0.2409 | 1.045 | 0.005 | NOT POSITION-MEDIATED |

Reverse direction (position predicts word class), 199 within-line position
shuffles, bias-corrected Delta:

| corpus | I(Pos; word identity) | I(Pos; last two chars) | I(Pos; EVA suffix) |
|---|---|---|---|
| ZL | 0.1719 (NMI 0.0356) | 0.0940 (0.0266) | 0.0353 (0.0117) |
| GCm | 0.1769 (0.0350) | 0.0964 (0.0260) | 0.0303 (0.0102) |
| GCn | 0.1567 (0.0346) | 0.1019 (0.0269) | - |

Per-cell bias-corrected MI (99 within-cell draws), word level:

| corpus | first-second | second-middle | middle-middle | middle-penult | penult-last |
|---|---|---|---|---|---|
| ZL | 0.104 | 0.091 | 0.138 | 0.054 | 0.076 |
| GCm | 0.087 | 0.108 | 0.189 | 0.121 | 0.068 |
| GCn | 0.092 | 0.108 | 0.144 | 0.082 | 0.078 |

**G1 verdict on GC: NOT POSITION-MEDIATED, replicated in both variants.**
The share is 0.969 (GCm) and 0.857 (GCn) against ZL's 0.949, all far above the
0.50 boundary; Delta_CMI is 0.146 / 0.118 bits against the 0.02-bit floor.
Conditioning on position classes removes essentially none of the dependence,
exactly as in ZL. The reverse direction agrees too: GC's position grammar is as
strong as ZL's (Delta 0.177 (GCm) / 0.157 (GCn) vs 0.172 for word identity;
0.096 / 0.102 vs 0.094 for last-two-character classes). The pre-registered
position-only surrogate is mis-calibrated on GC as on ZL (position-induced MI
estimate negative: -0.096 vs ZL -0.083); it is reported but not decisive, as in
G1.

### G3 - positional generator null on GC

20k equal-size sample, R = 200 replicates, 99 permutations each; MI within in
bits, brackets = 2.5-97.5 percentiles over replicates:

| corpus | tokens | lines | pairs | MI within obs | POS mean [95%] | UNI mean | obs - POS | verdict |
|---|---|---|---|---|---|---|---|---|
| ZL (control) | 19,976 | 2,558 | 17,418 | 0.1728 | -0.0030 [-0.0050, -0.0009] | -0.0026 | 0.1758 | UNDER-EXPLAINED |
| GCm | 19,978 | 2,523 | 17,455 | 0.1873 | -0.0034 [-0.0054, -0.0015] | -0.0030 | 0.1907 | UNDER-EXPLAINED |
| GCn | 19,977 | 2,522 | 17,455 | 0.1924 | -0.0049 [-0.0077, -0.0019] | -0.0042 | 0.1973 | UNDER-EXPLAINED |

The ZL row reproduces G3's published values exactly (0.1728 observed,
-0.0030 [-0.0050, -0.0009] POS, -0.0026 UNI). The positional generator produces
essentially zero within-line MI on GC too (-0.003 to -0.005 bits, entirely
below zero because the within-line permutation slightly over-corrects), while
## Verdict

**Both Wave 7 verdicts replicate on `GC2a-n.txt` (v101).**

- **G1: NOT POSITION-MEDIATED**, in both variants. Word-level share 0.969
  (GCm) and 0.857 (GCn) against ZL's 0.949; glyph-level share 1.054 / 1.045
  against ZL's 1.053; Delta_CMI 0.146 / 0.118 bits (word) and 0.226 / 0.241
  bits (glyph) against the pre-registered 0.02-bit floor. Position classes
  remove essentially none of GC's within-line dependence.
- **G3: UNDER-EXPLAINED**, in both variants. Observed within-line MI 0.1873
  (GCm) / 0.1924 (GCn) bits against a positional-null mean of -0.0034 /
  -0.0049 bits; the null misses the observed value by 0.1907 / 0.1973 bits,
  19-20 times the 0.01-bit equivalence margin.
- The ZL control reproduces the published numbers of both workstreams
  exactly, so the agreement is a property of the text, not of a
  re-implementation.

Reading: the v101 transcription of the same manuscript shows the same
picture as ZL and IT - the strong within-line word-boundary dependence is not
line mechanics (G1) and cannot be generated by position-specific word choice
(G3). The GC evidence strengthens the ZL/IT conclusions in the only way a
third transcription can: it shows they do not depend on EVA transcription
conventions. It is not independent evidence (same manuscript, same text).


======================================================
FILE: wave8/t-audits/REPORT.md
# T01-T03 audits - REPORT
## 0. Summary

| Test | Question | Key result | Verdict | What it changes for the decision matrix |
|---|---|---|---|---|
| T01 | Is S_dep an artefact of the glyph inventory or transcription? | ZL S_dep 0.184 (EVA-greedy), 0.178 (no digraphs), 0.200 (v101 mapped), 0.071 (stroke-minimal with merged edge strokes); IT 0.169 / 0.163 / - / 0.061. All controls pass. | **informative** | K2 stands. The dependency is a whole-glyph phenomenon, not a stroke-level one; it is not a digraph or transcription artefact. No family ranking changes. |
| T02 | Is S_dep explained by position in line? | ZL I(A;B|C) residual 0.201 bits, share of S_dep explained 1.07 (IT 1.08); held-out gain of P(B|C,A) over P(B|C) 0.170 bits/pair (IT 0.157). | **informative** | K2 and K3 are two independent anomalies, not one. The "position grammar collapses K2" route is closed for every family. |
| T15 | Is the anomaly concentrated on lines where ZL and IT disagree? | Agreeing lines: S_dep 0.172; disagreeing: 0.192; ratio 1.12 (99% CI 1.02-1.28), within length buckets at most 0.016 apart. F7b ratio 1.12 (CI 0.90-1.36). | **informative** | Not transcription-fragile: the anomaly is at least as strong on lines both experts read identically. Explanations tied to one reading are excluded. |
| T03 | Is the anomaly uniform across registers and sections? | A/B: S_dep 0.121 vs 0.241, h2 2.30 vs 2.03 (ZL). Sections: S_dep 0.137 (herbal) to 0.281 (biological), F7b 0.021 to 0.106 (astronomical). Pattern "both" in ZL and IT. | **informative** | The anomaly is modulated by register and section; a mechanism must reproduce the modulation, not only a global average. |

All four tests are informative: each either deletes an alternative explanation
of K2/K3 or forces the mechanism search to a narrower target. None of them
requires a change to the constraint set K1-K8; T02 and T15 remove two escape
routes from it, T03 adds modulation as a constraint, T01 confirms K2's units.

---

## 5. Cross-test conclusions

1. **K2 survives its audits.** It is not a digraph artefact (T01), not a
   position artefact (T02), not a ZL-specific reading (T15), and it is
   modulated by register and section (T03).
2. **K2 and K3 are separate constraints.** T02's share is 1.07: position
   grammar cannot be the mechanism of the boundary dependency. Any family
   whose story was "position grammar explains everything" must explain two
   anomalies.
3. **The dependency is a whole-glyph, local phenomenon.** It lives in glyph
   identities (T01's stroke split destroys it), it is present on lines both
   experts read identically (T15), and it is stronger in register B and the
   biological section (T03).
4. **Controls behave.** SYN-COPY 0.35-0.48 across inventories, SYN-IND ~0,
   SYN-POS ~0. The pipelines detect dependence when it exists and report none
   when there is none.


======================================================
FILE: wave9/q1-open-questions/REPORT.md
# REPORT - Q1 open questions: inventory of alxbouchard/voynich-research

======================================================
FILE: wave9/q2-issues/REPORT.md
# REPORT.md - Q2 GitHub issues triage: alxbouchard/voynich-research
## Mapping to our waves (summary)

| PR | Our coverage | Waves/studies |
|---|---|---|
| #1 | Partial | w1 c1-naibbe; w2 c2-solver, e1-bounds; w7 e4-decisive |
| #2 | Covered in substance | w2 e1-bounds; w3 c5-schwartz; w5 b8-neighbors, c7-ciphers; w7 g2, g3 |
| #3 | Partial | w1 c1-naibbe; w2 c2-solver |
| #4 | Partial | w1 c1-naibbe; w2 c2-solver |
| #5 | Partial | w1 c1-naibbe; w2 c2-solver |
| #6 | Partial | w1 e2-lit |
| #7 | Largely covered (MZ, HMM gap) | w2 b6; w5 b8; w7 g1, g2, g3; w8 h1, h2, h3 |
| #8 | Partial | w2 e1-bounds; w3 c4-battery, c5-schwartz; w5 b8, b9, c7; w7 g1, g3; w8 h1, h2 |
| #9 | Not applicable | (documentation; merged) |

