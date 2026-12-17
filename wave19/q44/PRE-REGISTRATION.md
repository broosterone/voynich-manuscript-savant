# PRE-REGISTRATION - Q44

Workstream Q44, project *Voynich assault*, 2026-12-17. Folder: `wave19/q44/`.
Written before any registered statistic was computed.

## Question

Q44 (`alxbouchard/voynich-research`, docs/PISTES.md, after study 112, entry reproduced in
`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`):

> S112: distinguish the intercalary-cycle and regular-spacing explanations of the red centres of
> f103r using data external to the colours, predicting positions before choosing them.

The Codex study 111 (`research/2026-12-14-rouge-et-lune/`) established: f103r has 19 margin stars,
7 with red centres at ranks 1, 4, 6, 9, 12, 14, 17 from the top; that vector is identical to the
19-year intercalation set {3,6,8,11,14,17,19} up to rotation; and the cycle does not continue on the
22 other star pages. Its report explicitly leaves the two explanations tied and asks for a second,
external anchor.

## Prior exposure (honest note)

I had read, before fixing the rules below: the Codex RAPPORT/INVENTAIRE/METHODS of study 111,
`resultats/03-centres/centres.csv` (f103r rows), the Q44 entry, and our `wave1/b2-zodiac/REPORT.md`
(which does not bear on f103r). I know the observed red ranks and that they are a rotation of the
Metonic set. I have **not** computed any of the phase statistics, shape associations, text
associations or cross-page error counts registered below.

## Data

- `ZL3b-n.txt` (Zandbergen-Landini EVA 3b), f103r section: star comments (shape: points, dark/light
  wording) and the 54 text lines.
- `centres.csv` (Codex study 111): 19 f103r star centres, AI-read coordinates (x, y) on the Yale
  IIIF scan oid 1006254, visual colour R/C, ZL rank mapping, pixel medians. The same file gives the
  other 22 pages (305 further rows) used only in T5.
- `data/f103r_yale_1006254.jpg` - Yale IIIF full scan, sha256 `28a65644...b167beda` (identical to
  the Codex input hash). Used only to verify coordinates and to measure star extents.

**Colour is not re-read.** The red/clear vector is the Codex visual reading (two independent AI
readers agreed on all 34 f103r decisions; the pixel control agreed on 81/81 threshold-selection
centres). All registered tests are *conditional* on this vector; the only uncertainties that could
flip them are rank mislocalisations, which the ZL star comments independently confirm for f103r.

## Definitions

- Star sequence: the 19 stars in ZL document order, rank 1 = top.
- Observed vector `o = {1,4,6,9,12,14,17}` (red ranks).
- Metonic vector `m = {3,6,8,11,14,17,19}` (standard Alexandrian/Hebrew embolismic years).
- Rotation of a 7-subset on Z_19: add t mod 19 (19 stays 19).
- *Maximally even* (quota condition): every circular interval of L ranks contains
  floor(7L/19) or ceil(7L/19) members.

## Equivalence check E0 (mathematical, no threshold)

Enumerate all C(19,7) = 50 388 vectors. Count (i) maximally even vectors, (ii) rotations of `m`,
(iii) rotations of `o`. Report whether all three families are the same 19 vectors. This check is
the core of the report: if they coincide, *intercalary cycle* and *rank-regular spacing* make
literally the same positional prediction, and only the **phase** can discriminate them.

## Registered tests

### T1 - Phase under the writing-order calendar convention

