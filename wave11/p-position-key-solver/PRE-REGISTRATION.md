# P position-key solver - PRE-REGISTRATION

Workstream P (position-key solver), wave 11, Voynich assault, 2026-12-16.
Folder: `wave11/p-position-key-solver/`. Written before any statistic of this workstream was
computed. I had read PR #8 of the parallel project, the JF10R/voynich README, the
alxbouchard `docs/VEILLE_2026-12.md` lines about position effects, and the exp15 transducer
header before writing this. No number of this workstream existed yet.

## 1. Question and source

**Question.** Does the Voynich text carry a *position-dependent key* - a cipher whose key
changes with the position in the line or in the word - and can a solver recover such a key
on controls where the answer is known?

**Source.** PR #8 of `alxbouchard/voynich-research` (docs entry pointing to the external
`JF10R/voynich` project). Its exposition of `exp15` includes exactly the position-key
cipher families: an *Alberti 4-register* cipher (register switches along the text, i.e. the
key depends on position) and a *Volvelle 17-phase rotor*. The veille document also cites
Kinnison's "positional entropy collapse" (entropy by position in the word) and notes that
no generator or language reproduces the position effects in the line. Our project has no
independent replication of a solver for this family; this workstream is that replication,
with known-answer calibration and a pre-registered attempt on ZL.

## 2. Data (read-only inputs)

