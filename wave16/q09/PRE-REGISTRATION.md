# PRE-REGISTRATION - Q09: which information would justify a restart?

Workstream Q09, wave 16, Voynich assault, 2026-12-16. Folder: `wave16/q09/`.
Written before any simulation was run. No word of Beinecke MS 408 has a verified meaning.

## Question and source

Q09, from `docs/PISTES.md` ("Après l'étude 154", Codex repo `alxbouchard/voynich-research`):
after the decipherment stop (study 154), **which information would justify a restart - a
demonstrated-alignment gloss, or a reader that predicts hidden elements without changing
rules after each attempt?**

The fuller source statement is in `research/2026-12-15-le-compte-des-lignes/BILAN_FINAL.md`:
a restart would be justified "par exemple si un manuscrit apparenté ... prédisait l'ordre de
plusieurs images et des détails masqués, si une glose lisible avait un rattachement
démontrable à une séquence, ou si une règle figée retrouvait des clés inconnues dans des
exemples réalistes, refusait les faux et prédisait un passage tenu à l'écart."

Two candidate criteria are therefore on the table:

- **A (gloss)**: a readable gloss has a *demonstrable attachment* to a sequence.
- **B (reader)**: a *frozen rule* (i) recovers unknown keys in realistic examples,
  (ii) rejects fakes, and (iii) predicts a held-out passage.

## Claims to be tested

- **H1 (logical)**: B implies A on its predicted elements, but A does not imply B.
  A alone is not a sufficient restart criterion; it becomes one only when it contains a
  held-out prediction with frozen rules, i.e. when it is a special case of B.
- **H2 (charlatan)**: under the natural operationalization of A used in decipherment
  claims - fit the letter-to-sign mapping on all the data, then exhibit the matches - the
  criterion is satisfied on text unrelated to the gloss. Concretely, in a null condition
  (a real Voynich passage aligned to a Latin gloss) the naive level L1 passes in most
  replicates, while the same frozen mapping fails on held-out signs.
- **H3 (power)**: the B test with m held-out discrete predictions at chance p0 has 80%
  power at reader accuracy q only above a computable m; the exact table will be reported.

## Experiment 1 - three-level alignment test

### Inputs (fixed)

- Voynich sign stream: `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt`.
  Lines beginning with `#` are comments. On text lines, remove bracketed material
  `[...]`, `{...}`, `<...>` and `@NNN;` codes. Keep letters `[a-z]`; `.` and `,` are word
  separators. The cleaned corpus is the concatenation of the word tokens (spaces dropped).
  The sign inventory is the **20 most frequent characters** of the cleaned corpus.
- Latin gloss: `wave2/c2-solver/data/latin_plain.txt` (Aulus Gellius), letters only,
  lowercased, folded to the same 20-letter alphabet: j→i, k→c, v→u, w→u, x→c, y→i, z→s.
  Gloss length per replicate L = 300 letters, starting at a uniform random offset.
- Voynich span per replicate: 1200 cleaned signs starting at a uniform random offset
  (wrapping around the corpus if needed).
- Every replicate uses the same alignment engine (below); only the sign stream changes.

### Conditions (100 replicates each, seeds 20261216 + replicate index)

1. `null_real`: S = the 1200-sign Voynich span.
2. `null_shuffled`: S = a uniform permutation of the same 1200 signs.
3. `true_sub`: verbose substitution of the gloss: each gloss letter occurrence emits
   its true sign (a fixed random bijection from the 20 gloss letters to the 20 signs,
   drawn once per replicate) plus 3 filler signs drawn uniformly from a disjoint
   19-symbol filler alphabet, in a random order within each block of 4. N = 1200.

### Alignment engine

Monotone alignment of the L gloss letters to a subsequence of the N signs, every gloss
letter matched, signs skippable:

`A[i][j] = max(A[i][j-1], A[i-1][j-1] + m[i][j])`, `m[i][j] = 1[S[j] == f(G[i])]`,
`A[0][j] = 0`, `A[i][0] = -inf` for i > 0. Match fraction = A[L][N]/L.
Backtracking is deterministic: at (i,j), if `A[i][j] == A[i-1][j-1] + m[i][j]`, take the
match, otherwise skip sign j.

Mapping estimation: initialize f from the proportional alignment (gloss i to sign
`round(i*N/L)`, argmax sign per gloss letter, ties to the lexicographically smallest
sign), then **4 rounds** of (DP alignment -> refit f = argmax sign per gloss letter).

### Three levels

- **L1 (naive)**: keep the final alignment; for 199 random mappings f' (uniform over the
  20 signs, independent per letter) compute the match fraction on the same alignment;
  `p_L1 = (1 + #{>= observed}) / 200`.
- **L2 (corrected in-sample)**: for 99 permutations of S, rerun the whole engine (init +
  4 rounds); `p_L2 = (1 + #{>= observed}) / 100`.
