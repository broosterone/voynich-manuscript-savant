# H1 line-filling - REPORT

Workstream H1 (line-filling mechanistic generator test), wave 8, Voynich assault,
2026-12-16. Folder: `wave8/h1-line-filling/`. Pre-registration: `PRE-REGISTRATION.md`
(written before any target statistic was computed). No word is assigned a meaning
anywhere in this workstream.

## Question

Are the Voynich line-level regularities just packing mechanics? A scribe who fills
each line to a target width by drawing words from the lexicon until the line is full
produces, without any linguistic or cryptographic dependence between words:

1. a **line-final register** (suffix classes depending on position, strongest at the
   last word: B6 ZL Cramer V = 0.1127, IT 0.1214, last-vs-middle 0.228);
2. **within-line MI** between word edges: E1/G1 S_dep = 0.18 bits in ZL against 0.032
   in Latin, which G1/G3 showed is not a position effect;
3. **position NMI** I(suffix; position)/H(suffix) = 0.0117 (ZL, B6);
4. **h2** = H(g_{i+1} | g_i), the within-word glyph transition entropy.

If packing alone reproduces these, they are artefacts of line mechanics. If not,
whatever produces them is a property of the word sequence itself.

## Data

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA-) and `IT2a-n.txt` (IT, EVA-T):
  paragraph-type (P) lines only, parsed with the IVTFF parser of wave2/b6-line-grammar.
- 4,130 ZL lines / 35,075 tokens (295 dirty) and 4,118 IT lines / 34,491 tokens (80 dirty).
- A token is clean if it matches `^[a-z]{1,20}$`. Dirty tokens keep their slot for
  position classes (B6/G1) and are skipped in word statistics.
- GC2a excluded (not EVA-comparable, as in B6/B8/E1).

## Method

Exact definitions and the pre-registered decision rules are in `PRE-REGISTRATION.md`.

**Packing generators** (200 replicates per corpus, seed 20261216 + r; lexicon = clean
tokens of the same corpus by unigram frequency; target width of each line = its
observed width in EVA characters + spaces):

- **LF-CUT (primary)**: place drawn words while they fit, stop before overflow.
- **LF-OVER**: place until the width is reached, the crossing word included.
- **LF-LEN**: length-first sampling (length from the observed distribution, type
  uniform among types of that length), same filling rule.
- **UNI (control)**: no packing; i.i.d. unigram words in the observed slot structure.

**Statistics** (same definitions as B6/G1/G3): S_dep = I(last glyph w_i; first glyph
w_{i+1}) minus the within-line permutation mean; h2 over within-word glyph pairs;
register = 10 B6 suffix classes x 5 position classes on lines n >= 5 (V, NMI,
last-vs-middle V, per-suffix odds ratios); 3-class position NMI.

**Decision rule**: diff = replicate mean - observed; margins S_dep 0.01 bits,
register V 0.02, NMI 0.003, h2 0.05 bits; REPRODUCED if |diff| <= margin,
UNDER-EXPLAINED if below, OVERSHOOT if above. Primary decision: ZL, LF-CUT.

## Pre-registered predictions and outcome

| # | prediction | outcome |
|---|---|---|
| P1 | register V above the shuffle floor but below observed; pattern PARTIAL at best | V = 0.0171 vs floor 0.0164 (nominally above, practically at floor); pattern rho -0.09 NOT. Confirmed as a negative |
| P2 | every LF variant UNDER-EXPLAINED on S_dep | confirmed (all variants <= 0 bits) |
| P3 | position NMI open between REPRODUCED and UNDER | UNDER-EXPLAINED |
| P4 | h2 REPRODUCED for every variant | confirmed for LF-CUT/OVER/UNI, **refuted** for LF-LEN (OVERSHOOT +0.71) |

## Results

Code: `src/h1lib.py`, `src/analyze.py`, `src/summary.py`; numbers in
`data/results.json`, tables in `data/summary.md`, log `data/analyze.log`.
R = 200 replicates per generator, 99 within-line permutations per replicate
(999 for observed texts).

### 0. Implementation, controls and validation

- The observed register reproduces B6 exactly: ZL Cramer V = **0.1127** (B6 0.1127),
  NMI = **0.0117** (B6 0.0117); IT V = **0.1214** (B6 0.1214), NMI 0.0134 (B6 0.0134).
  Last-vs-middle V = 0.2276 (ZL) / 0.2489 (IT).
- The observed boundary MI is consistent with E1/G1: S_dep = **0.1862** bits ZL
  (E1 0.1800, G1 0.1857), **0.1698** IT (E1 0.1658, G1 0.1690), p = 0.001 (999 permutations).
- The observed h2 = **2.2047** ZL / **2.2152** IT (C4/G3 report 2.22-2.23 on 20k subsamples).
- **Negative control (UNI, no packing)**: register V = 0.0164, indistinguishable from
  the analytic null floor sqrt((r-1)(c-1)/(N*min(r-1,c-1))) = 0.0164; S_dep = -0.0019;
  position NMI = 0.0001. The independence control sits at the noise floor.
