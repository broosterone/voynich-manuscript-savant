# Q24 all cuts - PRE-REGISTRATION

Workstream **Q24 all cuts**, wave 10, Voynich assault, 2026-12-16. The rules below are fixed before any solver was run in this folder; the folder contains no result file at registration time. No word is assigned a meaning.

## Question

Q24 from `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (source: `docs/PISTES.md`, "Après l'étude 139", 2026-12-15, repo state open):

> S139: control the compatibility of all cuts at f56r, counting each sign exactly once.

Original French context (S139, `research/2026-12-15-atelier-de-copie/RAPPORT.md`, "Un faux succès que l'on peut vérifier soi-même"): at f56r.1-2 in the IT reading, `chor chy chy` sits above `kor chy chykey choty`; each of the three joins works when considered in isolation, but the cuts they require contradict each other. The PISTES note adds that a fifth idea places each blank at the centre of a unit, hence the need to control *all* cuts while counting each sign once.

## Data

Read-only shared transcriptions `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA) and `IT2a-n.txt` (EVA-T), copied for f56r into `data/f56r-ZL.ivtff.txt` and `data/f56r-IT.ivtff.txt` (lines `<f56r>` up to `<f56v>`).

Cleaning, identical for both editions: drop IVTFF tags `<%>` and `<$>`; replace `[x:y]` by its first alternative `x`; `.` separates words. A word containing `@`, `?`, `<->`, `,`, `!` or `*` is marked *unclean* and any window containing it is skipped (no guessing). The comma is kept as a within-word marker because ZL `qot,chor` corresponds to IT `qotchor`. Comment lines starting with `#` are ignored.

**Primary window (fixed here):** IT, upper f56r.1 words 8-10 = `chor chy chy`, lower f56r.2 words 4-7 = `kor chy chykey choty`, direction rev=1 (the S139 gesture, see Models). This is the exact case of the S139 diagnostic (`resultats/bords_possibles.csv`, row `IT,1,f56r.1,8,f56r.2,4`).

**Secondary scan:** all clean windows (any 3 consecutive upper words x any 4 consecutive lower words) of every adjacent line pair of the two paragraph runs of f56r (lines 1-8 and 9-19), in each edition separately, in both directions.

## Models (formal)

Upper words u1,u2,u3 and lower words b1..b4 are consecutive words of two adjacent lines. A *cut* of a word w is a pair (x,y) with w = x+y, x and y non-empty (all internal splits, or only the mechanical split in the *strict* variant; the mechanical split is before the first non-initial `a e i y`, else before the last character, as in S139 `blancs139.py`).

For join i (between b_i and b_{i+1}), direction rev=1 (right-prefix + left-suffix, the S139 gesture): u_i = q.prefix + p.suffix where p is the cut of b_i and q the cut of b_{i+1}. Direction rev=0 (opposite control): u_i = p.prefix + q.suffix.

- **R1 - single cut per word (S139 convention).** Each b_j has exactly one cut, used by both adjacent joins: prefix and suffix partition b_j, so each sign is counted exactly once by construction.
- **R2 - at most once.** Each join chooses its own cuts. For each word j, let P_j (resp. S_j) be the largest prefix (resp. suffix) length used over all joins touching j. Require P_j + S_j <= len(b_j): no sign is used twice. Signs may remain unused. Singleton variant (sensitivity, S139 convention) allows a one-sign word in both roles.
- **R2e - exactly once (interior words).** R2 plus P_j + S_j = len(b_j) for the interior words b2 and b3; the outer ends are not read (S139 protocol).
- **R4 - centred unit.** R2 plus |prefix| = |suffix| on every join (the reading of "each blank at the centre of a unit").
- **STRICT.** The same existence checks with every cut forced to the mechanical split.

An assignment is *complete* when all three joins are reconstructed at once. For every model we count the number of complete assignments (R1: cut tuples per word; R2/R2e/R4: cut-pair tuples per join), the minimal unused-sign count (slack), and one canonical witness.

## Controls

1. **Positive control:** the S139 fabricated example `kchedy kary okeey qokar shy` -> `kedy okary qokeey shar` must yield at least one complete assignment under R1-strict and under R2 in rev=1. If not, the implementation is rejected.
2. **Implementation cross-check:** R1 enumeration against brute force over the full product of cuts on 2,000 random short-word cases; any disagreement rejects the implementation.
3. **Negative control (null):** within-pair word shuffles. Primary window: the four lower words are permuted among themselves (keeping the upper fixed) and the upper words among themselves (keeping the lower fixed), 9,999 permutations each, seed 20261216; the rate of complete assignments under each model is the chance level. Scan: 199 permutations per pair and edition, models R1 and R2 only.
4. **Opposite direction:** rev=0 on the same windows.
5. **Edition control:** everything is reported separately for IT and ZL.

## Thresholds and decision rules

- A complete assignment is called **not-by-chance** iff the matching shuffle rate is below 5% (one-sided; p = (k+1)/(N+1), N permutations).
- **D1 (R1):** 0 complete assignments confirms the S139 claim that the cuts contradict; >= 1 refutes it.
- **D2 (R2):** >= 1 complete assignment with not-by-chance status means the f56r joins are compatible once signs are counted at most once, i.e. the contradiction is specific to forcing one cut per word. Report the minimal slack.
- **D3 (R2e):** 0 complete assignments means exact sign counting is impossible; the length budget is reported as the explanation when it applies.
- **D4 (editions):** a difference between IT and ZL verdicts is attributed to transcription segmentation, not to the manuscript.
- **Overall answer to Q24:** the tuple (R1, R2, R2e, R4, STRICT) of existence results with their null rates; no model is called significant without its null.
- Scan: Bonferroni over the number of clean window pairs tested per edition; only windows below 0.05/K are flagged, all others are reported as chance-level.

## Prior expectations at registration (from the S139 report and a hand check, no code run)

S139 already claims the single-cut contradiction, so R1 is expected to fail at the primary window. A hand check suggests R2 may have a solution that reuses `chy` as `ch|y` (prefix for join 1, suffix for join 2) and splits `chykey` differently for joins 2 and 3 (`ch|ykey` and `chyke|y`), which R2 allows and R1 forbids. The solver decides; R2e and R4 are expected to fail because the pieces of the second and third joins have unequal lengths and the interior words would not be fully consumed. The null rate is unknown and is the real test of whether any success is meaningful.

## Amendment 1 (2026-12-16, before any compatibility result)

Direction naming corrected after re-checking S139's own definitions. At this point the controls stage had run once: it showed the crafted positive control fails in the 'R' direction, which is an implementation-check observation, not a manuscript result. No compatibility result existed in this folder.

- **'L'** = prefix(left lower) + suffix(right lower). This is the direction in which the S139 *gesture* is recoverable: the scribe writes bottom_i = prefix(top_{i+1}) + suffix(top_i), hence top_{i+1} = prefix(bottom_i) + suffix(bottom_{i+1}). It is S139's main test direction.
- **'R'** = prefix(right lower) + suffix(left lower), the opposite assembly direction. The f56r diagnostic quoted by Q24 is explicitly in this direction ("Dans l'autre sens d'assemblage, ... chor = ch de chy + or de kor"). The primary window stays IT f56r.1 words 8-10 / f56r.2 words 4-7 in direction 'R'.

Consequences: the S139 crafted example (`kchedy kary okeey qokar shy` -> `kedy okary qokeey shar`) is a positive control in direction 'L', not 'R' as originally written; in 'R' it is reported as an opposite-direction witness. No threshold, model or decision rule is changed.
