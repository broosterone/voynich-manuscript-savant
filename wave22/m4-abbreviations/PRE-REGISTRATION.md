# M4 abbreviations - PRE-REGISTRATION

Workstream M4 of the Voynich assault, wave 22. Folder `wave22/m4-abbreviations/`.
Written 2026-12-17, before any S_dep value of the simulation was computed. The
known-answer calibrations quoted below (ZL 0.1800, Latin 0.0319) are values already
published in wave2/e1-bounds and are not results of this workstream.

## 1. Question

The synthesis decision matrix lists the shorthand/abbreviature hypothesis as
*Plausible (untested)*: no shorthand corpus has ever been compared. The Voynich
within-line boundary dependency is S_dep = 0.180 bits (ZL), against 0.032 for Latin
prose, 0.004 for the Naibbe verbose cipher and 0.005 for a Timm-style generator.

Question: **can a documented medieval Latin abbreviation system, followed by
re-expansion into a fixed alphabet, raise S_dep from the Latin 0.032 toward 0.180?**

This is a mechanism test on Latin, not a claim about what the Voynich is.

## 2. Corpora

| id | source (read-only) | md5 / origin | cleaning |
|---|---|---|---|
| CAESAR | `wave2/e1-bounds/data/latin_pg218.txt` | 1d5c6ec1bba888df4ac940377dc9d765 | per line, `re.findall(r'[a-z]+', line.lower())`; exactly the E1 cleaning that produced S_dep = 0.0319 |
| AUGUSTINE | `wave12/p-historical-nulls/data/raw/gutenberg/pg33849.txt` | Project Gutenberg 33849 (Confessiones) | Gutenberg header/footer stripped, text from marker `^LIBER PRIMUS.$`; NFD, combining marks dropped, lowercase, [^a-z]+ -> space; per line |

CAESAR is the primary corpus because its S_dep is the pre-existing Latin reference.
AUGUSTINE (133,529 words) is the replication corpus.

The ZL transliteration for the known-answer control is the shared
`tmp/voynich-2026-12-16/ZL3b-n.txt` (md5 1b9c653b4194b6841cb2f010558de1c8), parsed
with the project IVTFF parser and EVA greedy glyph splitting (multi-glyph units
`cth ckh cph cfh ch sh`).

## 3. Estimator S_dep (identical to wave2/e1-bounds)

For adjacent word pairs in a line: A = last glyph of word i, B = first glyph of
word i+1. With integer-coded glyphs:

- I_obs = plug-in mutual information of (A,B) in bits.
- Null: 999 permutations of B within each line (line membership preserved).
- Delta = I_obs - mean(I_perm); normalised = Delta / min(H(A), H(B)).
- p = (1 + #{I_perm >= I_obs}) / (1 + 999).
- RNG seed 20261217; numpy default_rng, lexsort permutation as in E1.

Bootstrap (paired, lines as units): 499 resamples of lines with replacement; in each
resample Delta is recomputed for both conditions of a contrast with 25 within-line
permutations; 99% percentile interval of the paired difference.

## 4. Abbreviation rule set (scribe)

Applied in this order to each lowercase word w. First match wins within a step.
Marks are single symbols: `~` tilde, `3` = -que/-et sign, `9` = con-/ -rum sign,
`4` = -us sign, `5` = -bus flourish, `6` = -tur flourish, `7` = p-stroke,
`8` = r-flourish, `&` = et, `.` = suspension dot.

Step 0, nomina sacra and et (whole word): deus->ds, dominus->dns, iesus->ihs,
christus->xps, spiritus->sps, et->&.

Step 1, suffix (first match, on the current form):
1. `bus$` -> `b5`
2. `que$` -> `q3`
3. `tur$` -> `t6`
4. `rum$` -> `r9`
5. `ur$` -> `9`
6. `us$` or `os$` -> `4`
7. `et$` -> `3`
8. vowel+`m$` or vowel+`n$` -> vowel+`~`

Step 2, prefix (first match): `^per`, `^prae` or `^pro` -> `p7`;
`^con`, `^com` or `^cum` -> `9`.

Step 3, suspension: if the current form is >= 10 symbols long, keep the first 6
symbols and append `.`.

Every replacement records the exact substring it replaced (needed by the informed
expansion). The rule set is a documented subset of the medieval Latin system
(suspension, contraction by tilde, and the common signs); it follows the standard
handbooks (Cappelli, Lexicon Abbreviaturarum, 1899; A. T. Martin, The Record
Interpreter, 1910; Lindsay, Notae Latinae, 1915) without claiming to reproduce any
one manuscript's usus scribendi.

## 5. Re-expansion schemes

- **V1 ABBR-MECH** (primary): each mark expands to its most frequent value:
  `5->bus, 3->que, 6->tur, 4->us, ~->m, 7->per, &->et, .->(nothing)`;
  `9->con` at the start of a form, `9->rum` elsewhere; `ds->deus, dns->dominus,
  ihs->iesus, xps->christus, sps->spiritus`.
- **V2 ABBR-ORACLE**: each mark expands to the exact substring it replaced
  (informed reader); the suspension dot still expands to nothing (truncated letters
  are unrecoverable). V2 differs from V0 only for suspended words.
- **V3 ABBR-STREAM**: no expansion; the abbreviated form itself is the token
  (marks are written as glyphs of the extended alphabet). Secondary variant.
- **V4 RANDTRUNC** (control): for each word, L = length of its V1 token; if
  L < len(w), keep w[:L] and append `.` (expanded to nothing), else keep w. This
  matches V1's token-length distribution with generic truncation instead of the
  documented ending-specific rules. 10 seeds (20261217 + 0..9).

## 6. Fixed alphabets

Glyph inventory: EVA units of ZL ordered by frequency (from the shared ZL file):
`o e y a d i ch l k r n t q sh s p m cth ckh f h cph g c ' cfh x b j v z u`.

- **ALPHA-B** (primary): the 23 most frequent ZL glyphs. Latin letters are ranked
  by frequency in the plain corpus (ties alphabetical) and zipped in order with
  these 23 glyphs; any further letter maps to the 23rd glyph. For V3 the 9 marks
  map, in the fixed order `~ 3 9 4 5 6 7 8 .`, to the remaining ZL glyphs
  `c ' cfh x b j v z u`.
- **ALPHA-20** (Voynich-size, secondary): the 20 most frequent ZL glyphs; the 19
  most frequent letters are distinct, every other letter maps to glyph 20 (`f`).
  V3 is not run under ALPHA-20 (the alphabet has no free slots).

The mapping is a relabelling of the alphabet partition; it uses no S_dep value.

## 7. Conditions (all pre-registered)

Per corpus (CAESAR, AUGUSTINE), with lines preserved:

| id | condition |
|---|---|
| V0 | plain text (same text without abbreviation) |
| V1 | abbreviation + mechanical expansion |
| V2 | abbreviation + informed expansion |
| V3 | abbreviation stream, marks kept (ALPHA-B extended only) |
| V4 | random truncation, 10 seeds |
| V5 | negative control: V1 words shuffled within lines |

Known-answer controls, run first: ZL (must reproduce 0.180), CAESAR V0 raw letters
(must reproduce 0.0319), Timm generator (descriptive, expected ~0.005). V0 under
ALPHA-B/ALPHA-20 must equal raw V0 up to the rare-letter merge.

## 8. Hypotheses and thresholds

Primary endpoint: **D = Delta(V1) - Delta(V0) on CAESAR under ALPHA-B**, paired
bootstrap difference.

- **K1 (raises)**: D >= 0.02 bits and the 99% paired-bootstrap CI lower bound > 0.
- **K2 (toward 0.18)**: Delta(V1) >= 0.106 bits (= 0.032 + 0.5*(0.180-0.032), half
  the Voynich-Latin gap).
- **K3 (explains most)**: Delta(V1) >= 0.148 bits (80% of the gap).
- **Specificity**: Delta(V1) > the 99th percentile of the 10 V4 seeds (otherwise the
  effect is generic shortening, not the documented rules).
- **Robustness**: K1 must also hold under ALPHA-20 (same sign and D >= 0.01).
- **Replication**: K1 must also hold on AUGUSTINE under ALPHA-B.
- A claim "abbreviation moves S_dep toward the Voynich value" is **supported** only
  if K1 passes on CAESAR, the ALPHA-20 robustness holds and K1 replicates on
  AUGUSTINE. K2/K3 are reported as graded magnitude claims regardless.
- Directional predictions: P1 Delta(V1) > Delta(V0); P2 Delta(V3) > Delta(V1);
  V5 Delta <= 0.005 (negative control must be flat).

Secondary contrasts (descriptive, same bootstrap machinery): V2-V0, V3-V1,
V1-V4mean. Their CIs are reported but they cannot upgrade or downgrade the primary
verdict.

## 9. Reporting rules

Every condition's Delta, I_obs, null mean, H(A), H(B), normalised coupling, number
of pairs, |A|, |B| and p are reported in data/ and summarised in REPORT.md. Negative
and null results are reported in full. If a known-answer control fails, the run is
reported as a calibration failure and no hypothesis is evaluated.