- **Positive control (SYN-LINK)**: when 50% of next words are drawn conditioned on
  their first glyph matching the previous word's last glyph, S_dep = **0.894** bits
  [0.878, 0.905]. The estimator detects boundary dependence when it exists.
- Sampler check: top-100 types total-variation distance 0.0027 (ZL) / 0.0025 (IT)
  (full-vocabulary TV 0.024 is the multinomial noise of a 7k-type lexicon).
- The width rule holds on every generated line of every replicate (LF-CUT, LF-LEN).
  LF-CUT yields 8.15 words/line against 8.49 observed; LF-OVER 8.98.

### 1. Line-final register is not reproduced

| corpus | observed V | LF-CUT | LF-OVER | LF-LEN | UNI |
|---|---|---|---|---|---|
| ZL | **0.1127** | 0.0171 [0.0132, 0.0212] | 0.0260 [0.0217, 0.0304] | 0.0172 [0.0137, 0.0211] | 0.0164 [0.0130, 0.0197] |
| IT | **0.1214** | 0.0172 [0.0138, 0.0211] | 0.0252 [0.0205, 0.0296] | 0.0173 [0.0136, 0.0220] | 0.0165 [0.0132, 0.0202] |

Primary decision (ZL, LF-CUT): **UNDER-EXPLAINED**, diff = -0.0956 against a margin
of 0.02 (the observed V is five times the generated mean). Relative to the no-packing
floor, LF-CUT explains (0.0171-0.0164)/(0.1127-0.0164) = **0.8%** of the observed
register; LF-OVER, the most generous packing variant, explains 10%.

Last-vs-middle V: observed 0.2276 (ZL) / 0.2489 (IT); LF-CUT 0.0205 / 0.0209,
LF-OVER 0.0528 / 0.0507. Register NMI: observed 0.0117 / 0.0134; LF-CUT 0.0003 /
0.0003.

Per-suffix odds ratios (last vs middle, ZL): observed -ey 0.28, -ol 0.42, -edy 0.42,
-or 0.51, -ar 0.67, -in 0.82, -aiin 0.87, -al 1.09, -dy 1.60, other 2.87. Generated
means stay in 0.98-1.02 (LF-CUT) and 0.85-1.26 (LF-OVER). Spearman rho of log ORs
against observed: LF-CUT **-0.09**, LF-OVER -0.20, LF-LEN -0.24, UNI +0.29 - all below
the 0.4 threshold, i.e. no pattern reproduction. The observed register depletes
-ey (mean word length 5.48), -ol (4.29), -or (4.31) and -edy (6.09) at line end and
enriches other (4.41) and -dy (5.52) - no single length direction. Packing, where it
does anything, enriches -edy and -aiin (LF-OVER 1.26 / 1.22), the opposite of
observed for those.

Mean word length by position (ZL): observed first **5.44**, middle 4.95, last **4.74**.
LF-CUT first 4.95, last 4.97; LF-OVER first 5.01, last **5.48**. Neither pre-registered
packing rule produces the observed combination (long first words, short last words):
cut is flat, overshoot is long at the end.

### 2. Within-line MI is not reproduced

| corpus | observed S_dep | LF-CUT | LF-OVER | LF-LEN | UNI |
|---|---|---|---|---|---|
| ZL | **0.1862** | -0.0021 [-0.0033, -0.0008] | -0.0019 [-0.0030, -0.0007] | -0.0027 [-0.0041, -0.0010] | -0.0019 [-0.0030, -0.0008] |
| IT | **0.1698** | -0.0019 [-0.0033, -0.0004] | -0.0016 [-0.0026, -0.0003] | -0.0016 [-0.0030, -0.0002] | -0.0018 [-0.0029, -0.0006] |

Primary decision (ZL, LF-CUT): **UNDER-EXPLAINED**, diff = -0.1883 bits, nineteen
times the 0.01 margin. Every packing variant is at or below zero (the slight negative
values are the pooled-marginal permutation bias already seen in G3). Packing couples
neighbouring words only through lengths, and that coupling is invisible at the glyph
boundary. The whole 0.18-bit anomaly survives.

### 3. Position NMI is not reproduced

3-class NMI: observed **0.0106** ZL / **0.0119** IT; LF-CUT 0.0001, LF-OVER 0.0005,
LF-LEN 0.0002, UNI 0.0001 -> every variant **UNDER-EXPLAINED** by about 0.010, i.e.
more than three margins. 5-class register NMI behaves identically (0.0117 observed vs 0.0003).

### 4. h2 is reproduced - trivially, and only for lexicon-preserving generators

| corpus | observed h2 | LF-CUT | LF-OVER | LF-LEN | UNI |
|---|---|---|---|---|---|
| ZL | 2.2047 | 2.2025 [2.193, 2.212] | 2.2022 [2.194, 2.212] | **2.9124** [2.904, 2.921] | 2.2030 [2.194, 2.213] |
| IT | 2.2152 | 2.2131 [2.203, 2.223] | 2.2130 [2.203, 2.223] | **2.9057** [2.897, 2.914] | 2.2136 [2.205, 2.223] |

