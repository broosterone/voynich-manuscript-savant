# Q08 - PRE-REGISTRATION

**Question (Q08, from `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`).** Study 155 of
alxbouchard/voynich-research compared line-final words with the first word of the next line:
"a weaker effect than the one tested remains possible; should the search continue without
changing final lengths?"

**Written before any new computation.** Known in advance: the public S155 report, its
protocol and methods, and its published result tables (inventory, orders, calibration,
decision). Those public numbers are replication targets, not new results. What is new here
is an extended power analysis of the S155 test; none of its numbers has been computed yet.

## Data

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (SHA-256 bf5b6d4a...beccafc) and
  `IT2a-n.txt` (7f27a8b0...536fb5): the exact files S155 pins. Read-only.
- No images, no new pages, no other transcription.

## Fixed rules (from S155, not changed)

The S155 reading is kept exactly: P0 prose rows of one Currier language, paired explicit
paragraph tags, known hand, runs broken at any panel/hand/paragraph/reading change, both
loci touching a `=` mark excluded, a border field ambiguous if it is empty, a ligature,
an uncertain reading or an uncertain space. A join scores 1 iff the last word of a line
and the first word of the next are both legible, distinct, at least 3 characters, and end
in the same two EVA characters. Whole-line interior permutations keep both endpoints of
each run fixed. The quadruple test partitions each run from its start into disjoint blocks
ABCD vs ACBD and counts wins, losses and ties.

## Tests (new work)

**T1 - Replication of S155 (gate).** Reimplement S155 from its published source files
(lines155.py, orders155.py) and require, on Currier B:
- inventory: ZL 269 runs / 1789 lines / 1520 junctions / 379 quads; IT 270 / 1788 / 1518 / 377;
- observed score 104 (ZL) and 121 (IT); exact expectation 101.63575 and 116.890925;
- quadruples: 52 wins / 46 losses / 281 ties (ZL), 59 / 51 / 267 (IT);
- Monte Carlo reference (19,999 shuffles, published seeds) within 0.5 of the published mean.
If any of these fail, report the deviation honestly and treat later numbers as
"implementation not exactly validated". No adjustment of the port after the fact is allowed
beyond fixing outright bugs, each of which must be reported.

**T2 - Power curve (new).** For w in {1.0, 1.1, 1.25, 1.5, 2.0}, simulate 4,000 synthetic
manuscripts exactly as S155's calibration does (per run, a pool of 512 interior orders; an
order drawn with probability proportional to w^(score)). Power = fraction of synthetic
manuscripts whose total score reaches the pre-registered 0.025 threshold (the 97.5th
percentile of the reference distribution, +1). Report the binomial standard error.

**T3 - Upper bound on w from the observed data (new).** For each edition, find the largest
w at which the observed score is not in the lower 5% tail of the synthetic distribution,
i.e. solve P_w(T <= T_obs) = 0.05 by interpolation on a grid. This is a one-sided 95%
compatibility bound: w above it is excluded, w below it is not.

**T4 - Sample-size scaling (new).** Repeat T2 with k independent copies of the run pool,
k in {1, 2, 3, 4}; a k-copy manuscript has k times the runs and the same per-run geometry.
Report the smallest k with power >= 0.80 at w = 1.25 and w = 1.5 (linear interpolation in k).

**T5 - Quadruple test bound (secondary).** Clopper-Pearson 95% interval of the win
probability among decisive blocks, and the simulated win probability under each w.

## Decision rules fixed in advance

- **Q08 is closed positively** only if some effect is detected (p <= 0.025 in the primary
  test with positive sheet-robust excess) or if T3 excludes w = 1.25 in both editions.
- **Q08 is closed as a track (no further progress from text alone)** if T3 does not exclude
  w = 1.25 and T4 needs k >= 2 at w = 1.25: there is one manuscript, and any re-tuning of
  the rule on the same pages is what the S155 stop forbids.
- Predictions, stated now: T2 power at w = 1 should be near 0.025 (nominal alpha); power at
  w = 2 near 1; the ZL and IT power estimates should differ by less than 0.1 at each w.
  If power at w = 1.25 exceeds 0.5, that refutes the premise that a weak effect is
  undetectable and reopens the question.

## Controls

- w = 1 is the negative control (false-positive rate should be near 0.025).
- w = 0.5 is the reverse control (power should be low).
- Power must be monotone non-decreasing in w; a violation is reported.
- ZL and IT are two readings of the same manuscript, not independent evidence; agreement
  is reported as consistency, never as independent replication.
