# PRE-REGISTRATION - Q40

Workstream Q40, wave 18, Voynich assault, 2026-12-17. Folder `wave18/q40/`.
This file fixes the design, statistics, controls, thresholds and decision rules
**before** any new statistic of this workstream is computed. No word is assigned
a meaning anywhere in this work.

## Source question

Q40 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (after study 122):

> S122: any other proposed mark must show its trace on the lines and restore
> reserved elements; frequency resemblance alone is not enough.

The repository's own state is `open`; our map records `partial` (wave2/e1-bounds,
wave7/g3-positional-null: reserved permutations and positional nulls used, on our
own statistics). Source studies read before this registration (content only, no
new statistic): S121 `research/2026-12-15-cinq-mots/RAPPORT.md` +
`PROTOCOLE.md`, S122 `research/2026-12-15-marques-doubles/RAPPORT.md` +
`PROTOCOLE.md` + `RECOPIE.md` + `BILAN.md`, and `docs/PISTES.md`.

## What Q40 asks, operationally

The sentence is a **criterion on proposed marks**, not a single yes/no claim. It
has three clauses, which this workstream makes separately executable:

1. **"show its trace on the lines" (T1).** The round-15 mechanism (Knapp & Zora,
   reproduced in S122) appends one fixed mark to the eighth word of each
   simulated 8-word row, even when that word is emptied. This yields a
   recopy-surviving consequence, stated in RECOPIE.md: between two marks there
   are at most seven visible groups, so **every window of 8 consecutive whole
   groups contains at least one group ending with the mark**.
2. **"restore reserved elements" (T2).** The same mechanism writes some letters
   with a second, special sign ("mark"): at most 4 distinct marks, at most 9
   bases, at most 3 optional bases, a mark never starts a word, two marks are
   never adjacent, a base never carries two different marks. The marks are
   signs *reserved* for that use, never ordinary letters. A proposal must
   recover such a reserved set and account for the signs it explains.
3. **"frequency resemblance alone is not enough" (T3).** Matching aggregate
   frequencies must not count as evidence for a mark.

Two readings of "reserved elements" are kept and handled together: (i) signs
reserved by the simulation as marks; (ii) positions left unexplained
("reserves") in a reading. Operationally both reduce to: the sign set claimed
as marks must be recoverable and must cover the claimed positions.

## Data

- Primary: `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-). Replication:
  `IT2a-n.txt` (EVA-T). GC2a (v101) is not analysed: its alphabet is not EVA
  and its glyph names are not comparable (same exclusion as E1).
- Parser: read-only copy of `wave2/b6-line-grammar/src/ivtff.py`.
- Control language: `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg
  #218), copied into `data/`.
- Reused read-only results: `wave2/e1-bounds/REPORT.md` (S_dep = 0.1800 bits,
  ZL), `wave7/g3-positional-null/REPORT.md` (position classes do not explain
  that dependence: observed 0.1728 vs POS -0.0030 bits, 20k sample).
- All new files stay in `wave18/q40/`.

## Text preparation (fixed now)

- Tokens: IVTFF tokens, apostrophes removed, kept only if `^[a-z]+$.`;
  uncertain readings `[a:b]` use the first option; tokens carrying `@ ? < >
  digits` or high-ascii are dropped (`?.` positions are recorded as FREE).
- Glyphs: greedy EVA longest match over `cth ckh cph cfh ch sh`, else one
  character, lowercased (same as E1).
- Prose: loci whose IVTFF meta field contains `P0`. Segments never cross a
  page, a paragraph boundary, or a drawing interruption (`<->`, `<~>`).
- Hand: `$H=1` / `$H=2` from the page header; pages without a header are
  "unknown" and used only in the pooled analysis.
- Direction: left-to-right (LTR, primary) and right-to-left (RTL: rows
  reversed; the mark is then looked for as the **first** glyph of a group).

## T1 - trace on the lines

Windows: all runs of 8 consecutive groups in the prepared sequence.

- **T1a (primary, concatenated):** within each segment as defined above,
  crossing visible line breaks is allowed (a recopy moves line breaks, not
  word order). This is the version that survives recopying.
- **T1b (secondary, strict RECOPIE convention):** windows entirely inside one
  visible row.

For each candidate sign `m` (any glyph observed in final position of a clean
group, LTR; initial position for RTL):

