# PRE-REGISTRATION - Q56 free paths between pages and context-dependent abbreviations

Workstream Q56, project *Voynich assault*, 2026-12-17. Folder: `wave20/q56/`.
Written before any Q56 statistic was computed on the manuscript or on the controls.
No word of Beinecke MS 408 is assigned a meaning anywhere in this workstream.

**Prior exposure (honest note).** Before fixing the rules below I had read: the Q56 entry of
`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`; the Codex study `research/2026-12-12-unites-de-lecture/grille/RAPPORT.md`
and its PISTES.md summary line; our `wave2/b6-line-grammar/REPORT.md` and `wave7/g1-position-dependence/REPORT.md`;
`wave10/q41-rearrangement/REPORT.md`. The design below is informed by what exists, but every threshold,
control and decision rule is fixed here, before the runs.

## 1. Question

Q56 of the map, from `docs/PISTES.md` (Codex repo, section "Pistes 8-9 déc", line for the study of
2026-12-12):

> Line grids 2-12 columns: written order wins in both directions, but free paths between pages and
> context-dependent abbreviations are not covered.

The Codex study (`grille/RAPPORT.md`) filled lines into a grid of C = 2..12 columns, then read the grid
column by column (the operation and its inverse), and asked whether the reordered sequence predicts the next
grouped sign better than the written order. Written order won on ZL A, ZL B, IT A and IT B, and the reader
recovered 528/528 imposed grids on Latin and Italian passages with zero alarms on 73 negative witnesses. Its
own scope note leaves open: *"les parcours sur des pages entières, les règles qui changent de ligne en ligne
et les écritures où l'unité à déplacer diffère du signe groupé"* - paths over whole pages, rules that change
from line to line, and writings where the unit to move differs from the grouped sign.

Q56 is therefore split here into three testable sub-questions plus one that is not testable from text alone:

- **A. Unit.** Does the within-line verdict survive when the unit is not the raw EVA character but a
  standard grapheme (`ch`, `sh`, `ee`, `ii`, `iin`)?
- **B. Context.** Does it survive when the predictor is order-2 instead of order-1, i.e. when the
  "abbreviation" may depend on two preceding units (context-dependent expansion)?
- **C. Pages.** Does the text prefer written page order over row-aligned page interleaving, i.e. is a free
  path between pages detectable?
- **D. Line-varying rules.** A rule that changes from line to line is not falsifiable from text alone
  (any line can be reordered to any other order post hoc). We quantify the post-hoc inflation instead of
  pretending to test it.

## 2. Data

Read-only shared sources copied into `data/`: `ZL3b-n.txt` (EVA-), `IT2a-n.txt` (EVA-T).
Controls copied from our earlier waves: `latin_pg218.txt` (Caesar, wave2/e1-bounds), `timm_selfcitation.txt`
(Timm/Schinner-style self-citation, wave2/e1-bounds). GC2a is excluded: its v101 alphabet is not
EVA-comparable (B6/G1 convention).

Parsing uses the B6 IVTFF subset parser (copied as `src/ivtff.py`): paragraph-type lines only
(`meta[0] in "@+*=~&"` and `meta[1] == "P"`); tokens kept only if they match `^[a-z]{1,20}$`; a line is
dropped if it has fewer than 2 clean tokens. The marker (first meta character) is kept: `@`/`*` = paragraph
start, `+` = continuation, `=` = paragraph end.

## 3. Part A - within-line grids: units and context

### 3.1 Units

- **U1** = single EVA characters of clean tokens (the Codex unit, as grouped by EVA itself).
- **U2** = standard graphemes, longest match first over the fixed list `{ch, sh, ee, ii, iin}`, else the
  single character. This list is fixed in advance from the EVA conventions (multi-character codes for one
  glyph), not chosen from results. The same unitization is applied to every corpus.

### 3.2 Lines and split

