# H3 - GC replication of G1 and G3

Workstream H3 (GC replication), wave 8, Voynich assault, 2026-12-16.
Folder: `wave8/h3-gc/`. Pre-registration: `PRE-REGISTRATION.md` (written
before any GC statistic was computed). No word is assigned a meaning anywhere.

## Question

Do the Wave 7 verdicts hold on the GC transcription (`GC2a-n.txt`, v101
alphabet)?

- **G1** (wave7/g1-position-dependence): is the within-line dependence
  explained by position in line? ZL verdict: **NOT POSITION-MEDIATED** (share
  of dependence left after conditioning on position-class pairs 0.95 at the
  word level, 1.05 at the glyph level).
- **G3** (wave7/g3-positional-null): does a generator drawing each word
  independently from its position distribution reproduce the within-line MI?
  ZL verdict: **UNDER-EXPLAINED** (observed 0.1728 bits vs POS -0.0030 bits).

## Data

Read-only inputs copied into `data/`: `GC2a-n.txt` (v101; md5 0f61fb8a... per
C6) and `ZL3b-n.txt` (EVA-; the control corpus), both from
`tmp/voynich-2026-12-16/`, plus C6's equivalence table
`v101_equivalence_table.csv` and `v101_map_raw.json` from
`wave4/c6-robustness/data/`.

P-type (paragraph) IVTFF lines only, as in G1: 4,130 lines in GC (36,703 raw
tokens) and 4,130 in ZL (38,623 raw tokens).

## The v101 -> EVA mapping (documented)

C6 learned the v101-EVA correspondence from the parallel text because no
textual table is published (voynich.nu shows images only): 5,366 shared loci,
merge-aware monotone alignment allowing one v101 character to consume 0-3 EVA
glyphs, dominant correspondence per character. The table has **54 entries:
28 confident, 3 ambiguous, 23 rare**.

Ambiguous entries: `9` = y (87% dominant; really y/ey/dy), `A` = o (71%;
really o/a), `(` = y (79%). Several entries merge genuinely distinct EVA
strings: `8` = d (93%; also e), `C` = e (also ee), `m` = iin (also in),
`n` = in, `2` = sh, `K` = cth, `H` = ckh.

Application: per token, character by character, concatenating the EVA strings;
tokens containing `?` or `@NNN` are dropped, unmapped characters are dropped
(368 of 140,940 character occurrences, 0.26%, in P-type lines). The mapped
tokens are then filtered with the same `^[a-z]{1,20}$` rule as ZL. Of the
36,703 raw P-line GC tokens, 45 contain `?` and 273 an `@NNN` reference (both
dropped), 17 map to the empty string, and 36,368 remain clean (every non-empty
mapped token passes the EVA filter). The native variant keeps 36,385 tokens
(only the 318 `?`/`@` tokens are dropped).

Example (GC f1r.1): `fa19s` -> `fachys`, `hae` -> `kal`, `ay` -> `ar`,
`Akam` -> `otaiin`, `2oe` -> `shol`, `2oe89` -> `sholdy`.

C6's validation on shared loci (token to token): GCmapped vs ZL agrees exactly
on 30.9% of token lists with mean token Dice 0.7882, against a ZL-IT ceiling of
47.9% and 0.8546. The mapped GC is noisier than an EVA transcription but far
from random. Mapping error dilutes real effects; it can change effect sizes but
cannot manufacture a dependency.

**Variants.** GCm = GC mapped to EVA, the **primary** variant (same alphabet
units as ZL, directly comparable to the Wave 7 verdicts). GCn = GC native
v101, **secondary** (no mapping loss; case preserved because v101 A != a;
single v101 characters are the glyphs). Replication rule (pre-registered): the
G1/G3 verdict replicates if GCm gives the same verdict as ZL; GCn must not
contradict, otherwise the verdict is UNCERTAIN.

## Method

Definitions, thresholds and estimator code are those of the Wave 7 workstreams,
copied and only parametrised for corpus loading (see `src/`):

- **G1** (`src/g1_gc.py`): B6 position classes (first, second, middle,
  penultimate, last) on lines with n >= 5; vocabulary count >= 5 else UNK;
  C = (class of i, class of i+1). Statistics: word level MI = I(X;Y), CMI =
  I(X;Y|C); glyph level S_dep = I(A;B), A = last character of w_i, B = first
  character of w_{i+1}. Nulls: 499 within-line shuffles (Delta_MI), 199
  position-only surrogates (reported, not decisive), 199 within-position-cell
  permutations (Delta_CMI, share = Delta_CMI / Delta_MI, p = (1+excess)/200).
  Decision: POSITION-MEDIATED iff Delta_CMI <= 0.02 bits AND share <= 0.20;
  PARTIALLY iff share <= 0.50; NOT iff share > 0.50.