- `cov(m)` = covered windows / total windows, where a window is covered if
  some group in it ends with `m` (starts with `m` for RTL), or contains a FREE
  position (primary; the FREE positions are "entirely free and may stand as
  marks" per RECOPIE). Sensitivity: FREE excluded from the window instead.
- `E(m)` = minimum number of additional mark positions needed so that every
  window is covered. Uncovered windows are intervals of group indices; the
  minimum stabbing set of intervals is computed exactly by the greedy
  right-endpoint algorithm, summed over segments.
- Best sign: `m*` = argmin E(m), ties broken by larger cov(m), then by
  larger frequency of m.

**Decision rule.** The literal fixed-mark mechanism is *compatible* iff
`min_m E(m) = 0` in T1a (with the alternate direction counted separately).
Otherwise it is *incompatible*, and `min_m E(m)` is the minimum number of
extra mark positions a recopy/irregular explanation would need. Reported for
ZL and IT, pooled and per hand, both directions, T1a and T1b.

**Positive control (power).** Latin prose cut into segments with ZL's exact
segment length sequence; a reserved synthetic sign `§` appended to every 8th
word (100%, and degraded variants with presence probability 0.9, 0.75, 0.5,
placing the mark on the 8th word with that probability and otherwise on no
word). 200 replicates per level, seeds 20261216+r. Success = `m*` is `§` and
E(§) = 0. Pre-registered: at 100% presence success in >= 95% of replicates
(identification), and report the level at which success drops below 50%
(detection limit). A second control appends the ordinary EVA sign `y`
instead of `§` to measure ambiguity when the mark is not reserved.

**Adversarial decoys (T3).** On the marked Latin control and on ZL:
- D1: permute the final glyphs of groups within each line (exact per-line and
  global final-sign multiset preserved, word lengths preserved).
- D2: permute glyphs within each word (word lengths and global glyph
  inventory preserved).
Report T1a for both: the pre-registered claim is that D1 keeps every
final-sign frequency exactly while its T1a verdict is at least as bad as the
original's (E_D1 >= E_original). On the 100%-marked Latin control, the
demonstration is: marked text E = 0, D1 of the same text E > 0, frequencies
identical by construction.

## T2 - reserved elements (secondary marks)

Interior words: words at positions 2..n-1 of a row (first and last words
excluded, as in S122's protocol).

- Admissible mark set `I0` = signs with **zero word-initial occurrences** in
  the whole prepared corpus (a mark never starts a word). Reported for ZL, IT.
- For `m` in `I0` and base `b` != `m`, `c(b,m)` = number of occurrences of
  `m` immediately after `b` in interior words.
- `M(Mset)` = maximum explained occurrences with mark set `Mset` (|Mset| <= 4),
  bases disjoint from `Mset`, at most one mark per base, at most 9 bases:
  greedy on the sorted weights `c(b,m)` with distinct bases (optimal for this
  partition matroid). `Mmax` = max over Mset, exact enumeration if |I0| <= 14
  (else top-14 by individual weight, stated in the report).
- Share = `Mmax` / (number of sign occurrences in interior words), with a
  95% interval from 200 line-bootstrap resamples.

**Decision rule.** A mark family is *identifiable* iff, in the positive
controls, the maximal (mark set, base set) is unique and exact in >= 95% of
runs (S122's criterion). The manuscript's T2 result is reported as a ceiling:
it is an upper bound on what any round-15-style family could explain.

**Positive control.** Latin prose, 4 reserved synthetic marks and 9 bases
(the 9 most frequent letters, one mark assigned to each base, each base
occurrence carrying its mark with probability 0.5), 50 replicates. Success =
exact recovery of the mark set and base set by the same enumeration.

## T3 - frequency resemblance alone

Aggregate statistics computed on ZL and on D1: distribution of final glyphs
(should be exactly equal), word-length distribution (exactly equal), h2 and
within-line MI (E1/G3 definitions, 999 permutations). A mark proposal based on
these numbers cannot be distinguished from D1 by them; only T1/T2 can. Report
the exact multiset equality as a logical fact (`tv = 0`) and the T1 contrast.

## Pre-registered hypotheses

- **H1.** `min_m E(m) > 0` for ZL and IT in T1a (literal mechanism incompatible).
- **H2.** `I0` is empty, or `Mmax` share < 7% of interior sign occurrences
  (below the 25.57% lower end of the simulation controls' 25.57-40.15% range in
  S122), so no reserved-set proposal reaches the mechanism's own rates.
- **H3.** Positive control passes (>= 95% identification at 100% presence) and
  D1 fails T1a on marked text while matching frequencies exactly.
- **H4.** For the best sign of ZL, observed T1a coverage is not above the
  97.5 percentile of coverage under random placement with the same per-group
  rate (999 permutations of the final-sign sequence within the segment), i.e.
  no line-periodicity signal.

## Overall verdict rules

- Q40 is *closed negatively* (the literal mark mechanism is refuted, and no
  reserved-set proposal survives) iff H1 and H2 hold and H3's positive control
  passes.
- Q40 is *closed positively* iff `min_m E(m) = 0` and the sign is reserved in
  the T2 sense.
- Otherwise *partial*: the report states exactly which clause fails, what is
  missing, and why the remaining alternatives are not decidable from text
  alone (marks coinciding with ordinary units, context-dependent choice,
  arbitrary block sizes - S122's own protocol lists the first two as outside
  its criteria).

Honest reporting: every negative is reported, including failures of the
controls. The T1 result does not depend on the T2 result and vice versa.
