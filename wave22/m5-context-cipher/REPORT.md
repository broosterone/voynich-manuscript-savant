# M5 - Context cipher: can S_dep be manufactured?

Workstream M5, folder `wave22/m5-context-cipher/`. Date 2026-12-17.
Pre-registration: `PRE-REGISTRATION.md` (written before any cipher of this
workstream was implemented or measured). No decipherment claim: no word of the
manuscript is assigned a meaning anywhere below.

## Résumé (français)

Un chiffrement verbose peut-il fabriquer la dépendance de frontière S_dep par
construction ? Oui, et à très bon marché : un code où chaque lettre est chiffrée
dans un groupe déterminé par la lettre suivante atteint S_dep = 0,18 bit avec une
clé de 29 glyphes seulement (0,50 bit dès 46 glyphes), alors qu'un chiffrement
homophonique simple, lui, ne dépasse jamais 0,034 bit quelle que soit la taille de
la clé - il est borné par le texte clair latin (0,032). Mieux : le chiffré garde
S_dep ≈ 2 bits quand le texte clair n'est que des lettres mélangées. S_dep ne
distingue donc pas la langue du chiffre. En revanche, au point de calibration,
h2 (3,10) reste loin des 2,22 du Voynich et l'ANM de position (0,003) loin de
0,023 : c'est le profil conjoint, pas S_dep seul, qui contraint.

## Question

Can a context-dependent verbose cipher create S_dep by construction? What is the
minimum key size that reaches S_dep = 0.18 (the ZL value), how does it compare with
a simple homophonic cipher, and does S_dep distinguish language from cipher at all?

## Material

- Plaintext: Latin, Gutenberg #218 (Caesar), `wave2/e1-bounds/data/latin_pg218.txt`,
  normalised as in C7 (`prose_words`): 20,547 words, 123,353 letters, 24 letters,
  2,152 natural lines.
- References re-computed in-pipeline: ZL sample lines (`wave3/c4-battery/data/
  corpora_sample.json`), C7's own LATIN.txt (ZL-rewrapped Latin).
- Read-only imports for the cross-check: `wave5/c7-ciphers/src/metrics.py`,
  `corpus.py`.
- Known reference values from earlier waves (inputs, not results): ZL S_dep 0.180
  (E1; 0.1727 in C7), Latin 0.0318 (E1), Naibbe 0.0043, Timm 0.0055; ZL h2 2.2246,
  F7a 0.0142, F7b 0.0226 (C7).

## Method

Full definitions in `PRE-REGISTRATION.md`. Summary:

- **Cipher BCH.** Letter stream with word boundaries kept. Context q = following
  letter (MAIN: continuous stream, crossing spaces and line breaks; V-LINE: bounded
  by the line; V-WORD: bounded by the word). Letters ranked by following-letter
  frequency; for a resolution C, class(q) = min(rank(q), C-1), END its own class.
  Every (letter, class) cell gets a disjoint group of h glyphs; each occurrence is
  encoded by a uniformly drawn glyph of its group. Key size K = h x (number of
  non-empty cells).
- **Metrics.** S_dep: I(last glyph of w_i ; first glyph of w_{i+1}) within lines
  minus the mean of 999 within-line permutations (E1 definition). Position NMI:
  F7b, I(class ; position)/sqrt(H H) with class = last glyph, lines of >= 5 words
  (F7a, EVA suffix classes, is undefined for letter alphabets and is only quoted
  for the ZL reference). h2: H(g_{i+1} | g_i) over within-word glyph pairs.
- **Experiments.** A: class calibration C in {1..24}, h = 1. B: greedy minimal key -
  split the most frequent group by its most frequent following letter, one glyph at
  a time (199 permutations on the path, crossing re-measured at 999). C: simple
  homophonic baseline, K in {24..384}, 5 seeds. D: homophony dilution. E: controls
  (identity, V-LINE, V-WORD, shuffled plaintext, pipeline cross-check).

## Results

### 1. Known-answer controls (P1: confirmed)

- Plain Latin in this pipeline: S_dep = **0.0319** (E1: 0.0318), h2 = 3.1377,
  F7b = 0.0026.
- Identity cipher (C = 1, h = 1): S_dep = **0.0319**, identical to the plaintext
  (mutual information is invariant under a bijective relabelling).
- Cross-check against C7's `metrics.compute` on the same corpora (999 vs 499
  permutations): LATIN h2 3.1377/3.1377, F4 0.0288/0.0288, F7b 0.0012/0.0012;
  ZL h2 2.2246/2.2246, F4 0.1728/0.1727, F7a 0.0142/0.0142, F7b 0.0229/0.0226.
  Every difference is <= 0.0003.

### 2. Class calibration (Experiment A)

