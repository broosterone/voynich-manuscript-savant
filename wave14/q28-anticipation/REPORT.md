# Q28 · Earlier anticipation than final position, and the reading value

Workstream Q28, wave 14, Voynich assault, 2026-12-16. Folder: `wave14/q28-anticipation/`.
Pre-registration: [PRE-REGISTRATION.md](PRE-REGISTRATION.md), written before the extension was run.
Code: `src/q28.py` (main), `src/verify_q28.py` (independent traversal). Outputs: `data/`.

## Résumé (français)

L'étude 135 a borné le raccourcissement *ee* → *e* à la dernière position (et, en sensibilité, aux deux dernières) : même en restituant tous les *ee* admissibles, le déficit de *ee* devant *dy* subsiste. Q28 demande si une anticipation plus précoce pourrait en expliquer davantage, et rappelle que cette borne ne dit rien sur une valeur de lecture. Nous étendons la borne exacte à toutes les distances à la limite la plus proche (0 à 8 champs, puis illimité), sur IT, ZL et leur accord. Le déficit global est entièrement comblable si le scribe abrège dans les 3 champs précédant une limite (ZL, accord) ou 4 (IT) ; mais l'association demeure forte et significative chez les groupes situés à 3 champs ou plus de toute limite (effets de −15 à −18 points, p de Holm ≤ 0,001), sans décroissance avec la distance. Une anticipation liée à la place disponible ne rend donc pas compte de l'association observée. Aucun test de ce type ne peut décider si *ee* porte une valeur de lecture distincte : il faudrait un ancrage sémantique indépendant, documenté ci-dessous.

## Question

Q28 of the parallel project's register (`docs/PISTES.md`, entry "Après l'étude 135"):

> "S135: an earlier anticipation than final position is possible; the bound leaves intact the question of a reading value."

Study 135 tested whether the deficit of `ee` before `dy` (relative to `y`) among the sixteen forms `(o|qo)(k|t)(ee?)(d?y)` could be produced by the scribe shortening `ee` to `e` at the end of a line or before a drawing. It allowed shortening at the last group (and, as a sensitivity, the last two) and found that this closes at most 24.4% (last rank) or 58.0% (last two ranks) of the deficit on the common sample. Q28 has two parts: (a) an anticipation earlier than the final position was not bounded; (b) the bound says nothing about whether `ee` has a reading value.

## Source

Parallel project `https://github.com/alxbouchard/voynich-research` (French), fetched 2026-12-16 through `raw.githubusercontent.com`:

- `docs/PISTES.md` (SHA-256 `30f5064a…`) - the Q28 entry.
- `research/2026-12-15-place-restante/RAPPORT.md` (`1ab89b20…`), `PROTOCOLE.md`, `METHODS.md` - study 135.
- `research/2026-12-15-place-restante/src`: `run135.py`, `bound135.py`, `verify135.py`, `controls135.py`, and the IVTFF helper `research/2026-12-12-initiales-masquees/src/corpus.py`.
- `research/2026-12-15-racines-et-table/resultats/middle_strata.csv` (`1651bf63…`) - study 132 inventory.
- Study 135 outputs `resultats/positions.csv` (`d6f5d4e0…`), `summary.csv` (`8db9f3d0…`), `controls.json` (`3f3f7a8d…`), kept in `data/reference/`.

## Data

Read-only, pinned, from the shared corpus folder:

- `ZL3b-n.txt` (Zandbergen-Landini, EVA), SHA-256 `bf5b6d4a…` - 1895 eligible targets.
- `IT2a-n.txt` (Takahashi, EVA), SHA-256 `7f27a8b0…` - 1954 eligible targets.
- `same`: 1126 targets present in both editions at the same page, line, field index and field count with the exact same word. 89 boundary disagreements between editions.
- `GC2a-n.txt` (v101) is available but not used: the sixteen-form sample is defined in EVA and S135 itself uses only IT and ZL.