- **L3 (held-out)**: split G at 150 and S at 600. Run the engine on the first halves,
  **freeze f**, then DP-align the second half of G to the second half of S (alignment
  free, mapping frozen); held-out match fraction. `p_L3` from 99 permutations of the
  second half of S with f frozen: `p_L3 = (1 + #{>= observed}) / 100`.

### Pre-registered predictions and thresholds

- **P1**: in both null conditions, `p_L1 < 0.01` in **>= 95%** of replicates.
- **P2**: in both null conditions, `p_L2 < 0.05` in **<= 10%** of replicates.
- **P3**: in both null conditions, `p_L3 < 0.05` in **<= 10%** of replicates.
- **P4**: in `true_sub`, `p_L3 < 0.01` in **>= 90%** of replicates.
- **P5 (descriptive)**: median in-sample match fraction per condition.

P1 failing would mean the naive gloss demonstration is not even easy to satisfy (H2
weakened). P2 failing would mean in-sample structure is being exploited even against
permutations - still not a gloss, but reported. P3 failing would mean the held-out test
is miscalibrated (B flawed). P4 failing would mean the positive control lacks power.

## Experiment 2 - power of a frozen-rule reader (B)

For m independent predictions, each a discrete choice with chance `p0`, a reader with
true accuracy q scores `Bin(m, q)`. Decision at level alpha: accept if the number of
correct predictions h satisfies `P(Bin(m, p0) >= h) <= alpha`.

- `p0 in {1/2, 1/4, 1/26}`, `m in 3..40`, `alpha in {0.01, 0.0005}` (0.0005 = 0.01
  Bonferroni-corrected for 20 competing readers).
- Power `P(Bin(m, q) >= h)` at `q in {0.5, 0.6, 0.7, 0.8, 0.9}`.
- Report h(m), the smallest m with power >= 0.8 for each (p0, q, alpha), and the m
  needed to have any admissible h at all.

No threshold beyond the formulas: this is an exact calculation, not a test.

## Experiment 3 - audit of existing candidates

Each candidate is classified against A and B using only numbers already published in
our reports or in the Codex documents copied in `wave9/q1-open-questions/data/`:

| Candidate | Source |
|---|---|
| C2 unsupervised Naibbe solver | wave2/c2-solver/REPORT.md |
| S127 word-order key | Codex BILAN_FINAL (summary) |
| S154 187-character line count | Codex BILAN_FINAL / RAPPORT |
| S146 crossbar-height association | Codex BILAN_FINAL (summary) |
| S118-S128 Hebrew ranking | Codex BILAN_FINAL (summary) |
| C7 cipher-family comparison | wave5/c7-ciphers/REPORT.md |
| E4 decisive-test design | wave7/e4-decisive/REPORT.md |

Verdict rule: **meets B** iff a frozen rule made held-out predictions, passed a
pre-declared threshold, rejected decoys, and abstained where required. **Meets A only**
iff an in-sample alignment was exhibited without held-out prediction. Otherwise
"not a reading". No new computation for this table.

## Decision rules

- H1 is supported if Experiment 1 shows P1 (L1 passes on nulls), P3 (L3 does not pass on
  nulls) and P4 (L3 passes on the positive control), and the audit finds no candidate
  meeting B.
- H1 is refuted if L1 fails to demonstrate alignment on nulls (P1 fails) while some
  independent reason still makes A sufficient; or if L3 passes on nulls (P3 fails).
- H3 is supported by the computed table; it is a theorem, not a statistical test.
- All outcomes are reported, including failures of P1-P5.

## Deviations

Any deviation (runtime, seeds, a bug fix) is listed in REPORT.md with its reason. No
threshold is changed after seeing results. If the code has a bug revealed by the positive
control, the fix and the rerun are documented; the pre-registered thresholds stay fixed.

## AMENDMENT 1 (written before the full run, after a smoke test)

A smoke run (1 replicate, 2 permutations, temporary parameters) showed that with
N = 1200 signs for L = 300 gloss letters the monotone aligner can match almost the whole
gloss to any text: the in-sample match fraction was 0.82 even on the unrelated Voynich
passage, because every one of the 20 signs occurs about 60 times and a 300-letter pattern
is almost always a subsequence. The test was therefore vacuous in every condition.

Fix, before any full run: the alignment slack is bounded. Primary setting: N = L + delta
with **delta = 30** (10% of the gloss, the nulls / extra elements a cipher may insert).
Robustness setting: **delta = 0** (identity alignment, the strictest case, no slack at
all). All other inputs, levels, metrics and the thresholds P1-P4 are unchanged. The
positive control inserts exactly delta filler signs into the substitution stream. The
held-out split is proportional: G[:150] and S[:round(150*N/L)].