LF-CUT and LF-OVER are REPRODUCED (diff -0.002), but so is the no-packing control:
h2 is a within-word statistic carried entirely by the lexicon mixture. LF-LEN, which
matches the length distribution but not the type frequencies, OVERSHOOTS by +0.71
bits. h2 therefore discriminates between generators that preserve the word-frequency
profile and those that do not; it carries no information about line mechanics.

### 5. Robustness

| run | register V | pos NMI | S_dep | h2 |
|---|---|---|---|---|
| ZL LF-CUT glyph-count width | 0.0182 [0.0144, 0.0220] | 0.0002 | -0.0024 | 2.2033 |
| ZL LF-CUT i.i.d. widths | 0.0171 [0.0135, 0.0214] | 0.0001 | -0.0021 | 2.2023 |
| ZL LF-CUT register without paragraph-end lines | 0.0184 [0.0149, 0.0226] | | | |
| IT LF-CUT glyph-count width | 0.0184 [0.0141, 0.0226] | 0.0002 | -0.0021 | 2.2137 |
| IT LF-CUT i.i.d. widths | 0.0172 [0.0140, 0.0211] | 0.0001 | -0.0018 | 2.2137 |
| IT LF-CUT register without paragraph-end lines | 0.0183 [0.0141, 0.0222] | | | |

No robustness choice moves any verdict. The observed no-end register is 0.1198 (ZL)
and 0.1277 (IT): excluding paragraph-final lines makes the gap larger, not smaller.

### 6. Exploratory: carry-over packing (added after the primary results)

The pre-registered per-line rule does not carry the rejected word to the next line. A
real scribe does. `src/explore_carry.py` runs that variant on ZL (200 replicates,
clearly post hoc, not part of the pre-registered decision):

| statistic | observed | carry-over |
|---|---|---|
| register V | 0.1127 | 0.0264 [0.0214, 0.0316] |
| last-vs-middle V | 0.2276 | 0.0204 |
| register NMI | 0.0117 | 0.0007 |
| position NMI (3 cl.) | 0.0106 | 0.0006 |
| S_dep (bits) | 0.1862 | -0.0021 |
| h2 | 2.2047 | 2.2022 |
| mean length first / middle / last | 5.44 / 4.95 / 4.74 | **5.52** / 4.88 / 4.97 |

Carry-over reproduces the observed long line-initial words (5.52 vs 5.44) - the one
feature packing can explain - but still reproduces neither the line-final shortening
(4.97 vs 4.74) nor any other statistic. Its per-suffix ORs are all 0.98-1.03.

## What this means

Line-filling mechanics explains essentially none of the Voynich line-level
structure. The strongest packing variant accounts for 10% of the line-final register
excess, 0% of the boundary MI and at most 5% of the position NMI; the primary
LF-CUT accounts for 0.8% of the register. The observed line-final profile - shorter words on
average, depleted -ey/-ol/-or/-edy, enriched -dy and other - is not produced by
length-based packing in either direction (cut is flat, overshoot lengthens the last
word), so line-final forms are being chosen, not squeezed. Combined with G1/G3,
which showed that conditioning on position does not reduce S_dep, this closes the
"line mechanics" family of explanations for both the register and the 0.18-bit
boundary dependence. h2 is unaffected by packing by construction and is useful only
as a check that a generator keeps the lexicon mixture.

## Limitations

- Width in EVA characters is a proxy for parchment width; a glyph-count robustness
  was run, but glyph widths are not measured on the scans.
- The generator uses the corpus's own unigram lexicon; it therefore carries whatever
  within-word structure the real words have (h2 included). It tests packing, not the
  origin of the lexicon.
- The scribe may have squeezed or abbreviated at line end in ways not modelled;
  LF-OVER is the crude alternative and the carry-over run a post-hoc third option.
- Suffix classes are orthographic, not linguistic; the register test is about where
  forms appear, not what they mean.
- Paragraph-final lines are short by construction; kept in the primary analysis
  (B6 convention), excluded in a robustness run.
- One seed family and one width model; intervals over replicates are reported.

## Next test

A generator that reproduces the observed line-final register needs a mechanism that
actively prefers different suffix classes at line end - the observed pattern has no
consistent length direction, so packing cannot produce it. Natural next step: a positional Markov model in which
P(word | position) is estimated from the data and combined with packing - if it
reproduces the register but still not S_dep, the boundary MI is independent of both
position and packing. Complementary: check whether line-final words in the scans are
visibly abbreviated or squeezed (pen mechanics, D5).

## Files

- `PRE-REGISTRATION.md` - design and thresholds, written before results.
- `src/ivtff.py`, `src/vstats.py` - shared parser and statistics (copied from earlier waves).
- `src/h1lib.py` - corpora, lexicon, packing generators, statistics.
- `src/analyze.py` - observed + 14 generator/robustness tasks (ProcessPool).
- `src/summary.py` - renders `data/summary.md` with pre-registered verdicts.
- `src/explore_carry.py` - post-hoc carry-over variant.
- `src/describe.py` - descriptive design inputs.
- `data/results.json`, `data/summary.md`, `data/explore_carry.json`, `data/analyze.log`.
