# C4 Discriminative Feature Battery

Workstream C4, wave 3, Voynich assault, 2026-12-16. Folder: `wave3/c4-battery/`.
Pre-registration: `PRE-REGISTRATION.md` (saved before any feature was computed).
No word is assigned a meaning anywhere in this report.

## Question

Build a 10-feature statistical fingerprint of the Voynich text (ZL and IT
transcriptions) and compare it with known production processes - Latin and Italian
prose, a Naibbe-style verbose homophonic cipher, a Timm/Schinner-style self-citation
generator, and word-shuffled Voynich - to answer two questions:

1. Which corpus is the Voynich text closest to, feature by feature and overall?
2. Which features actually discriminate between these corpora, and which do not?

## Data

| id | description | source | tokens (full) | lines (full) |
|---|---|---|---|---|
| ZL | Voynich, EVA- (ZL3b) | `tmp/voynich-2026-12-16/ZL3b-n.txt` | 34,863 | 4,130 |
| IT | Voynich, EVA-T (IT2a) | `tmp/voynich-2026-12-16/IT2a-n.txt` | 34,411 | 4,117 |
| NAIBBE | Naibbe ciphertext of Caesar | `wave1/c1-naibbe/data/naibbe_ciphertext.txt` | 11,554 | 305 |
| TIMM | Timm/Schinner-style self-citation | `wave2/e1-bounds/data/timm_selfcitation.txt` | 38,000 | 5,282 |
| SHUF_V | ZL words shuffled within lines | derived here, seed 20261216 | 34,863 | 4,130 |
| LATIN | Caesar, Gutenberg #218 | `wave2/e1-bounds/data/latin_pg218.txt` | 20,547 | 2,152 |
| ITALIAN | Manzoni, *I promessi sposi*, Gutenberg #45334 | fetched 2026-12-16 | 239,304 | 21,968 |

Only paragraph-type IVTFF lines are used for ZL and IT; tokens are kept only if they
are pure EVA letters `a-z` after apostrophe removal. Latin and Italian are folded to
`a-z`. NAIBBE encrypts the same Caesar text as LATIN, so those two are not
statistically independent. Input md5s are in `data/input_hashes.txt`.

**Primary matrix:** each corpus cut to its first complete lines reaching 20,000 clean
tokens (NAIBBE cannot reach 20,000 and contributes all 11,554 tokens). SHUF_V is the
ZL sample with words shuffled inside each line. Secondary matrices: full size, a
post-hoc size-matched 11,554-token truncation, and a ZL-length rewrap for the three
line-dependent features.

## Method

Ten features, all defined in `PRE-REGISTRATION.md`:

| id | feature | estimator |
|---|---|---|
| F1 | h2 char | `H(g_{i+1} | g_i)` over within-word EVA/letter glyph pairs, plug-in bits |
| F2 | H word | word unigram entropy, Miller-Madow corrected, bits |
| F3 | Zipf slope | OLS slope of log10 count on log10 rank, ranks 1-1000, absolute value |
| F4 | MI within line | boundary-glyph MI between adjacent words in a line, minus 199-permutation null |
| F5 | MI across break | same coding for last word of line j / first word of line j+1, permutation-corrected |
| F6 | edge coupling | `I(first; last | length bucket)` for words >= 3 glyphs, permutation-corrected |
| F7 | position NMI | `I(suffix class; position) / sqrt(H(S) H(P))`, lines >= 5 tokens |
| F8 | hapax rate | types with count 1 / types |
| F9 | h1 char | character unigram entropy, bits |
| F10 | mean word length | mean glyphs per word |

F4-F6 replicate the wave-2 E1 definitions; F7 replicates the wave-2 B6 design
(suffix classes `-edy -dy -aiin -ey -ol -ar -al -or -in`, else `other`; positions
first, second, middle, penultimate, last). The others are standard text statistics.

**Nearest profile:** each feature is z-scored across the 7 corpora; the Voynich
profile is the mean z-vector of ZL and IT; class centroids are LANGUAGE (Latin,
Italian), CIPHER (Naibbe), GENERATOR (Timm), SHUFFLE (shuffled Voynich); distance is
Euclidean in the 10-dimensional z-space. The pre-registered verdict rule names the
nearest class only when it is at least **1.0 z-unit** closer than the second.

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

| corpus | NMI | I/H(S) | Cramer V | H(S) | H(P) | N tokens |
|---|---|---|---|---|---|---|
| ZL | 0.0142 | 0.0115 | 0.118 | 2.953 | 1.936 | 18,771 |
| IT | 0.0158 | 0.0128 | 0.124 | 2.989 | 1.946 | 18,769 |
| NAIBBE | 0.0052 | 0.0025 | 0.064 | 3.035 | 0.698 | 11,554 |
| TIMM | 0.0011 | 0.0013 | 0.033 | 1.393 | 1.870 | 17,910 |
| SHUF_V | 0.0009 | 0.0008 | 0.030 | 2.953 | 1.936 | 18,771 |
| LATIN | 0.0027 | 0.0131 | 0.033 | 0.076 | 1.792 | 19,840 |
| ITALIAN | 0.0019 | 0.0064 | 0.032 | 0.153 | 1.724 | 19,500 |

