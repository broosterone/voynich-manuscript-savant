# C4 battery - PRE-REGISTRATION

Workstream C4 (discriminative feature battery), wave 3, Voynich assault, 2026-12-16.
Folder: `wave3/c4-battery/`. Written and saved **before any feature value was computed**
(only file formats and availability were inspected).

## Question

Which known production process does the Voynich text most resemble on a
10-feature statistical fingerprint: natural-language prose (Latin, Italian),
a Naibbe-style verbose homophonic cipher, a Timm/Schinner-style self-citation
generator, or word-shuffled Voynich? And which of the features actually
discriminate between these corpora?

No word is assigned a meaning anywhere in this workstream.

## Corpora (7)

All Voynich material is read-only shared data; all generated files stay in this folder.

| id | description | source | md5 |
|---|---|---|---|
| ZL | Voynich, EVA- transcription ZL3b | `tmp/voynich-2026-12-16/ZL3b-n.txt` | 1b9c653b4194b6841cb2f010558de1c8 |
| IT | Voynich, EVA-T transcription IT2a | `tmp/voynich-2026-12-16/IT2a-n.txt` | 0e7b3a6a3053c7d35a52feed8ff103de |
| NAIBBE | Naibbe verbose homophonic ciphertext of Caesar (Gutenberg #218), 2026-12-16 run | `wave1/c1-naibbe/data/naibbe_ciphertext.txt` | bea0906badbd314d65237082b1eeb912 |
| TIMM | Timm/Schinner-style self-citation caricature, 38,000 words, ZL line lengths | `wave2/e1-bounds/data/timm_selfcitation.txt` | 494fe25e52fbad2c0b365157d99f1678 |
| SHUF_V | ZL equal-size sample, words shuffled within each line | derived here, seed 20261216 | - |
| LATIN | Caesar, *De Bello Gallico* I-IV, Gutenberg #218, prose | `wave2/e1-bounds/data/latin_pg218.txt` | (see data/input_hashes.txt) |
| ITALIAN | Manzoni, *I promessi sposi*, Gutenberg #45334, prose | fetched 2026-12-16, `data/pg45334_raw.txt` | e41e911169bac728e2f763a8737b9131 |

Notes fixed in advance: NAIBBE and LATIN share the same underlying text (ciphertext and
its plaintext), so they are not statistically independent; this is reported, not hidden.
ITALIAN is 19th-century narrative prose, not 15th-century Tuscan; genre and period are
confounds that this battery cannot remove.

## Tokenisation and glyph units

- **Voynich-family corpora (ZL, IT, NAIBBE, TIMM, SHUF_V).** Loci lines parsed from IVTFF
  (ZL, IT) with the parser of `wave2/b6-line-grammar/src/ivtff.py`; only paragraph-type
  (`P`) lines are used. Glyph units by greedy longest match over
  `cth ckh cph cfh ch sh`, else one character. Apostrophes are deleted from tokens;
  a token is kept only if it matches `^[a-z]+$` (this drops `@NNN`, `?`, brackets, digits).
  NAIBBE and TIMM are plain space-separated EVA text and are filtered the same way.
- **Latin/Italian.** NFD, combining marks removed, lowercased; every character outside
  `a-z` becomes a separator; empty strings dropped. No stemming, no stopword removal.

Word = token. No other normalisation.

## Equal-size sample (primary)

Every corpus is cut to its first complete lines whose cumulative clean-token count is
`>= 20,000` (the crossing line is kept whole; typical result 20,000-20,100 tokens).
SHUF_V is built by shuffling the words of the ZL sample within each line (same line
lengths), seeded RNG 20261216. The full-size corpus is analysed as a secondary matrix.

## Features (10)

Notation: a word is a glyph sequence g1..gm; alphabet = glyph inventory of the corpus.

1. **F1 h2_char** - second-order character entropy, bits:
   `h2 = H(g_{i+1} | g_i)` over all within-word adjacent glyph pairs, plug-in estimator
   (`H(pair) - H(g_i)`). No word-boundary symbols.
2. **F2 H_word** - word unigram entropy in bits, plug-in over the word distribution.
   Secondary: Miller-Madow correction and `H/log2(V)`.
3. **F3 zipf_slope** - |OLS slope| of `log10(count)` on `log10(rank)`, ranks 1..1000,
   types sorted by descending count.
4. **F4 mi_within** - within-line word-boundary MI, permutation-corrected, bits:
   for each adjacent word pair in a line, A = last glyph of w_i, B = first glyph of
   w_{i+1}; effect `Delta = I(A;B) - mean(I_perm)`, null shuffles B within each line
   (199 permutations, seed 20261216). Secondary: `Delta / min(H(A),H(B))`.
5. **F5 mi_break** - across-line-break MI, same A/B coding, pairs = (last word of line j,
   first word of line j+1); null shuffles B across all breaks (199 permutations).
6. **F6 edge_coupling** - `I(F;L | b)` for words with >= 3 glyphs, F = first glyph,
   L = last glyph, b = length bucket (3,4,5,6,7,8+), minus permutation mean
   (L shuffled within buckets, 199 permutations).
7. **F7 pos_nmi** - suffix class x position NMI: suffix classes
   `-edy,-dy,-aiin,-ey,-ol,-ar,-al,-or,-in`, else `other` (longest match first);
   positions first, second, middle (3..n-2), penultimate, last; lines with >= 5 tokens;
   `NMI = I(S;P) / sqrt(H(S) H(P))`. Secondary: b6-compatible `I/H(S)` and Cramer's V.
8. **F8 hapax_rate** - types with count 1 divided by number of types V.
   Secondary: share of tokens that are hapax.
9. **F9 h1_char** - character unigram entropy over the within-word glyph stream, bits.
10. **F10 mean_word_len** - mean glyphs per word.

These replicate the definitions of wave2 E1 (F4, F5, F6) and B6 (F7) so that the
battery is not a new ad-hoc set; the remaining features are standard text statistics.

## Nearest-profile method

- z-score each feature across the 7 corpora (mean 0, SD 1, population SD).
- Voynich profile V = mean of the ZL and IT z-vectors (two transcriptions of one text).
- Class centroids: LANGUAGE = mean(LATIN, ITALIAN); CIPHER = NAIBBE;
  GENERATOR = TIMM; SHUFFLE = SHUF_V.
- Distance = Euclidean distance in the 10-dimensional z-space.
- **Verdict rule (fixed before looking):** name the nearest class only if its distance
  is at least **1.0 z-unit** smaller than the second-nearest; otherwise "undecided".
- Per-feature nearest corpus: smallest |z_V - z_c| for each feature.
- Stability: leave-one-feature-out verdicts (10 reruns); report how often the nearest
  class changes. Rank correlation (Spearman) between ZL and IT z-vectors.

## Sensitivity analyses (reported, not used to change the verdict)

- Full-size corpora (all clean tokens) instead of the equal-size sample.
- ZL-length rewrap: every corpus re-wrapped into lines with the ZL line-length sequence
  (same seeded RNG order as ZL) for the line-dependent features F4, F5, F7.
- Both transcriptions kept separately; GC (v101) is not in this battery because its
  digit-bearing tokens break the pre-registered glyph filter (as in wave2 E1).

## Decision rules

- A feature is called **discriminative** if the spread (max - min) of its raw values
  across the 7 corpora exceeds 10% of the mean absolute value, and **non-discriminative**
  otherwise; both outcomes are reported.
- No p-value is attached to the nearest-profile verdict: with 7 corpora and 4 class
  representatives this is a descriptive device, not a hypothesis test. Permutation
  p-values are reported only for F4-F6 in each corpus (199 permutations, floor 0.005).

## What this battery does and does not decide

- **Does:** locate the Voynich fingerprint among a small set of known production
  processes; show which features carry the discrimination; check transcription
  robustness (ZL vs IT); flag features where all controls agree (uninformative).
- **Does not:** assign meaning; prove language, cipher or hoax; test all ciphers
  (only one Naibbe-style homophonic cipher) or all generators (only one Timm/Schinner
  caricature); remove alphabet-size, genre, line-length or sample-size confounds;
  establish causality. A nearest-profile result is a resemblance, not an identification.

## Implementation

Python 3.14.4, numpy 2.4.2, scipy 1.16.3. Scripts in `src/`: `build_corpora.py`,
`features.py`, `analyze.py`. All RNG seeded 20261216. Permutations: 199.