- **G3** (`src/g3_gc.py`): 20k equal-size sample (first complete lines with
  cumulative clean token count >= 20,000), single-word lines dropped, three
  position classes (first/middle/last), POS generator (word drawn
  independently from P_position, line lengths preserved) and UNI control,
  R = 200 replicates (seeds 20261216 + r), 999 permutations for the observed
  corpus and 99 per replicate. Decision margin 0.01 bits: EXPLAINED iff
  |Delta_POS - Delta_obs| <= 0.01; UNDER-EXPLAINED iff
  Delta_POS < Delta_obs - 0.01; OVERSHOOT otherwise.

## Results

### Control: the pipeline reproduces the Wave 7 ZL numbers exactly

| statistic | G1/G3 published (ZL) | this run (ZL) |
|---|---|---|
| G1 word Delta_MI (bits) | 0.1162 | 0.1162 |
| G1 word Delta_CMI cell-null (bits) | 0.1102 | 0.1102 |
| G1 word share | 0.95 | 0.949 |
| G1 glyph S_dep (bits) | 0.1996 | 0.1996 |
| G1 glyph Delta_CMI (bits) | 0.1956 | 0.1956 |
| G1 glyph share | 1.05 | 1.053 |
| G1 reverse I(Pos; word) NMI | 0.0356 | 0.0356 |
| G3 ZL observed MI within (bits) | 0.1728 | 0.1728 |
| G3 ZL POS mean (bits) | -0.0030 | -0.0030 |

The control passes: the GC numbers below are produced by the same code that
reproduces the ZL numbers to the last digit shown (per-cell values differ only
by Monte-Carlo noise).

### G1 - position-mediated dependence on GC

Word level, C = position-class pair, vocabulary >= 5:

| corpus | pairs | V | Delta_MI | CMI | cell-null | Delta_CMI | share | p | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ZL (control) | 29,421 | 894 | 0.1162 | 2.8949 | 2.7847 | 0.1102 | 0.949 | 0.005 | NOT POSITION-MEDIATED |
| GCm | 31,056 | 870 | 0.1509 | 2.8639 | 2.7177 | 0.1462 | 0.969 | 0.005 | NOT POSITION-MEDIATED |
| GCn | 31,087 | 942 | 0.1373 | 2.7517 | 2.6339 | 0.1177 | 0.857 | 0.005 | NOT POSITION-MEDIATED |

Glyph-boundary level (E1's S_dep):

| corpus | S_dep | Delta_dep | CMI | cell-null | Delta_CMI | share | p | verdict |
|---|---|---|---|---|---|---|---|---|
| ZL (control) | 0.1996 | 0.1857 | 0.2188 | 0.0233 | 0.1956 | 1.053 | 0.005 | NOT POSITION-MEDIATED |
| GCm | 0.2270 | 0.2146 | 0.2481 | 0.0220 | 0.2262 | 1.054 | 0.005 | NOT POSITION-MEDIATED |
| GCn | 0.2718 | 0.2306 | 0.3243 | 0.0834 | 0.2409 | 1.045 | 0.005 | NOT POSITION-MEDIATED |

Reverse direction (position predicts word class), 199 within-line position
shuffles, bias-corrected Delta:

| corpus | I(Pos; word identity) | I(Pos; last two chars) | I(Pos; EVA suffix) |
|---|---|---|---|
| ZL | 0.1719 (NMI 0.0356) | 0.0940 (0.0266) | 0.0353 (0.0117) |
| GCm | 0.1769 (0.0350) | 0.0964 (0.0260) | 0.0303 (0.0102) |
| GCn | 0.1567 (0.0346) | 0.1019 (0.0269) | - |

Per-cell bias-corrected MI (99 within-cell draws), word level:

| corpus | first-second | second-middle | middle-middle | middle-penult | penult-last |
|---|---|---|---|---|---|
| ZL | 0.104 | 0.091 | 0.138 | 0.054 | 0.076 |
| GCm | 0.087 | 0.108 | 0.189 | 0.121 | 0.068 |
| GCn | 0.092 | 0.108 | 0.144 | 0.082 | 0.078 |

**G1 verdict on GC: NOT POSITION-MEDIATED, replicated in both variants.**
The share is 0.969 (GCm) and 0.857 (GCn) against ZL's 0.949, all far above the
0.50 boundary; Delta_CMI is 0.146 / 0.118 bits against the 0.02-bit floor.
Conditioning on position classes removes essentially none of the dependence,
exactly as in ZL. The reverse direction agrees too: GC's position grammar is as
strong as ZL's (Delta 0.177 (GCm) / 0.157 (GCn) vs 0.172 for word identity;
0.096 / 0.102 vs 0.094 for last-two-character classes). The pre-registered
position-only surrogate is mis-calibrated on GC as on ZL (position-induced MI
estimate negative: -0.096 vs ZL -0.083); it is reported but not decisive, as in
G1.

