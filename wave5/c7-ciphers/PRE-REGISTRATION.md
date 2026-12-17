# C7 cipher families - PRE-REGISTRATION

Workstream C7, wave 5, Voynich assault, 2026-12-16.
Folder: wave5/c7-ciphers/. Written before any ciphertext was generated or
measured. The only values computed before this file are the ZL/IT/Latin
reference metrics (src/reference.py, data/reference.json), which are the target
profile and an implementation check, not cipher results.

## Question

Which classical cipher or text-generator family can reproduce the Voynich
anomaly profile - in particular the within-line word-boundary dependency
(about 0.18 bits, ~5x Latin) and the position-class effects - while keeping the
low character entropy h2 and the low across-break dependency?

## Data

- **Plaintext (the only text encrypted):** Latin, Project Gutenberg #218
  (Caesar, De Bello Gallico I-IV), file wave2/e1-bounds/data/latin_pg218.txt,
  normalised to a-z words exactly as wave3/c4-battery did: 20,547 words.
- **Line structure:** the Latin word sequence is rewrapped to the ZL
  word-count line lengths of the C4 equal-size sample (2,584 lines, mean 7.74
  words). Every family uses the same word sequence and the same line
  structure, so F4/F5 are comparable across families and to ZL.
- **Voynich references (read-only):** ZL and IT paragraph lines from
  wave3/c4-battery/data/corpora_sample.json (same input as C4).

## Metric definitions (fixed; identical to C4 F1/F4/F5/F7)

Glyph units: EVA greedy split (cth ckh cph cfh ch sh, else char) for
ZL/IT/NAIBBE/TIMM/RUGG; single letters for LATIN/HOM/NOM/VIG/TRANS.

- **F1 h2** = H(g_{i+1} | g_i) over within-word glyph pairs, plug-in bits.
- **F4 MI within** = I(last glyph of w_i ; first glyph of w_{i+1}) for adjacent
  words in a line, minus the mean over 499 within-line permutations
  (Delta, bits).
- **F5 MI break** = same coding for last word of line j / first word of
  line j+1, minus 499-permutation mean.
- **F7a position NMI** = I(EVA suffix class ; position) / sqrt(H(S) H(P)),
  suffix classes of b6-line-grammar (-edy -dy -aiin -ey -ol -ar -al -or -in,
  else other), lines of >= 5 words. EVA corpora only (for letter alphabets the
  EVA suffixes are meaningless).
- **F7b position NMI** = same with class = last glyph of the word. Computed
  for all corpora; this is the scheme used for the verdict on position
  effects.

Implementation check (passed before registration): on the C4 sample lines my
code gives ZL h2 2.2246, F4 0.1727, F5 0.0131, F7a 0.0142 and IT h2 2.2312,
F4 0.1572, F5 0.0037, F7a 0.0158; deviations from the published C4 values are
<= 0.0004.

### Target profile (reference values, computed before registration)

| corpus | h2 | F4 MI within | F5 MI break | F7a suffix | F7b lastglyph |
|---|---|---|---|---|---|
| ZL | 2.2246 | 0.1727 | 0.0131 | 0.0142 | 0.0226 |
| IT | 2.2312 | 0.1572 | 0.0037 | 0.0158 | 0.0243 |
| LATIN (rewrapped) | 3.1377 | 0.0288 | 0.0304 | 0.0021 | 0.0012 |

## Families (7), all parameters fixed now

All use seed 20261216 (independent random streams per family).

1. **HOM** - context-free homophonic substitution. 64 homophones over Latin
   letters, allocated proportionally to frequency: n_h(l) = max(1, round(64 p_l)),
   each homophone a distinct 1- or 2-letter string over a-z (not starting with
   z), drawn uniformly per occurrence.
2. **NOM** - nomenclator-style: HOM plus code groups for the 40 most frequent
   Latin words (two-letter codes z + distinct letter); a listed word is coded
   with probability 0.8, otherwise spelled homophonically.
3. **VIG** - Vigenere, key VOYNICH, a-z letters only, spaces preserved.
4. **TRANS** - columnar transposition: concatenate letters (spaces removed),
   pad with x to a multiple of 7, write rows of 7, read columns in key order
   [3,0,5,1,6,2,4], re-cut to the original word lengths and line structure.
5. **NAIBBE** - wave1/c1-naibbe implementation (Greshko spec), published
   tables, 78-card deck, RESPACING 17, unambiguous mode, no space deletion,
   applied line by line to the rewrapped Latin.
6. **TIMM** - wave2/e1-bounds/src/timm_schinner.py caricature (copy 0.55,
   mutate 0.30, new 0.15, ZL line lengths), 20,547 words.
7. **RUGG** - Rugg-style grille caricature. 12x12 table: row i = onset i,
   column j = nucleus+coda j (EVA-like syllables). Grille with 5 holes at
   fixed offsets; at each step read the 5 cells in hole order, then move the
   grille one column right (wrap) with p = 0.7 or to a random cell with
   p = 0.3. Word = syllables until a break (p = 0.35 after each syllable,
   minimum 1); line breaks follow ZL lengths. Not Rugg's tables or rules.

## Verdict rule (fixed before results)

A family **matches the anomaly profile** if all four hold:

- **M1 within-line dependency:** F4 Delta >= 0.10 bits (>= 58% of ZL, 3.5x
  the Latin plaintext, above the maximum independent C4 control 0.071).
- **M2 position effects:** F7b >= 0.0113 (half of ZL's 0.0226).
- **M3 entropy signature:** h2 <= 2.60 bits (below every natural-language
  control 3.08-3.14; covers ZL/IT +/- 0.37).
- **M4 break signature:** |F5 Delta| <= 0.081 bits (inside the C4 control
  range).

Full match = M1-M4; partial match = exactly three; otherwise no match. The
anomaly-specific pair M1 + M2 is also reported separately, since those are the
two features on which the Voynich lies outside every C4 control.

Descriptive distance to the ZL profile, for ranking only:
d = sqrt( ((F4-0.1727)/0.1727)^2 + ((F7b-0.0226)/0.0226)^2 +
((h2-2.2246)/1.0)^2 + ((F5-0.0131)/0.05)^2 ).

## Controls

- LATIN plaintext, same line structure (floor for F4/F7b).
- ZL and IT references (target).
- The permutation nulls inside F4/F5 are per-corpus controls for alphabet size
  and pair count.
- All negatives are reported. No family parameter is changed after seeing the
  results; any tuned variant is labelled exploratory and cannot enter the
  verdict.
