# C7 cipher families: which cipher or generator family reproduces the Voynich anomaly profile?

Workstream C7, wave 5, Voynich assault, 2026-12-16. Folder: wave5/c7-ciphers/.
Pre-registration: PRE-REGISTRATION.md (written before any ciphertext was
generated or measured). No word is assigned a meaning anywhere in this report.

## Question

The Voynich text has a within-line word-boundary dependency of about 0.18 bits
(~5x Latin prose) and position-class effects ~19x those of Latin, while its
character entropy h2 is unusually low. Can a classical cipher or a
text-generator family reproduce that combination? Seven families were fixed in
advance: homophonic substitution (HOM), nomenclator (NOM), polyalphabetic
Vigenere (VIG), transposition (TRANS), the Naibbe verbose homophonic cipher
(NAIBBE), Timm/Schinner-style self-citation (TIMM) and a Rugg-style grille
caricature (RUGG).

## Data

- Plaintext encrypted by every family: Latin, Gutenberg #218 (Caesar,
  De Bello Gallico I-IV), 20,547 words, rewrapped to the ZL word-count line
  lengths of the C4 equal-size sample (2,584 lengths, mean 7.74).
- References: ZL (EVA-) and IT (EVA-T) paragraph lines, the same C4 sample
  input (wave3/c4-battery/data/corpora_sample.json).
- Every family corpus is saved in data/corpora/. All files are inside this
  folder; the only outside reads are the read-only sources above and the
  verified Naibbe/Timm code from waves 1-2.

## Method

Four features, defined exactly as in wave3/c4-battery (F1, F4, F5, F7) and
wave2/b6-line-grammar:

- **F1 h2** = H(g_{i+1} | g_i) over within-word glyph pairs, plug-in bits.
- **F4 MI within** = I(last glyph of w_i ; first glyph of w_{i+1}) for adjacent
  words in a line, minus the mean over 499 within-line permutations (bits).
- **F5 MI break** = same for last word of line j / first word of line j+1,
  minus the 499-permutation mean.
- **F7a position NMI** = I(EVA suffix class ; position) / sqrt(H(S) H(P)) with
  the b6 suffix classes; EVA corpora only.
- **F7b position NMI** = same with class = last glyph of the word; all corpora.

Glyph units are EVA greedy splits for ZL/IT/NAIBBE/TIMM/RUGG and single letters
for LATIN/HOM/NOM/VIG/TRANS. The metric code reproduces the published C4 values
on the same ZL/IT input to within 0.0004 (h2 2.2246/2.2312, F4 0.1727/0.1572,
F5 0.0131/0.0037, F7a 0.0142/0.0158).

Family implementations: src/ciphers.py (HOM, NOM, VIG, TRANS, RUGG); NAIBBE is
the verified wave-1 implementation (Greshko specification, 78-card deck,
RESPACING 17, unambiguous mode, seed 20261216) and TIMM is the wave-2
caricature, both imported read-only. All seeds and parameters are fixed in
PRE-REGISTRATION.md.

**Verdict rule (pre-registered).** A family matches the anomaly profile if
M1 F4 >= 0.10, M2 F7b >= 0.0113, M3 h2 <= 2.60 and M4 |F5| <= 0.081.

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
   with a long key.
2. **Self-citation copy strength** (same file): raising the Timm copy
   probability from 0.55 to 0.80 to 0.95 does not raise F4 (0.0033, -0.0041,
   -0.0064). Stronger copying of whole words does not approach the Voynich
   dependency either.

## Why no family can reach it by encryption alone

Every word-preserving cipher is a transformation of a plaintext whose own
F4 is 0.0288. Mutual information cannot exceed the source's dependency under
bijective per-symbol substitution, and the measured families all reduce it.
To reach 0.18 bits by encryption, the *plaintext* would already need >= 0.18
bits of last-to-first word-boundary dependency - an order of magnitude above
Latin prose and above Italian prose (0.071). No natural-language or cipher
family tested here comes close; the anomaly has to be created by the
generation or segmentation process, not by a substitution layer.

## Limitations

- F7b uses only the final glyph of a word as its class; F7a is tied to EVA
  suffix classes and is meaningful only for EVA-like corpora. Position effects
  expressed through other word parts (prefixes, length) are not measured.
- RUGG and TIMM are documented caricatures, not the authors' algorithms; the
  conclusions about those families are about the caricatures only.
- h2 depends on the glyph alphabet (EVA vs single letters), so the h2 column
  is not perfectly comparable across corpora; the F4/F7b comparisons are.
- Only one Latin register (Caesar prose) was encrypted. Verse or liturgical
  Latin could have different boundary statistics.
- All ciphertexts keep the Latin word segmentation. If Voynich words are
  chunks of a continuous stream rather than words, none of these families
  models the relevant process.
- F4/F5 are permutation-corrected plug-in estimates; with 17k-79k pairs the
  Monte Carlo error of the null mean is small but the normalisation of Delta
  across alphabets of different size is not exact.

## Next test

1. **Chaining generators**: build a family whose next word is derived from the
   previous word's final syllable (last syllable -> next onset), sweep the
   chain strength, and find the strength needed for F4 = 0.18. This tests
   whether the anomaly is reachable by any simple local mechanism at all.
2. **Resegmentation**: take a continuous glyph stream from a Voynich-like
   generator and cut it into words with a Voynich-like length process; measure
   F4. If arbitrary resegmentation alone produces ~0.18, the anomaly is about
   segmentation, not about the writing system.
3. **Verse Latin** as plaintext for the same family set (E1's open question).
4. Replicate F7b with a richer position model (first/last two glyphs, word
   length) to see which part of the word carries the Voynich position effect.

## Reproduction

    cd wave5/c7-ciphers
    python3 src/reference.py      # C4 implementation check + target profile
    python3 src/run_all.py        # all families, data/results.json, results_table.csv
    python3 src/exploratory.py    # post-hoc key-length and copy-strength checks

Files: PRE-REGISTRATION.md, REPORT.md; src/metrics.py (F1/F4/F5/F7),
src/corpus.py, src/ciphers.py, src/run_all.py, src/reference.py,
src/exploratory.py; data/corpora/*.txt, data/results.json,
data/results_table.csv, data/reference.json, data/exploratory.json.