Lines with at least **16 units** in the given unitization (Codex's admission rule). Train/test split by
quire, never by page: quires are taken in order of first appearance in the IVTFF file and assigned
alternately to TRAIN and TEST (first quire TRAIN). The `$Q` tag of the page header gives the quire. No page
of a TEST quire is ever used to fit a model or to choose a permutation.

### 3.3 Models (fixed hyper-parameters)

Vocabulary and counts from TRAIN lines only. `UNK` for any TEST unit unseen in TRAIN.

- **M1 (order-1):** `P(u|v) = (c(v,u) + a*P1(u)) / (c(v) + a)`, `a = 10`,
  `P1(u) = (c(u) + 0.5) / (N + 0.5*(|V|+1))` with `UNK` in `V`.
- **M2 (order-2):** `P(u|v,w) = (c(w,v,u) + a2*P(u|v)) / (c(w,v) + a2)`, `a2 = 10`, backing off to M1.

Score of a sequence `s` under a model = mean over scored transitions of `log2 P(s[k] | s[k-1])` (M1) or
`log2 P(s[k] | s[k-2], s[k-1])` (M2). For every comparison between models (Section 3.6) the scored
transition set is the same: positions `k >= 2` (two predecessors). For every comparison between
permutations the scored transitions are all `k >= 1` (M1) or all `k >= 2` (M2) of the line.

### 3.4 Permutations

For a line of length n and width C in 2..12: write the units row by row into a grid of C columns (last row
possibly incomplete), read column by column top to bottom, skipping empty cells: this is the **forward**
permutation. Its **inverse** is the second permutation. Per line, both are computed and duplicates removed
(a full square grid has forward = inverse). Up to 22 non-identity permutations per line; the identity
(written order) is always the reference.

### 3.5 Scoring a grid

For each TEST line and each permutation `p`: `delta(p) = score(p(s)) - score(s)` in bits per transition.
The aggregate gain of `p` is the transition-weighted mean of `delta` over lines. CI: 99% percentile
bootstrap over lines, 1999 resamples, seed 20261217.

**Decision (pre-registered):** a grid `(C, direction)` is **ACCEPTED** for a corpus and condition iff
`gain >= 0.10 bits/transition` (the Codex threshold) **and** the 99% CI lower bound is `> 0`.
**Written order wins** in a condition iff **no** grid is accepted. A claim "written order wins" is made
for the manuscript only if it holds in **both** ZL and IT.

### 3.6 Conditions and controls

Pre-registered conditions on the manuscript:

| ID | Unit | Model | Purpose |
|---|---|---|---|
| A1 | U1 | M1 | Codex replication |
| A2 | U2 | M1 | unit robustness |
| A3 | U1 | M2 | context robustness |

Calibration, on Latin (Caesar) re-cut into lines with the ZL line lengths of the same unitization:

- **Positive control (imposed grids).** For each C and direction, the grid permutation is imposed on each TEST Latin line; the reader is trained on the untouched TRAIN Latin lines. A grid is **recovered** iff its gain over written order is `>= 0.10` bits and the 99% CI lower bound is `> 0`. **Power gate: at least 20 of 22 grids recovered** for U1/M1. If the gate fails for a condition, that condition is declared UNDER-POWERED and its manuscript result is reported as inconclusive rather than negative.
- **Negative control.** `timm_selfcitation.txt` cut into ZL lengths (U1/M1): no grid may be accepted. Any accepted grid is reported as a false-positive rate, and the manuscript verdict for that condition is downgraded to inconclusive.
- Latin lines: split at the midpoint of the wrapped text (first half TRAIN, second half TEST).

### 3.7 Context-dependence measurement

On TEST lines of each corpus (ZL, IT, Latin wrapped, Timm wrapped), with the same split rule:
`gain2 = score_M2 - score_M1` in bits/transition on the common positions `k >= 2`, with a 99% bootstrap
CI over lines. This is the operational meaning of "context-dependent" available from text alone: how much
of the next unit is predicted by the second predecessor. It cannot distinguish an abbreviation from a
language; it only measures the strength of the context effect.

### 3.8 Post-hoc inflation (sub-question D)

On TEST lines, for each line take the best of the 23 orders (written + up to 22 grids) after seeing the
data; report the mean best gain. Do this for ZL and for Timm (pure generator). If ZL's post-hoc gain is
inside Timm's range, per-line rule choice carries no evidence. This quantifies why line-varying rules
cannot be tested.

## 4. Part B - page paths

### 4.1 Sequences and pairs

Pages in the order of appearance in the IVTFF file (the manuscript's written order). For each P0 line:
first and last clean unit (U1).

- **Written pairs W:** for consecutive pages `(i, i+1)` (both with P0 lines), if the first P0 line of page
  `i+1` has marker `+` and the last P0 line of page `i` has marker `!=` `=`: pair
  `(last unit of page i last line, first unit of page i+1 first line)`.
- **Interleave pairs I(j):** for consecutive pages `(i, i+1)` and each line number j present as a P0 line on
  both pages, if page `i+1` line j has marker `+` and page `i` line j has marker `!=` `=`: pair
  `(last unit of page i line j, first unit of page i+1 line j)`. This is the row-aligned page-interleave
  path, the page-level analogue of the columnar grid.

### 4.2 Score and null

`P(next | prev)` from M1 trained on all within-line transitions of the same corpus (all P0 lines, no
split needed: the model never sees cross-line pairs). For a pair `(e, s)`: `score = log2 P(s | e)`.
Null for each pair: keep `e`, draw `s` uniformly from all first units of continuation (`+`) P0 lines of
the corpus, 200 draws, average. `delta = score_observed - mean_null`, per pair. Aggregate = mean over pairs,
99% bootstrap CI over pairs (1999 resamples, seed 20261217).

### 4.3 Controls

- **Latin written (positive).** Caesar wrapped into pseudo-pages with the ZL page structure (same number of pages, same lines per page, same line lengths). All lines are continuations. W pairs must give `delta > 0` with CI lower bound `> 0`.
- **Synthetic interleave (power).** The same wrapped Latin, but the text is written into the page slots row-major instead of page-major (blocks of K=4 pages): the true path is now the interleave. The I pairs must give `delta > 0` with CI lower bound `> 0`, and the I delta must exceed the W delta. K=2 is reported as a secondary condition.
- **Shuffled pages (negative).** Lines of the wrapped Latin shuffled across pages: neither W nor I may be positive.

### 4.4 Decision (pre-registered)

- **Power gate:** synthetic interleave passes (I delta > W delta and I CI lower > 0) and Latin written passes.
- On the manuscript: **WRITTEN SUPPORTED** if W delta CI lower `> 0` and W delta > I delta;
  **FREE PATH SUPPORTED** if I delta CI lower `> 0` and I delta > W delta;
  otherwise **INCONCLUSIVE** (the text does not decide the page path at this power).

## 5. What "closing" Q56 would mean

Q56 is **CLOSED (answered)** only if all three text-testable parts resolve:

1. A1, A2, A3 all pass their calibration gates and written order wins in ZL and IT under each;
2. Part B reaches a WRITTEN or FREE verdict (not INCONCLUSIVE) on the manuscript;
3. The post-hoc inflation result is reported.

If Part B is INCONCLUSIVE, Q56 is **CLOSED AS NOT DECIDABLE FROM TEXT ALONE** for the page-path clause,
provided the calibration shows where power is lost (exact numbers), and remains **PARTIAL** for anything
that would require an external anchor (a known source text, content, or physical evidence). A line-varying
rule is **not decidable in principle** from text alone, stated with the measured post-hoc inflation.

## 6. Reproduction intent

Scripts: `src/build_data.py` (parse and unitize), `src/gridlib.py`, `src/part_a.py`, `src/part_b.py`,
`src/inflation.py`. Outputs in `data/`: `part_a.json`, `part_a_calibration.json`, `part_b.json`,
`inflation.json`, plus CSV tables. Seed 20261217 everywhere. The run is deterministic.
