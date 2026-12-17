# Q28 · Pre-registration: earlier anticipation and the reading value

**Question.** Q28 in the Codex project's open-questions map: "S135: an earlier anticipation than final position is possible; the bound leaves intact the question of a reading value." Source: docs/PISTES.md, entry "Après l'étude 135" (PISTES.md SHA-256 `30f5064afbd9bd51b0c8ef76d266b60ac979d963e705d00ad7715a27fcc83563`).

**Study 135** (research/2026-12-15-place-restante/, report SHA-256 `1ab89b2033f5cf42e14e59170748b03d79c49e6d2a8a820d84604a5e15654ae1`) bounded how far a final shortening `ee -> e` could move the deficit of `ee` before `dy` relative to `y` among sixteen forms `(o|qo)(k|t)(ee?)(d?y)`. It tested the last rank and, as a sensitivity, the last two ranks. The question now asks whether shortening anticipated earlier than the final position could do more, and notes that no such bound decides what `ee` versus `e` means for reading.

**Data (read-only, pinned before analysis).**
- `ZL3b-n.txt` SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` (Zandbergen-Landini, EVA).
- `IT2a-n.txt` SHA-256 `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` (Takahashi, EVA).
- `middle_strata.csv` (study 132 inventory) SHA-256 `1651bf639e36ca805aaab1e3a9e480188cef6e1d66a6107a62349b65cc81a8a9`.
- Reference outputs of study 135 to be reproduced exactly: `positions.csv` SHA-256 `d6f5d4e0d9ea86edc2d27f0d07e791db5b8a57e4855ef592404ec33107abac3b`, `summary.csv` SHA-256 `8db9f3d0e7415ed694bbf180b47d7204c1996665d72fc2e577bcac8e3bab7250`, `controls.json` SHA-256 `3f3f7a8d2b003aeb5aa5ad8b0a983c093ed8921a3050efdad1960172bff99767`.

**Sample and extraction (identical to S135).** All P0 prose fields on pages whose Currier language in ZL metadata is A or B. Strict IVTFF field policy: never join the two sides of an invalid slot; an unreadable field is kept as a position. Targets are literal matches of `(o|qo)(k|t)(ee?)(d?y)`. The "same" reading is the intersection by page, line, field index, field count of the line and exact word. IT, ZL and same are dependent readings of one manuscript; all three are always reported.

**Position measure (new, exact).** For each target, the distance is the number of fields to the nearest of: end of line, drawing break (`<->` or `<~>`), or an immediately following unresolved field. Ties at equal distance prefer an explicit boundary over an uncertain one, as in S135. S135's rank is min(distance, 3); this will be checked against its published position counts. Distance from line start (1-based field index) is computed as a placebo.

## Analysis A: anticipation-depth curve

For k = 1..8 and k = all, the editable short-dy targets are those with distance <= k. In each stratum of page x prefix x gallows, let N be positions, D dy endings, K double `ee`, X their intersection. Restoring one short dy adds (N-D)/N to S = sum(X - DK/N). The exact maximum S_k restores every editable short dy and no short y (S135's theorem). Report:

- S_0, W = sum D(N-D)/N, effect = S/W;
- f(k) = min(1, (S_k - S_0)/(-S_0)) (closure), p_k = exact maximum inclusive left tail under within-stratum exchangeability;
- k50, k90, k100 = first k with f >= 0.50, 0.90, 1.00.

**Pre-registered decision A.** Anticipation is *sufficient* iff k100 <= 4 in all three readings. It is *not excluded* at depth k iff p_k > 0.01. It is *unbounded in practice* if k90 exceeds the median distance of all targets to their nearest boundary (then "anticipation" covers most of a line and is no longer a space explanation). No k is added or removed after results.

## Analysis B: where does the association live?

Partition positions into C1 = {distance 1}, C2 = {distance 2}, C3 = {distance >= 3}; finer classes {3-4, 5-8, >8} are descriptive. For each class and reading compute the class-restricted table per stratum (N_c, D_c, K_c, X_c), S_c, W_c, effect_c = S_c/W_c, closure_c = min(1, gain_c/(-S_c)) if S_c < 0, and the exact conditional left-tail p_c. Holm correction at 0.01 across {C1, C2, C3} within each reading.

**Pre-registered decision B.** Anticipation as an explanation would place the deficit near boundaries: it is *refuted as sufficient* iff C3 shows effect < 0 with Holm-adjusted p <= 0.01 in any reading. It is *supported* iff C1 shows effect < 0 with Holm-adjusted p <= 0.01 and C3 does not. Otherwise *indeterminate*.

## Analysis C: start-distance placebo

Same three classes measured from the line start (<=2, 3-4, >=5 fields). **Pre-registered:** if the near-start class is significantly negative (Holm 0.01) in a reading where the near-end class is not, the association is positional rather than anticipatory; report as such.

## Analysis D: are short forms concentrated at boundaries?

Within each stratum, permute the ending labels (dy vs y) among targets, 1000 permutations, fixed seeds 2026121601-2026121603 (one per reading). Report observed versus permutation distribution for (i) number of short dy at distance <= 1 and <= 2, (ii) closure f(1), f(2). **Pre-registered:** edge concentration is *present* iff the observed value exceeds the 95th percentile for distance <= 2 in at least two of the three readings. This is a diagnostic: it separates "short forms sit at edges" from "the ee-deficit sits at edges".

## Controls (before the manuscript test)

1. **Reproduction.** The extraction must reproduce all 17 rows of S135's `positions.csv` exactly and its `summary.csv` scores (S_0, W, S_1, S_2, p_1, p_2, minimum_unrestricted) to the last displayed digit; every cell of every row of `middle_strata.csv` must match. Failure stops the extension.
2. **Exhaustive small tables.** For every 2x2 table with n <= 6 and every slot count, compare S_k and minimum restorations to brute force over all editable subsets; check p_k against direct enumeration of allocations.
3. **Synthetic scenarios** (S135 design: 32 strata of size 20, ten dy and ten double variants; 1000 runs each, fixed seeds): (E) shortening only at distance <= 2, must give f(2) = 1.00 in >= 95% of runs; (P) persistent dependence drawn with weights proportional to choose(10,X)^2 (1/4)^X plus edge shortening, must give mean f(2) < 0.50 and mean S_C3 < 0; (M) mixed half edge, half persistent, mean f(2) in [0.20, 0.80]; (N) null with no shortening and no dependence, fraction of runs with S_0 < 0 in [0.40, 0.60]. These check the machinery under known answers, not historical power.

## Reading value (pre-registered as not testable here)

The bound holds fixed the sixteen forms, the endings, the prefixes and the gallows, and only moves `ee` to `e`. No outcome of A-D can show that `ee` and `e` share a value or that they differ: success of the bound would only show compatibility with a mechanical shortening, and failure only that shortening alone cannot explain the association. A value claim needs an independent anchor (a known-plaintext passage, an aligned gloss, or a predicted contrast that is not fitted to this table). This is reported as a limitation, with what evidence would settle it. Image data are not needed for Q28; the one image-based check that would matter (verifying the e/ee transcription of the 1126 common targets against Beinecke IIIF scans) is documented as a next test, not performed.

## Rules

No threshold, class boundary, window or scenario is changed after seeing the results. All readings and all negative results are reported. Direction was chosen after S132/S135 observed the association; these remain post hoc directional bounds. Code and outputs are kept in this folder.