| C | K glyphs | S_dep (bits) | p | h2 | F7b |
|---|---:|---:|---:|---:|---:|
| 1 | 25 | 0.0319 | 0.001 | 3.1379 | 0.0026 |
| 2 | 46 | 0.4952 | 0.001 | 3.0810 | 0.0033 |
| 3 | 66 | 0.8789 | 0.001 | 3.0620 | 0.0042 |
| 4 | 83 | 1.0296 | 0.001 | 3.0033 | 0.0050 |
| 6 | 124 | 1.4587 | 0.001 | 2.9389 | 0.0063 |
| 8 | 164 | 1.9381 | 0.001 | 2.8939 | 0.0077 |
| 12 | 236 | 2.6157 | 0.001 | 2.8478 | 0.0095 |
| 16 | 302 | 3.0669 | 0.001 | 2.8865 | 0.0117 |
| 24 | 381 | 3.1875 | 0.001 | 2.9014 | 0.0149 |

The first two-way context split (C = 2, K = 46) already gives S_dep = 0.495, 15x
the Latin value. The mechanism is an inequality, not a coincidence: the last glyph
of a word identifies class(q) of the next word's first letter q, and the first
glyph of the next word identifies q itself, so the true MI is at least
H(class(q)) = **0.531** bits at C = 2; the permutation-corrected estimate recovers
93 % of that bound. At C = 24 the cipher reaches 3.19 bits.

### 3. Minimal key (Experiment B)

| K | 24 | 25 | 26 | 27 | 28 | **29** | 30 | 32 | 36 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S_dep | 0.0319 | 0.0622 | 0.0930 | 0.1512 | 0.1772 | **0.2418** | 0.2814 | 0.3762 | 0.5050 |

The first key to cross 0.18 has **K_min = 29 glyphs** (24 base + 5 refinements;
re-measured with 999 permutations: S_dep 0.2418, p = 0.001, h2 3.0985,
F7b 0.0028). The five splits before the crossing are (e,{r}), (i,{s}), (e,{s}), (i,{n}),
(t,{i}) - one extra glyph each. ZL's 0.180 is reached by a codebook of 29 symbols.

### 4. Simple homophonic cipher (Experiment C)

| K requested | 24 | 48 | 64 | 96 | 128 | 192 | 256 | 384 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S_dep mean (5 seeds) | 0.0312 | 0.0302 | 0.0299 | 0.0280 | 0.0243 | 0.0204 | 0.0142 | 0.0070 |
| S_dep max | 0.0326 | 0.0326 | 0.0321 | 0.0337 | 0.0293 | 0.0264 | 0.0203 | 0.0108 |
| h2 mean | 4.01 | 4.82 | 5.21 | 5.80 | 6.12 | 6.60 | 6.86 | 7.02 |

No homophonic key reaches 0.18; the maximum over all keys and seeds is **0.0337**,
at the Latin value, and S_dep declines as the key grows. This is the
data-processing bound in action: I(f(p_last); g(p_first)) <= I(p_last; p_first) =
0.0319 for any functions f, g of the plaintext letters.

### 5. Matched key size (P5: confirmed)

At K = 46-48: BCH 0.4952 vs homophonic 0.0302 (mean) - a ratio of **16x**. The
homophonic cipher needs no key size to be discounted: it can never reach 0.18.

### 6. Homophony dilution (Experiment D, C = 2)

| h | 1 | 2 | 4 | 8 |
|---|---:|---:|---:|---:|
| K | 46 | 92 | 184 | 368 |
| S_dep mean | 0.4952 | 0.4511 | 0.3548 | 0.2178 |
| h2 mean | 3.08 | 4.07 | 5.03 | 5.89 |

Homophony dilutes S_dep (extra glyphs are noise) but the context cipher still
exceeds 0.18 at K = 368, where the simple homophonic cipher is at 0.007.

### 7. Controls and variants (Experiment E)

| variant | C | K | S_dep | h2 | F7b |
|---|---:|---:|---:|---:|---:|
| V-LINE (context stops at line end) | 2 | 61 | 0.4949 | 3.1966 | **0.1759** |
| V-LINE | 24 | 395 | 3.1868 | 2.9302 | **0.1422** |
| V-WORD (context stops at word end) | 2 | 67 | 0.0408 | 3.4454 | 0.0026 |
| V-WORD | 24 | 331 | 0.0982 | **2.4014** | 0.0026 |
| Shuffled plaintext, then BCH (3 seeds) | 24 | 463-467 | **2.03-2.05** | 3.92 | 0.017 |
| Shuffled plaintext, unciphered | - | - | 0.0014 / -0.0011 / -0.0014 | - | - |