Sample: all P0 prose fields on pages whose Currier language is A or B, strict IVTFF field policy (an invalid slot is never joined; an unreadable field stays a position). ZL has 3073 unresolved fields against 71 in IT, which matters below.

## Method

**Position measure.** For each target, the exact distance in fields to the nearest of a line end, a drawing break (`<->`, `<~>`) or an immediately following unresolved field (S135 tie order). S135 pooled everything beyond two as rank 3; the extension keeps the exact distance.

**Analysis A (anticipation depth).** For a window k, the editable short-`dy` targets are those at distance ≤ k. In each stratum of page × prefix × gallows, with N positions, D `dy`, K double `ee` and X their intersection, restoring one short `dy` adds (N−D)/N to S = Σ(X − DK/N). Restoring every editable short `dy` and no short `y` is the exact maximum (S135's theorem). Report closure f(k) = min(1, (S_k−S_0)/(−S_0)), the exact maximum left tail p_k, and the first depths k50/k90/k100.

**Analysis B (localization).** Partition positions by distance: C1 = {1}, C2 = {2}, C3 = {≥3}; finer classes {3-4, 5-8, ≥9} are descriptive. Each class is tested on its own restricted 2×2 tables (N_c, D_c, K_c, X_c per stratum), with the exact conditional left tail under within-stratum exchangeability, Holm-corrected at 0.01 over the three classes.

**Analysis C (placebo).** The same three classes measured from the *start* of the line (≤2, 3-4, ≥5 fields): a symmetric positional effect would show there too.

**Analysis D (edge concentration).** Ending labels are permuted among targets within each stratum (1000 permutations, fixed seeds): are short `dy` forms more frequent near boundaries than chance?

**Pre-registered decisions.**
- A: anticipation *sufficient* iff k100 ≤ 4 on all three readings; *not excluded* at depth k iff p_k > 0.01; *unbounded in practice* if k90 exceeds the median target distance.
- B: *refuted as sufficient* iff C3 is negative with Holm p ≤ 0.01 in any reading; *supported* iff C1 is significant and C3 is not.
- C: *positional* iff near-start is significant where near-end is not.
- D: edge concentration *present* iff above the 95th percentile at distance ≤2 in at least two readings.

**Controls (run before the manuscript test).** (i) Exact reproduction of study 132's strata and study 135's positions and bound values. (ii) Exhaustive brute force on every 2×2 table with n ≤ 6 and every window size, plus direct enumeration of the tails for all pairs of small strata. (iii) Known-answer synthetic scenarios on S135's design (32 strata of size 20): edge-only shortening (E), persistent dependence plus shortening (P), mixed (M), null (N), 1000 runs each with fixed seeds.

## Results

**Reproduction (control i).** 941 strata match every cell of `middle_strata.csv`; all 21 rows of `positions.csv` match; the S135 bound values at k = 1 and k = 2 match `summary.csv` on all three readings (scores, gain, closure, p). An independent traversal (`src/verify_q28.py`: lines read backwards, character-scanner field split) reproduces 667 IT/ZL strata, 1126 common targets and 89 boundary disagreements. Exhaustive control: 461 tables and 1650 exact tails checked; all pass.

**A. Anticipation-depth curve** (`data/window.csv`; S_0 = −53.00 IT, −54.03 ZL, −25.54 same):

| k | closure IT | closure ZL | closure same | p_k IT | p_k ZL | p_k same |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 11.7 % | 28.8 % | 24.4 % | 7.3e−9 | 7.7e−7 | 6.0e−4 |
| 2 | 42.2 % | 74.6 % | 58.0 % | 1.1e−4 | 0.0448 | 0.0369 |
| 3 | 77.5 % | 100 % | 100 % | 0.0765 | 0.897 | 0.727 |
| 4 | 100 % | 100 % | 100 % | 0.842 | 0.99999 | 0.992 |

k50 = 3 / 2 / 2 and k90 = k100 = 4 / 3 / 3 for IT / ZL / same. The window covers 29.5 % (IT), 46.0 % (ZL), 40.0 % (same) of targets at k = 3, and 41.3 / 58.3 / 52.0 % at k = 4; median target distance is 5 / 4 / 4. Decision A: *sufficient* = true on all readings; *not excluded* from k = 2 (ZL, same) and k = 3 (IT); *unbounded in practice* = false (k90 below the median distance).

**B. Localization** (`data/classes.csv`; effect = S_c/W_c in points, Holm p over C1/C2/C3):

| class | IT effect (p_Holm) | ZL effect (p_Holm) | same effect (p_Holm) |
|---|---:|---:|---:|
| C1 = d1 | −25.0 (0.70) | −18.4 (0.10) | −29.6 (0.44) |
| C2 = d2 | −5.8 (0.70) | −11.5 (0.09) | +13.2 (0.98) |
| C3 = d≥3 | **−18.2 (2.3e−10)** | **−17.9 (4.1e−8)** | **−15.1 (4.1e−4)** |

Descriptive fine classes (left-tail p, not Holm-corrected): d3-4 −21.5 / −23.1 / −20.3 (7.6e−4 / 8.0e−5 / 0.015); d5-8 −16.1 / −13.8 / −8.7 (6.0e−5 / 0.0023 / 0.086); d≥9 −15.1 / −11.6 / −14.6 (0.030 / 0.275 / 0.281). Decision B: *refuted as sufficient* on all three readings. The far class cannot be a by-product of edge shortening: shortening at distance < 3 does not alter the C3 table at all (its margins are class-local), and in a global-margins view it would bias C3 *upwards*, not downwards.

**C. Start-distance placebo.** The near-start class is not significant in any reading (−15.2, p_Holm 0.029; −15.5, 0.024; −10.1, 0.20), while the far-from-start class is in IT and ZL. No symmetric positional effect: `positional_placebo` = false.

**D. Edge concentration of short forms** (`data/permutation.csv`). At distance ≤ 2, short `dy` counts are 100 vs 95th percentile 99 in IT (p = 0.039), 182 vs 175 in ZL (p = 0.003), 91 vs 92 in `same` (p = 0.128); at distance 1 no reading exceeds chance (p = 0.27, 0.17, 0.15). Decision D: *present* by the two-of-three rule, but absent on the strict intersection and at distance 1.

**Synthetic controls (iii).** E: mean closure 0.984, mean S_far −0.09. P: mean closure 0.263, mean S_far −50.3 (negative in 100 % of runs). M: 0.484. N: S_0 negative in 46.4 % of runs. All within the coded pass criteria. One deviation must be stated: the pre-registration asked for f(2) = 1.00 in ≥ 95 % of runs in E; because f is capped at 1 and the pre-shortening association is itself random, only 92.1 % of runs reach f ≥ 0.95, and the share at exactly 1.00 is lower. This is a criterion-design miss, not a failure of the bound (E − P = 0.72).

## Interpretation

The two analyses answer the two halves of Q28 differently.

1. **Earlier anticipation can always be made to work as a bound.** If shortening is allowed anywhere within 3 fields (ZL, agreement) or 4 (IT) of a limit, the exact maximum closes the whole deficit. Since a median target sits 4-5 fields from a limit, this means "anticipation" at half a line is not excludable by the bound alone. This is exactly the limitation Q28 names.

2. **But the association is not organized like a space effect.** The `ee` deficit before `dy` is as strong at 3 or more fields from any boundary (−18.2, −17.9, −15.1 points) as anywhere else, and remains negative at 5-8 and ≥9 fields. A scribe compressing because space runs out cannot produce a deficit in the middle of a line, and as noted above, edge compression would if anything mask it there. The weak edge concentration of short forms (IT, ZL, not `same`) is compatible with a small mechanical component at line ends, but it cannot carry the whole association.

The apparent conflict between the two results is a property of the bound: it is a maximum over arbitrary restoration choices anywhere in the window, and each restoration also lowers the stratum's expected `ee` count everywhere else. It is not a decomposition of the deficit. The class tests, which give each part of the line its own margins, say where the association actually lives.

**Reading value.** Nothing here gives `ee` a value. The analysis holds the sixteen forms, the endings, the prefixes and the gallows fixed and only moves `ee`→`e`; a successful bound would only have shown compatibility with a mechanical shortening, and its failure only shows that shortening alone cannot explain the association. The far-field result makes a purely mechanical (space) explanation unlikely, which is consistent with `ee` being a systematic orthographic or grammatical variant, but does not demonstrate a meaning. That question needs an independent anchor.

## Limitations

- The direction was chosen after S132/S135 observed the association: these are post hoc directional bounds, not a two-sided discovery test.
- IT, ZL and `same` are dependent readings of one manuscript; p-values assume independence between strata and exchangeability within them. Repeated local patterns (formulaic phrases) can invalidate that.
- The class tests within one stratum are negatively correlated (fixed K); their marginal p-values and the Holm correction are approximate.
- ZL's 3073 unresolved fields count as potential boundaries, so ZL's near class mixes real line ends with unreadable spots; the intersection and IT are cleaner. The far-class conclusion does not depend on this (unresolved fields only create *nearer* boundaries).
- Distance is counted in fields, not in physical space; no blank width, word width or image is used.
- GC2a (v101) is not used; the sixteen-form inventory is EVA-based.
- No image was inspected, and no semantic anchor exists.

## Next test

1. **Image check (would need data):** verify the `e` vs `ee` transcription of the 1126 common targets on the Beinecke IIIF scans (`manifest.json` in the shared folder) and measure the actual blank before each target. A shortening story predicts short forms in physically narrow places; the text-only test could not see space. Needed: IIIF image tiles, word bounding boxes or an annotated sample, and a reader able to inspect the images.
2. **Semantic anchor:** an aligned gloss, a known-plaintext passage, or a value hypothesis for `ee` that predicts a contrast outside these sixteen forms (e.g., a following-field distribution fixed in advance) without being tuned on this table.
3. **Third reading:** map GC2a (v101) onto the EVA forms and repeat the class analysis as an independent transcription.

## Contributions

1. Exact extension of S135's bound to every anticipation depth: full closure needs k = 3 (ZL, agreement) or 4 (IT), and p > 0.01 from k = 2 / 3.
2. The `ee`-before-`dy` deficit is significant at distance ≥3 from any boundary in all three readings (−18.2, −17.9, −15.1 points; Holm p 2.3e−10, 4.1e−8, 4.1e−4), with no decline at 5-8 or ≥9 fields.
3. Edge concentration of short forms is weak: above chance at d ≤ 2 in IT and ZL, absent in the strict intersection and at d = 1.
4. Start-distance placebo: no near-start effect; the association is not a symmetric positional artifact.
5. Full reproduction of S135 (941 strata, 21 position rows, all k = 1/2 bound values) plus exhaustive checks (461 tables, 1650 tails) and known-answer controls (E 0.98, P 0.26, M 0.48, N 46.4 %).

## Files

- `PRE-REGISTRATION.md` - plan and thresholds, fixed before the extension.
- `src/q28.py` - extraction, verification, analyses A-D, controls.
- `src/verify_q28.py` - independent traversal and field scanner.
- `data/window.csv`, `data/classes.csv`, `data/permutation.csv`, `data/positions_exact.csv`, `data/coverage.json`, `data/controls.json`, `data/decisions.json`, `data/run.log`.
- `data/reference/` - pinned S135/132 reference outputs.

Reproduce: `python3 -B src/q28.py` (standard library only) then `python3 -B src/verify_q28.py`.