The ZL `I/H(S)` of 0.0115 reproduces B6's T1 NMI of 0.0117 closely. H(S) collapses
for Latin (0.076) and Italian (0.153) because the EVA-oriented suffix inventory
matches almost no words in those languages - their F7 values are therefore barely
comparable and should not be over-read.

Word entropy detail (F2): plugin/Miller-Madow: ZL 9.87/10.03 (V=4,525), IT 9.94/10.11
(V=4,632), NAIBBE 9.94/10.14 (V=3,320), TIMM 12.14/12.42 (V=7,646), LATIN 10.67/10.88
(V=5,609), ITALIAN 10.19/10.40 (V=5,864). Normalised by log2 V: ZL 0.813, IT 0.816,
NAIBBE 0.850, TIMM 0.941, LATIN 0.857, ITALIAN 0.814.

### 5. Feature informativeness

By the pre-registered rule (spread > 10% of mean absolute value) 9 of 10 features are
discriminative; **F9 (h1) is not** (spread 0.23 vs threshold 0.40). F5 is
discriminative in the pooled matrix only because Italian prose is large; it does not
separate Voynich from controls, and it is the one feature where ZL and IT disagree
(ZL 0.013, p=0.010; IT 0.004, p=0.200).

### 6. Transcription robustness

Spearman correlation of ZL and IT z-vectors: 0.915 (p=0.0002) on the primary matrix,
0.952 at full size, 0.891 on the size-matched matrix. The rewrap correlation (-1.0)
is over 3 features only and is not meaningful. ZL and IT agree in sign on every
feature; F5 is the only feature where one transcription is significant and the other
is not (ZL p=0.010, IT p=0.200). All four matrices, each built from both
transcriptions, give the same undecided verdict.

## What this battery does and does not decide

**Does:**

- It locates the Voynich fingerprint: undecided overall, with the shuffle (trivial)
  and Naibbe cipher closest among the pre-registered profiles, and language closest
  when only line-dependent features on re-wrapped text are used.
- It shows which features are extreme: within-line word-boundary MI (F4) and
  position-class NMI (F7) are far outside every control, in both transcriptions.
  Character-level h2 instead groups Voynich with the Naibbe cipher, not with prose.
- It documents a negative result: no known corpus reproduces the Voynich fingerprint
  within the pre-registered margin, and 6 of 10 features lie outside the control
  range entirely.

**Does not:**

- It assigns no meaning and proves nothing about language, cipher or hoax. A nearest
  profile is a resemblance, not an identification.
- It tests one cipher (Naibbe homophonic) and one generator (a Timm/Schinner
  caricature), not the space of ciphers or generators.
- It cannot remove alphabet-size, genre, period, line-length or sample-size
  confounds; the suffix inventory of F7 is EVA-specific and degenerates for the
  language controls.

## Limitations

- The 7-corpus z-scoring is sensitive to the corpus set: adding or removing one
  control changes all z-values. The verdict rule was fixed in advance to limit this.
- SHUF_V is not an independent neighbour: 6 features are identical to ZL by
  construction.
- NAIBBE has only 11,554 tokens and encrypts the same text as LATIN; the post-hoc
  size-matched matrix keeps the same ordering (SHUFFLE 3.49, CIPHER 4.09, LANGUAGE
  4.56, GENERATOR 6.85), so the ordering is not a sample-size artefact, but the
  cipher control remains one small corpus.
- ITALIAN is 19th-century narrative prose, not 15th-century Tuscan; LATIN is
  classical Caesar. Both differ from the manuscript in genre and date.
- Line breaks in printed prose are typographic; Voynich line breaks are manuscript
  lines. The ZL-length rewrap is the sensitivity check, and it changes the ordering
  (LANGUAGE becomes nearest).
- Entropy estimators are plug-in with a Miller-Madow correction for word entropy
  only; 199 permutations give a p-value floor of 0.005.
- ZL and IT are two transcriptions of one manuscript, not two corpora.

## Next tests

1. Add independent cipher controls: Vigenere, homophonic substitution, transposition,
   and a cardan-grille generator; add the authors' actual Timm/Schinner code if it is
   obtainable.
2. Use language-appropriate suffix classes (or a script-neutral position statistic
   based on first/last glyph classes) so F7 is comparable across scripts.
3. Extend the Naibbe run to >= 20,000 tokens and add a second homophonic cipher so
   the CIPHER class is not a single corpus.
4. Run the battery on GC (v101) after normalising its glyph inventory, and on
   Voynich sections separately (herbal vs balneological) to see whether the profile
   is stable across sections.
5. Replace the ad-hoc z-distance with a proper generative classifier once more
   corpora exist (leave-one-corpus-out with a covariance-aware metric).

## Files

`PRE-REGISTRATION.md`, `REPORT.md`; `src/build_corpora.py`, `src/features.py`,
`src/min_size_check.py`, `src/analyze.py`, `src/ivtff.py` (parser reused from wave 2 B6);
`data/features_sample.csv`, `data/features_full.csv`, `data/features_rewrap.csv`,
`data/features_min.csv`, `data/features_detail.json`, `data/verdict.json`,
`data/corpora_sample.json`, `data/corpora_full.json`, `data/corpus_summary.json`,
`data/input_hashes.txt`, `data/pg45334_raw.txt`.