The decisive control: after shuffling the plaintext letters within each line -
destroying all language structure, S_dep of the plaintext falls to zero - the
cipher still produces **S_dep ~ 2 bits**. The construction needs no language at
all: it only needs a code whose group for a letter depends on the next letter.
Word-internal conditioning (V-WORD) still reaches 0.098 at C = 24; line-bounded
conditioning (V-LINE) inflates position NMI to 0.14-0.18 because the END context
marks line-final words.

## Pre-registered predictions

| # | Prediction | Measured | Status |
|---|---|---|---|
| P1 | controls exact; C7 agreement <= 0.002 | exact; max diff 0.0003 | confirmed |
| P2 | S_dep(C=1) < 0.05; S_dep(C=2) >= 0.18 (guess >= 0.5) | 0.0319; 0.4952 | confirmed (threshold); magnitude guess missed by 0.005 |
| P3 | 25 <= K_min <= 40 (point 29) | K_min = 29 | confirmed |
| P4 | homophonic < 0.06 always, never 0.18 | max 0.0337 | confirmed |
| P5 | BCH/HOM >= 5 at K = 48 | 16x | confirmed |
| P6 | at crossing h2 > 2.60 and F7b < 0.0113 | 3.0985; 0.0028 | confirmed |
| P7 | shuffled + BCH keeps S_dep >= 1.0 | 2.03-2.05 | confirmed |
| P8 | V-WORD at C = 24 has S_dep < 0.06 | 0.0982 | **refuted** |
| P9 | V-LINE at C = 24 has F7b > 0.05 | 0.1422 | confirmed |

## What this means

1. **S_dep is manufacturable and does not distinguish language from cipher.**
   A bigram-conditioned code reaches ZL's S_dep with a 29-glyph key, and keeps
   S_dep ~ 2 bits on random letters. Any argument that treats S_dep = 0.18 as
   evidence for language is invalid; it is equally evidence for a context-
   dependent code. This directly supports the F1 synthesis remark that the
   anomaly list discriminates nothing until a mechanism lands.
2. **Simple homophonic substitution is the wrong comparison family.** It is
   bounded by the plaintext's own S_dep (0.032) and moves away from 0.18 as the key
   grows.
3. **S_dep alone is insufficient, but the joint profile still bites.** No MAIN BCH
   configuration reaches h2 <= 2.60 (minimum 2.848 at C = 12), and at the crossing
   F7b is 0.0028. Only V-WORD reaches h2 = 2.4014, at S_dep 0.098 and F7b 0.0026.
   ZL is (0.180, 0.0226, 2.2246): every cipher here misses at least one coordinate
   badly. Position NMI is itself manufacturable (V-LINE 0.14-0.18), so it cannot
   be used alone either.
4. **Answer to the workstream question.** Yes - a context-dependent verbose cipher
   creates S_dep by construction, with a minimal key of 29 glyphs; no homophonic
   cipher can; and S_dep by itself cannot distinguish language from cipher.

## Limitations

- One Latin corpus (Caesar); no verse/liturgical Latin control here (the F1
  synthesis lists it as a separate open test).
- The permutation-corrected estimator attenuates large true MI values (0.495
  measured against the 0.531 analytic bound at C = 2); all comparisons are between
  values measured by the same estimator.
- The cipher is an abstract letter code with a synthetic glyph inventory; it
  ignores syllable structure, glyph-shape constraints and the EVA alphabet, so its
  h2 is not directly the Voynich h2.
- Homophone allocation is fixed (proportional to letter frequency); a different
  allocation would change HOM's S_dep curve by at most its noise band.
- The finite-sample null of the S_dep estimator is not exact at very large
  alphabets; at K = 384 (HOM) the null mean is large and the estimate noisy, which
  only makes the homophonic negative more conservative.

## Deviation record

Experiment D was pre-registered with C in {2, 24} and h in {1, 2, 4, 8}. The
C = 24, h > 1 configurations have K up to 3,048 glyphs; the estimator cost grows as
K^2 and would have run for hours. The batch was stopped before any D result was
written or read, and D was reduced to C = 2 (K <= 368). No result was discarded:
none existed at that point.

## Files

- `PRE-REGISTRATION.md` - thresholds and predictions fixed before computation.
- `src/m5lib.py` - cipher, codebooks, metrics, greedy refinement.
- `src/reference.py` - pipeline cross-check against C7.
- `src/exp_a_calibration.py`, `src/exp_b_greedy.py`, `src/exp_c_homophonic.py`,
  `src/exp_d_dilution.py`, `src/exp_e_variants.py`, `src/summarize.py`.
- `data/reference.json`, `data/exp_a.json`, `data/exp_b.json`,
  `data/exp_c_hom.json`, `data/exp_d_dilution.json`, `data/exp_e.json`,
  `data/summary.txt`.
