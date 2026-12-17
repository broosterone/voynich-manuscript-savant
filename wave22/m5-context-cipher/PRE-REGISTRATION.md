# PRE-REGISTRATION - M5 context cipher

Workstream M5, folder `wave22/m5-context-cipher/`, date 2026-12-17.
Written after reading the project synthesis (`synthesis/f1-matrix/REPORT.md`), E1
(`wave2/e1-bounds`), C7 (`wave5/c7-ciphers`), B6 (`wave2/b6-line-grammar`), B8
(`wave5/b8-neighbors`) and Q62 (`wave21/q62`), and **before any cipher of this
workstream was implemented or any statistic computed on it**.

## Question

Can a context-dependent verbose cipher create S_dep by construction? With a minimal
key: what is the smallest codebook that reaches S_dep = 0.18 (the ZL value)? And does
S_dep distinguish language from cipher at all?

## Known reference values (inputs from earlier waves, not results of this workstream)

- S_dep (within-line boundary dependence, bits): ZL **0.180**, IT 0.166, GC 0.206,
  Latin **0.0318** (E1, natural Gutenberg lines), Naibbe 0.0043, Timm 0.0055.
  In C7's 499-permutation pipeline: ZL 0.1727, Latin 0.0288.
- ZL profile (C7): h2 = 2.2246, F7a = 0.0142, F7b = 0.0226. Anomaly-profile criteria:
  **M1** F4 >= 0.10, **M2** F7b >= 0.0113, **M3** h2 <= 2.60, **M4** |F5| <= 0.081.

## Material

- Plaintext: Latin, Gutenberg #218 (Caesar), `wave2/e1-bounds/data/latin_pg218.txt`,
  normalised exactly as `wave5/c7-ciphers/src/corpus.py:prose_words` (NFD, strip
  combining marks, lowercase, keep a-z runs). Natural line structure of the file,
  empty lines dropped. ~20,547 words over ~2,152 lines, 24 letters.
- References re-computed in-pipeline: ZL lines from
  `wave3/c4-battery/data/corpora_sample.json` (as C7 does), and C7's own
  `wave5/c7-ciphers/data/corpora/LATIN.txt` (ZL-rewrapped Latin).
- Read-only imports for the known-answer cross-check: `wave5/c7-ciphers/src/metrics.py`
  and `corpus.py`. Nothing outside `wave22/m5-context-cipher/` is written.

## Cipher BCH (bigram-conditioned homophonic)

Plaintext is a stream of letters with word boundaries kept (spaces are not letters).

- **Context.** For every letter occurrence i, q_i = the next letter of the stream.
  MAIN design: the stream is continuous, q crosses spaces and line breaks; only the
  final letter of the corpus has q = END. Variant V-LINE: q is restricted to the
  same line, END at every line end.
- **Classes.** Letters are ranked by their frequency as following letters (rank 0 =
  most frequent). For a resolution C (1 <= C <= L, L = number of letters),
  class(q) = min(rank(q), C-1); END is its own class. C = 1 means no context
  (context-free), C = L means the exact following letter.
- **Codebook.** For every (letter p, class c) that occurs, a group of h distinct
  glyphs, disjoint across groups. Glyphs are abstract symbols (integers); h = 1
  unless stated. An occurrence of p with context class c is encoded by a uniformly
  drawn glyph of its group (seeded RNG).
- **Key size** K = h x (number of non-empty groups). This counts every codebook
  entry. A BCH cipher is a valid cipher: the glyph of p identifies (p, c), hence p
  is always recoverable; the context class is what may be lossy.
- **Variant V-WORD** (control): the context never crosses a word boundary; a
  word-final letter has context END; other letters use the class of the next letter
  inside the word.

## Metrics (fixed definitions, same code conventions as E1/C7)