### G3 - positional generator null on GC

20k equal-size sample, R = 200 replicates, 99 permutations each; MI within in
bits, brackets = 2.5-97.5 percentiles over replicates:

| corpus | tokens | lines | pairs | MI within obs | POS mean [95%] | UNI mean | obs - POS | verdict |
|---|---|---|---|---|---|---|---|---|
| ZL (control) | 19,976 | 2,558 | 17,418 | 0.1728 | -0.0030 [-0.0050, -0.0009] | -0.0026 | 0.1758 | UNDER-EXPLAINED |
| GCm | 19,978 | 2,523 | 17,455 | 0.1873 | -0.0034 [-0.0054, -0.0015] | -0.0030 | 0.1907 | UNDER-EXPLAINED |
| GCn | 19,977 | 2,522 | 17,455 | 0.1924 | -0.0049 [-0.0077, -0.0019] | -0.0042 | 0.1973 | UNDER-EXPLAINED |

The ZL row reproduces G3's published values exactly (0.1728 observed,
-0.0030 [-0.0050, -0.0009] POS, -0.0026 UNI). The positional generator produces
essentially zero within-line MI on GC too (-0.003 to -0.005 bits, entirely
below zero because the within-line permutation slightly over-corrects), while
the observed GC values are 0.187-0.192 bits: **19-20 times the 0.01-bit
equivalence margin** (obs - POS = 0.1907 / 0.1973 bits). The pre-registered hypothesis "position effects alone
explain the anomaly" is refuted on GC exactly as on ZL, in both variants.

Validation - the null carries the position grammar (suffix-class x position
NMI, observed vs POS mean): ZL 0.0102 vs 0.0104; GCm 0.0098 vs 0.0101; GCn
0.0456 vs 0.0625 (for native v101 the EVA suffix classes are not
linguistically meaningful, as for Latin in G3; the GCm row is the valid one).
The null is not a straw man.

Stratum decomposition (raw plug-in I per position-pair stratum, observed vs
POS mean [95%]), ZL and GCm:

| stratum | ZL n | ZL I obs | ZL I POS | GCm n | GCm I obs | GCm I POS |
|---|---|---|---|---|---|---|
| first->middle | 2,509 | 0.2705 | 0.0642 | 2,461 | 0.2870 | 0.0605 |
| middle->middle | 12,351 | 0.2103 | 0.0201 | 12,471 | 0.2232 | 0.0179 |
| middle->last | 2,509 | 0.2486 | 0.0706 | 2,461 | 0.2369 | 0.0687 |
| first->last | 49 | 1.0827 | 0.8197 | 62 | 0.9383 | 0.7741 |

The decisive cell is middle->middle (71% of all pairs, position-free by
construction): GCm observed 0.2232 bits against 0.0179 for POS, the same
picture as ZL (0.2103 vs 0.0201). Position-specific distributions generate
some edge MI, but zero in the interior.

Consistency checks: **h2 passes** the pre-registered 0.05-bit check in every
variant (ZL 2.2238 vs 2.2198; GCm 2.1967 vs 2.1933; GCn 2.5787 vs 2.5677).
**H_word fails it** in every variant (ZL 9.8649 vs 9.6809; GCm 9.6085 vs
9.4429; GCn 10.2313 vs 10.0153) - the same resampling bias G3 documented (a 20k
iid draw from the empirical distribution loses rare types); POS and UNI drop
it by the same amount, so this is not a position effect. Across-line-break MI
is small everywhere: ZL 0.0112 obs vs 0.0002 POS; GCm 0.0098 vs -0.0009; GCn
0.0059 vs 0.0007.

### Full-size sensitivity (R = 50 replicates, all P-type lines)

| corpus | tokens | pairs | MI within obs | POS mean [95%] | UNI mean | verdict |
|---|---|---|---|---|---|---|
| ZL (control) | 34,836 | 30,733 | 0.1839 | -0.0023 [-0.0034, -0.0007] | -0.0020 | UNDER-EXPLAINED |
| GCm | 36,343 | 32,240 | 0.2137 | -0.0029 [-0.0039, -0.0016] | -0.0026 | UNDER-EXPLAINED |
| GCn | 36,360 | 32,257 | 0.2204 | -0.0043 [-0.0062, -0.0024] | -0.0037 | UNDER-EXPLAINED |

The ZL row reproduces G3's published full-size values exactly (0.1839 vs
-0.0023 [-0.0034, -0.0007]). The verdict is unchanged at full size for both GC
variants: the positional null stays at zero while the observed within-line MI
is 0.21-0.22 bits.

## Verdict

**Both Wave 7 verdicts replicate on `GC2a-n.txt` (v101).**