| corpus | source | status |
|---|---|---|
| ZL | `tmp/voynich-2026-12-16/ZL3b-n.txt` via `wave1/b1-corpus/data/tokens_zl.jsonl` | Voynich (EVA-) |
| IT | `tmp/voynich-2026-12-16/IT2a-n.txt` via `wave1/b1-corpus/data/tokens_it.jsonl` | Voynich (EVA-T) |
| LATIN | `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg #218) | natural language |

Preprocessing fixed in advance:
- ZL/IT: paragraph lines only (`meta` matching `^[@+=&*]P`), tokens kept as in the jsonl.
  Symbol stream = the characters of the tokens (EVA glyphs are single characters in ZL).
  Alphabet = all characters occurring >= 50 times in ZL, m_ZL reported.
- LATIN: lowercase, keep `a-z` and spaces; a "line" is a physical line of the file; empty
  lines dropped.
- All texts are used whole (no sampling): power matters and the null is matched.

## 3. Cipher family and solver

**Family (primary).** Alphabet of `m` symbols. Position schedule with period `P`: at
position `t` in its unit (line or word) the symbol is enciphered with a Caesar shift
`k[t mod P]` (a substitution that is a cyclic shift of the alphabet; the classic
Alberti-disk / Vigenere step). The schedule **resets at the start of every unit**. Three
axes:
- `line`: `t` = symbol index from the start of the line.
- `word`: `t` = symbol index from the start of the word.
- `wordindex` (ZL only): `t` = word index in the line; every symbol of the word gets the
  same shift.

**Solver.**
1. Lines are split into 5 folds (seeded shuffle, seed 20261216). For each fold the other
   four folds are training, the fold is held out.
2. For each candidate `P`:
   - `LL_base`: held-out log-likelihood of one smoothed distribution over all positions,
     estimated on training.
   - `LL_free(P)`: held-out log-likelihood of one independent smoothed distribution per
     class `t mod P` (this detects *any* position dependence, cipher or plaintext).
   - `LL_align(P)`: held-out log-likelihood of a **shared** distribution `q` plus one shift
     `s_j` per class (the position-key model). `q` and `s_j` are fitted on training by
     coordinate ascent: initialise `s_j = 0`, then iterate "re-estimate each `s_j` by
     maximum correlation of the class histogram with `q`" / "re-estimate `q` from the
     unshifted pooled counts". `s_0 = 0` (global shift is unidentifiable and fixed).
   - `G_free(P) = LL_free(P) - LL_base`; `G_align(P) = LL_align(P) - LL_base`; in bits.
   - Penalties (BIC): `pen_free = (P-1)(m-1)/2 * log2(N)`;
     `pen_align = (P-1)/2 * log2(N)` (the `P-1` effective shifts; `q` is common to both
     models). `S_free(P) = G_free - pen_free`, `S_align(P) = G_align - pen_align`.
3. Period estimate: `Phat_align = argmax_P S_align(P)`, `Phat_free = argmax_P S_free(P)`,
   over the candidate grid.
4. Significance: permutation test. One permutation = draw `r_line ~ U{0..P-1}` per line
   (independently) and use class `(t + r_line) mod P`; this keeps the text and its
   within-line structure intact and destroys only the alignment between key schedule and
   text. Statistic = max over `P` of `S_align(P)` (same for free). 200 permutations,
   `p = (1 + #{null >= obs}) / (1 + 200)`.
5. Key recovery (when `Phat` is fixed): `s_j` up to a global offset; accuracy is reported
   up to the best global offset.

Candidate grids (fixed): line axis `P in 2..12`; word axis `P in 2..8`; wordindex axis
`P in 2..12`. Period 1 is the no-key model and is never a "detection".

## 4. Controls (known answer)

Each control uses the same line lengths and the same alphabet as its base text.

- **POS_CTRL_shift-LATIN**: LATIN plaintext, Caesar position key on the `line` axis with
  `P0 in {3, 5, 7, 10, 17}` (17 only for the grid check, not part of the grid: it is
  reported as out-of-grid), shifts drawn uniformly from 0..m-1, 5 seeds each. Run inside
  the same `P in 2..12` grid; for `P0 = 17` the expected behaviour is a multiple of the
  schedule's observable structure (17 is prime, so nothing smaller fits); it is reported
  descriptively, not as a pass/fail.
- **POS_CTRL_shift-ZL**: ZL as plaintext, `P0 in {5, 7, 10}`, 5 seeds (target-matched:
  same alphabet, same line lengths).
- **NEG_CTRL_plain-LATIN / NEG_CTRL_plain-ZL**: unenciphered text, 20 runs each (run =
  fold split with a different seed for the folds? No - the folds are fixed; a run =
  a permutation of the alphabet? Simplest: the same text analysed once per axis; the
  "20 runs" are 20 independent null permutations compared against the observed
  statistic, i.e. calibration of the p-value, plus the observed p itself). Reported:
  observed p per axis and the fraction of 20 null draws with p < 0.05.
- **NEG_CTRL_randomkey**: a fresh random shift per line (not periodic), 5 seeds, on
  LATIN and ZL. Must not yield a stable period.
- **NEG_CTRL_shuffled**: symbols shuffled within each line of ZL/LATIN, 5 seeds.

## 5. Decision rules (fixed)

- **D0 solver validity.** C1: the positive control recovers `P0` and >= 90 % of shifts (up
  to global offset) in >= 90 % of the 25 LATIN runs. C2: the negative controls
  (plain, randomkey, shuffled) are flagged (p < 0.05) in <= 10 % of runs. If D0 fails, the
  ZL result is reported as descriptive only and no claim is made.
- **D1 ZL position key detected.** Family-wise p < 0.05 after Bonferroni over the three
  axes (alpha per axis 0.05/3), on the aligned statistic, in ZL; and the same period
  (`Phat` within +-1) must be significant in IT. Otherwise: negative.
- **D2 key rather than position effect.** `S_align(Phat) > 0` and `G_align(Phat) >=
  0.75 * G_free(Phat)` (the position dependence is explainable by relabeling, not only by
  distribution-shape changes). Otherwise: "position effect, not a key".
- **D3 key recovery on ZL.** If D1 and D2 hold, estimate the shift schedule on all data
  and test the decoded text with an independent criterion (bigram log-likelihood under a
  first-order model fitted on held-out folds of the *decoded* text vs the *undecoded*
  text; a real key must improve held-out bigram likelihood). Threshold: improvement
  > 0.01 bit/symbol. If D1 fails this is not run.

Exploratory (never used to overturn D1-D3): the free statistic, the wordindex axis,
Currier A/B split, continuous (non-resetting) key, permutation keys instead of shifts.

## 6. What a positive would mean, and what a negative means

A positive on ZL would mean the symbol distribution depends on position in a way that is
explained by a periodic Caesar relabeling, beyond what plaintext position effects produce
in the matched controls - evidence for a position-dependent key. A negative would mean
either no such key at the tested periods, or a key whose periods/axes lie outside the
grid. Neither outcome deciphers anything; the deliverable is the calibrated solver and
the honest verdict.