- **S_dep**: adjacent word pairs (w_i, w_{i+1}) inside a line; A = last glyph of
  w_i, B = first glyph of w_{i+1}; statistic I(A; B) plug-in bits; effect
  Delta = I_obs - mean(I_perm), 999 within-line permutations (two-lexsort uniform
  shuffle, seed 20261216), p = (1 + #{I_perm >= I_obs})/1000. S_dep := Delta.
- **Position NMI**: F7b, class = last glyph of the word, positions
  first/second/middle/penult/last on lines of >= 5 words,
  NMI = I(class; position)/sqrt(H(class) H(position)). F7a (EVA suffix classes) is
  not defined for letter-alphabet corpora and is reported only for the ZL reference.
- **h2**: H(g_{i+1} | g_i) over within-word adjacent glyph pairs, plug-in bits.
- A cipher "reaches" S_dep = 0.18 when Delta >= 0.18 with p <= 0.01.

## Experiments (all fixed now)

- **A - class calibration.** C in {1, 2, 3, 4, 6, 8, 12, 16, 24}, h = 1, MAIN.
- **B - greedy minimal key.** Start from the C = 1 codebook. Repeat 40 times: take the
  currently most frequent group (p, Q) and split it into (p, {q*}) and
  (p, Q \ {q*}) where q* is the most frequent following letter in Q. This adds one
  glyph per step; record S_dep (199 permutations on the path, seed 20261216) at every
  K = L + step. The crossing K_min is the first K with Delta >= 0.18; it is then
  re-measured with 999 permutations.
- **C - simple homophonic baseline.** h_l = max(1, round(K p_l)) homophones per
  letter (C7's allocation rule), K in {24, 48, 64, 96, 128, 192, 256, 384}, 5 seeds
  (20261216 + r, r = 0..4).
- **D - homophony dilution.** C in {2, 24}, h in {1, 2, 4, 8}, 3 seeds.
- **E - controls and variants.**
  - E1 identity: C = 1, h = 1 (must equal the Latin S_dep exactly).
  - E2 V-LINE: C = 24, h = 1.
  - E3 V-WORD: C = 24, h = 1.
  - E4 shuffled plaintext: letters shuffled within each line, word lengths kept,
    then BCH C = 24, h = 1, 3 seeds; and the unciphered shuffled text.
  - E5 pipeline cross-check: my implementation vs `metrics.compute` of C7 on C7's
    own LATIN.txt and on the ZL sample lines (h2, F4, F7a, F7b).

## Predictions (fixed before running)

- **P1 (controls).** C = 1 S_dep equals the Latin value to 1e-9 (substitution
  invariance). My h2/F4/F7b agree with C7's `metrics.compute` on the same corpora
  within 0.002 (different permutation seeds/counts).
- **P2 (mechanism).** In A, S_dep(C = 1) < 0.05 and S_dep(C = 2) >= 0.18
  (mechanism: the last glyph carries class(q) and the first glyph carries q, so
  S_dep >= H(class(q)); predicted S_dep(C = 2) >= 0.5).
- **P3 (minimal key).** Greedy crossing 25 <= K_min <= 40 (point estimate 29).
- **P4 (homophonic cannot).** For every K <= 384 and every seed, the homophonic
  S_dep < 0.06; no K reaches 0.18. Rationale: data-processing bound
  I(f(p_last); g(p_first)) <= I(p_last; p_first) = Latin S_dep.
- **P5 (matched K).** At K = 48, BCH S_dep / HOM S_dep >= 5.
- **P6 (joint profile fails).** At the greedy crossing point, h2 > 2.60 and
  F7b < 0.0113 (at most one of M1-M4 can be matched).
- **P7 (language not needed).** BCH C = 24 on the shuffled plaintext keeps
  S_dep >= 1.0, while the unciphered shuffled text has S_dep < 0.01.
- **P8 (word-internal control).** V-WORD at C = 24 has S_dep < 0.06.
- **P9 (line-bounded artifact).** V-LINE at C = 24 has F7b > 0.05 (the line-final
  END context is a position marker), against < 0.0113 in MAIN.

## Decision rules

- The claim "S_dep does not distinguish language from cipher" is **supported** if P2
  holds and a BCH key of K <= 100 reaches 0.18 while no homophonic key does (P4).
- It is **not supported** if no context cipher reaches 0.18 below K = 100 or if the
  homophonic baseline reaches it.
- The claim "BCH reproduces the ZL anomaly profile" is **refuted** unless M2 and M3
  both hold at the crossing point.
- Every prediction is reported as confirmed/refuted with the measured value; a
  refuted prediction is a deliverable, not a failure. Secondary post-hoc numbers are
  labelled exploratory.
