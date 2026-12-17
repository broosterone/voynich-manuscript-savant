# Pre-registration - Q10 block regularity

**Question (S153 follow-up, Codex repo).** Four groups of three lines of the f76r paragraph
have 187 EVA characters. What share of this regularity survives the choice of cuts and units?
Source: docs/PISTES.md, entry "Après l'étude 153"; study 153 = research/2026-12-15-dix-figures
(RAPPORT.md, METHODS.md, resultats/blocks.csv).

## Known before this analysis (disclosed)

- The Codex observation itself: blocks.csv lists 187 for blocks 1, 5, 6, 8 and 186 for block 4
  (ZL3b and IT2a identical at block level). The value 187 and the equal blocks were noticed
  after the fact by the Codex study.
- The nine cuts are the L0 margin marks s d q s o l k r s at f76r records 4 7 10 14 18 22 27 31 37;
  block sizes [3,2,2,3,3,3,4,3,5,1].
- Exploratory inspection while designing this protocol: atom counts reproduce blocks.csv in
  ZL and IT; grouped units and word counts give a maximum multiplicity of 2, not 4; a quick
  permutation and random-cut simulation give p about 0.0014-0.0019 for the atom count.
- Everything else below (the full grid, statistics, thresholds) is fixed before the formal run.

## Data and fixed cuts

ZL3b-n.txt (sha256 bf5b6d4a...) and IT2a-n.txt (7f27a8b0...), f76r records 1-38, shared copies
verified against the hashes pinned by data153.py. GC2a-n.txt (b09570cb...) is used only as a
secondary unit variant. Counting rule (same as data153.py): EVA atoms of the concatenated P0
lines, punctuation stripped, a bracketed alternative counted once, a `?` counted once.

## Unit grid (13 pre-registered definitions)

U01 ZL atoms (base)                      U08 ZL atoms, punctuation counted (+1 per . or ,)
U02 IT atoms                            U09 ZL atoms, first alternative
U03 ZL grouped (ckh cth cph cfh ch sh)   U10 ZL atoms, last alternative
U04 IT grouped                          U11 ZL atoms, unknown `?` counted 0
U05 ZL words (split at .)                U12 GC v101 characters (each glyph, punctuation removed)
U06 IT words                            U13 ZL words (split at . and ,)
U07 ZL atoms, mark sign counted in the preceding block (cut variant C2 folded in)

## Cut grid

C1 real cuts (9 marks, mark precedes next block).
C2 mark-after: the single mark sign is counted in the preceding block (U07 covers this).
C3 each single boundary shifted by -1 or +1 (18 variants, invalid ones skipped).
C4 all independent -1/0/+1 shifts of the nine boundaries, kept strictly increasing.
C5 drop each single mark (9 variants).
C6 random cuts: 9 of the 28 gaps chosen uniformly, 10,000 draws, seed 1010.
C7 line permutation with the real block sizes, 10,000 draws, seed 1010.
C8 manuscript-wide control: every window of 29 consecutive ZL P0 lines with the real sizes.

## Statistics

- T = maximum multiplicity of any block total (all blocks). Observed T = 4.
- E = 1 iff blocks 1, 5, 6, 8 are equal and this value is the unique modal total.
- R = range (max-min) of totals among blocks of exactly 3 lines, when at least 4 exist
  (observed R = 1: 186-187).

## Decision rules (fixed now)

- A configuration "reproduces the regularity" iff T >= 4.
- A family is robust if >= 50% of its configurations reproduce it, partial if 5-50%,
  fragile if < 5%.
- Exact-pattern survival requires E = 1.
- Null p-value = fraction of random configurations (C6, C7) with T >= 4.
- Report every grid cell, never only the best. No threshold is changed after seeing results.

## Predictions

P1 Edition (ZL vs IT) leaves block totals unchanged (known from blocks.csv, re-checked).
P2 Coarser units (grouped, words) break exact equality: T < 4 for U03-U06, U13.
P3 The exact equality is fragile to cuts: < 10% of C4 shift combinations give T >= 4.
P4 Under C6 and C7 the observed T = 4 has p < 0.01.
P5 The pattern is a consequence of roughly constant line length (~62 atoms/line): the per-line
   rate of every multi-line block lies in 60-66 atoms/line.

## Positive and negative controls

- Positive: C1 with U01 must reproduce blocks.csv exactly (187,128,127,186,187,187,260,187,306,30).
- Negative: C6 and C7 must give T = 4 only rarely (reported as p-values).
- Cross-edition: ZL vs IT totals at C1.
- Base rate: C8 over the whole manuscript.