- H_C1: a 19-year intercalary cycle read in writing order, year 1 at the first (top) star.
- Prediction: `m`. Statistic M = |o ∩ m| = 3 (arithmetic).
- Null: the 19 rotations of `m`; one-sided p = P(M' >= M).
- Decision: H_C1 supported iff p < 0.05.
- Secondary, **post hoc and not evidence**: the reverse reading (year 1 at the bottom) and the
  free phase (always 7/7) are reported separately.

### T2 - Phase under physical spacing

- H_S: the seven red marks are evenly spaced **in y** along the margin.
- T2a (phase given maximal evenness): for each rotation r, fit y = a + b*k to its seven y values in
  rank order (k = 0..6) and take the RMS residual S(r). Rank `o` among the 19 rotations by S
  (1 = most even). p = rank/19, the null being a uniform phase.
  **Power note, fixed now:** since all 19 phases are equally likely under H_C, the smallest
  attainable p is 1/19 = 0.0526 > 0.05. T2a can therefore never reject H_C at alpha = 0.05 from a
  single page; it is registered as descriptive (rank and effect size only).
- T2b (identity claim): find the 7-subset of the 19 stars minimising the same RMS over **all**
  50 388 subsets. H_S is *supported* iff the observed set is an argmin; otherwise report the
  percentile of `o` among all subsets and the identity (ranks) of the argmin. No p-threshold: the
  claim is an identity, not an excess.
- T2c (secondary): same as T2a using cumulative text line numbers instead of y.
- Control C1: repeat T2a with the 19 y values randomly permuted among ranks (10 000 draws, seed
  20261217); under permuted geometry the rank of `o` must be ~uniform (mean rank ~10). This checks
  that the statistic is not degenerate.

### T3 - Shape association (external variable: number of star points)

- Data: ZL comment points (6, 7 or 8), joined to ranks by document order.
- Primary: Fisher exact test (two-sided) on points in {7,8} x red/clear, excluding the single
  6-point star (rank 4). Alpha = 0.05.
- Secondary: permutation test (10 000, seed 20261217) of the mean point difference red minus
  clear, all 19 stars.
- Fixed interpretation: both H_C and H_S are silent on shape. An association would reveal a third
  factor linking shape and colour; no association means shape provides no anchor.

### T4 - Text association (external variable: text structure)

- Unit i = the text between star i and star i+1 (19 units, last to end of page).
- Features: number of lines, number of words.
- Test: Mann-Whitney U, two-sided, red vs clear; Bonferroni alpha = 0.025 for two features.
- Secondary: same for the 18 `<%>`-paragraph units (star assigned to the nearest preceding
  `<%>`).
- Fixed interpretation: both H_C and H_S predict no difference; a difference would indicate
  text-driven marking, i.e. a third mechanism.

### T5 - Cross-page continuation (external to f103r's colours; replication of the Codex negative)

- Data: all pages in `centres.csv` except f103r, in rank order, red/clear as read.
- Models: (a) one continuous Metonic phase across pages in bound order, best of 19 phases and both
  directions; (b) phase reset at each page, best phase per page; (c) strict alternation with free
  first colour per page.
- Statistic: total colour mismatches over main stars.
- Decision fixed now: multi-page H_C is rejected iff the best errors of (a) and (b) both exceed
  twice the error of (c). Exact-match counts per page are also reported.

### T6 - Count plausibility (descriptive, no threshold)

Observed k = 7 red on n = 19 stars.

- Under the quire's dominant alternation (T5 data): k would be 9 or 10, so P(k=7) = 0.
- Under a spacing rule with k free and uniform on 1..18: P(k=7) = 1/18.
- Under H_C with each star a year of a 19-year cycle: P(k=7) = 1.
Report this table as a likelihood ratio with the priors written down; it is not a test.

## Global decision rule

- T1 success would give the calendar its only predictive success; failure leaves it unanchored.
- T2b success would make physical spacing the unique explanation of the phase; T2a alone can never
  reach alpha = 0.05 and will be reported as suggestive at best.
- If T1, T2a/T2b, T3 and T4 give no anchor, Q44 is declared **not closable** with the available
  data: the missing datum is an independent phase indicator (dated label, moon phase, second copy,
  or a documented convention). The report will state this explicitly rather than claim a tie.

## Positive and negative controls

- PC1 (T1): replacing `o` by `m` must give M = 7 and p = 1/19.
- PC2 (T2a): a synthetic rotation chosen to minimise S must give rank 1; a random rotation gives a
  uniform rank.
- NC1 (T3/T4): with red/clear labels shuffled (10 000 draws) the tests must be non-significant at
  least 95% of the time at their nominal alpha.
- C1: see T2.

## Reproduction

`python3 src/analysis.py` from `wave19/q44/` regenerates every number into `data/results.json`
and `data/analysis_log.txt`.