- **G1: NOT POSITION-MEDIATED**, in both variants. Word-level share 0.969
  (GCm) and 0.857 (GCn) against ZL's 0.949; glyph-level share 1.054 / 1.045
  against ZL's 1.053; Delta_CMI 0.146 / 0.118 bits (word) and 0.226 / 0.241
  bits (glyph) against the pre-registered 0.02-bit floor. Position classes
  remove essentially none of GC's within-line dependence.
- **G3: UNDER-EXPLAINED**, in both variants. Observed within-line MI 0.1873
  (GCm) / 0.1924 (GCn) bits against a positional-null mean of -0.0034 /
  -0.0049 bits; the null misses the observed value by 0.1907 / 0.1973 bits,
  19-20 times the 0.01-bit equivalence margin.
- The ZL control reproduces the published numbers of both workstreams
  exactly, so the agreement is a property of the text, not of a
  re-implementation.

Reading: the v101 transcription of the same manuscript shows the same
picture as ZL and IT - the strong within-line word-boundary dependence is not
line mechanics (G1) and cannot be generated by position-specific word choice
(G3). The GC evidence strengthens the ZL/IT conclusions in the only way a
third transcription can: it shows they do not depend on EVA transcription
conventions. It is not independent evidence (same manuscript, same text).

## Limitations

- The equivalence table is learned from the text, not published: 3 entries are
  ambiguous and 23 rare, and several entries merge genuinely distinct EVA
  strings (`9`=y/ey/dy, `8`=d/e, `A`=o/a, `C`=e/ee, `m`=iin/in). Cross-
  transcription matching is approximate (token Dice 0.79 against a 0.85 ZL-IT
  ceiling). Mapping error dilutes effects; it can change their size but not
  manufacture a dependency.
- v101 tokenisation differs from EVA's: 36,703 P-line tokens vs ZL's 38,623,
  and 31,056 adjacent pairs (GCm) vs 29,421 (ZL) in G1. Word counts are not
  directly comparable; statistics are.
- GCm and GCn are the same underlying text: they are not independent samples,
  and all three corpora transcribe the same manuscript. This is a robustness
  check of transcription convention and segmentation, not independent evidence
  for the reality of the pattern (same caveat as C6).
- G1's position classes are coarse (5 classes, 5 pair cells) and Delta_MI is a
  difference of biased plug-in estimates (bias ~0.03-0.05 bits even under a pure
  position model, per G1's validation); the matched within-cell null is better
  behaved and carries the verdict. G3's three position classes are coarser
  still.
- G3's POS generator is estimated from the same sample it explains (optimistic
  about position effects, which strengthens the UNDER-EXPLAINED reading).
- The native v101 glyph statistics (GCn) are not in the same units as EVA
  glyphs: one v101 character can correspond to up to three EVA glyphs, so
  GCn's S_dep (0.272) is not directly comparable to ZL's 0.200 - only GCm's
  is. GCn is a no-mapping-loss robustness check, not a third comparable
  estimate.
- Not rerun here: G1's fine-position conditioning, G1's known-answer
  validation on synthetic corpora (G1's own results stand), G3's bootstrap and
  half-sampling calibration (G3's own results stand).

## Next test

1. Recover the published v101 tables from the voynich.nu GIFs (OCR or manual
   entry) and redo G1/G3 with a documented mapping; the ambiguous merges would
   be settled by adjudication against the Yale scans (C6's next test).
2. Five-class positional generator plus paragraph-initial flag (G3's next
   test 1) on GC, to make the positional null as strong as possible.
3. Decompose the residual dependence by mechanism (suffix-class chaining,
   short-range repetition; G1's next test 2) on both ZL and GC and compare the
   decompositions - the strongest available way to use GC as evidence.

## Files and reproduction

- `PRE-REGISTRATION.md`, `REPORT.md`.
- `src/ivtff.py` (IVTFF parser, copied from wave7/g1), `src/h3lib.py`
  (loading, mapping, cleaning), `src/g1_gc.py` (G1 replication),
  `src/g3_gc.py` (G3 replication), `src/summarize_g3.py` (verdict table).
- `data/GC2a-n.txt`, `data/ZL3b-n.txt` (read-only copies),
  `data/v101_equivalence_table.csv`, `data/v101_map_raw.json` (C6's mapping),
  `data/g1_results.json`, `data/g3_results_main.json` (and
  `g3_results_full.json`), logs `g1_run.log`, `g3_main.log`, `g3_full.log`.

```bash
cd wave8/h3-gc
python3 src/g1_gc.py          # G1: ZL control, GCm, GCn (~1 min)
python3 src/g3_gc.py main     # G3: ZL control, GCm, GCn, R=200 (~10 min)
python3 src/g3_gc.py full     # G3 full-size sensitivity, R=50 (optional)
python3 src/summarize_g3.py main
```

Seeds: 20261216 (+ r per replicate), exactly as in the Wave 7 workstreams.
numpy only.
