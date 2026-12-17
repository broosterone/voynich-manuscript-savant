# Q31 · Pre-registration: why `ee` and `dy` co-occur less than expected

**Question.** Q31 in the Codex project's open-questions map: "S132: explain why `ee` and `dy` co-occur less than expected at fixed page and start, integrating available space, length and hand habits before any value hypothesis." Source: `docs/PISTES.md`, entry "Après l'étude 132" (PISTES.md fetched 2026-12-16, SHA-256 recorded in `src/PISTES.md`).

**Prior result (study 132, upstream).** Among the sixteen forms `(o|qo)(k|t)(ee?)(d?y)` - each with a single construction in the upstream table - the odds of the double middle `ee` (against `e`) before `dy` are 0.45 times the odds before `y` (IT, 99% CI 0.32-0.63, p = 1.5e-10), 0.43 in ZL. The reading is dominated by Currier B; length compensation or a graphic effect were explicitly left open.

**State of knowledge at pre-registration.** The sixteen-form inventory (counts by edition, hand, language), the upstream published numbers (middle.csv, middle_power.csv, middle_strata.csv, fetched) and the earlier waves' conclusions (H2 length control; Q28 anticipation bound) were read before writing this file. No Q31-specific statistic (odds ratio, conditional test, curvature, per-hand or per-space split) has been computed by this workstream yet.

## Data and extraction

Read-only shared corpus, pinned by SHA-256 at run time:

- `ZL3b-n.txt` (Zandbergen-Landini, EVA) and `IT2a-n.txt` (Takahashi, EVA-T), from `tmp/voynich-2026-12-16/`.

Sample: fields on P0 lines (meta ending in `P0`, any of `@+*=~&`) of pages whose `$L` is A or B. Strict IVTFF field policy (study 132's `split_fields`, policy "strict"): comments removed, `[...]`/`{...}` groups replaced by `?`, fields split on `.` only (a comma never splits), and a field is eligible only if it is `^[a-z]+$`. Targets are literal matches of `(o|qo)(k|t)(ee?)(d?y)`. The **same** reading is the set of targets identical in both editions at the same page, line, field index, field count and exact word. IT, ZL and same are dependent readings of one manuscript and are all three always reported.

## Primary test (replication)

Within each stratum page x start x tall, the table is (middle e/ee) x (end y/dy). The common conditional odds ratio `theta` is the conditional MLE; the exact null distribution of `X = sum(ee_dy)` is the convolution of hypergeometric laws; the two-sided p is `min(1, 2*min(P(X<=x0), P(X>=x0)))` at `theta=1`; the 99% CI inverts the tilted laws at 0.005 in each tail (exactly study 132's convention). 

**Decision R.** The association is *replicated* iff `theta < 1` with `p <= 0.01` in both IT and ZL. It is *not replicated* otherwise.

## H - hand habits

Hand `$H` is a page attribute (hand is therefore already nested in the page strata). Per hand 1, 2, 3, 5 (4 and `@` reported, not tested): `theta_h`, 99% CI, p, informative strata. Homogeneity statistic `D_H = log theta(hand2) - log theta(hand3)`; calibration by parametric bootstrap under the pooled common `theta` with each stratum's observed margins, 999 replicates, seed 20261217. Languages A/B are reported descriptively (A has ~144 targets, one informative stratum upstream).

**Decision H.** *Hand habits explain* iff `p_H <= 0.01` and the larger of `theta(hand2), theta(hand3)` is `>= 0.8` with its 99% CI containing 1. *Hand habits do not explain* iff `p_H > 0.01` or both `theta(hand2)` and `theta(hand3)` are `< 0.8` with 99% CI upper bound `< 1`. Otherwise *indeterminate*.

## S - available space

For each target, R = total EVA characters of the following fields of the same line (raw token lengths), and F = field index. Pre-registered bins: N1 = R <= 10, N2 = 11-24, N3 = R >= 25. Per-bin `theta`, 99% CI, p (same strata). Heterogeneity `D_S = log theta(N1) - log theta(N3)`, parametric bootstrap as in H with the per-stratum-bin margins, 999 replicates.

Space-pressure check: within the sixteen forms, the association between word length and R (page-stratified permutation, 999 replicates); and, on all clean words, mean length by R bin with page fixed effects (descriptive).

**Decision S.** *Space explains* iff `p_S <= 0.01` and `theta(N3) >= 0.8`. *Space does not explain* iff `theta(N3) < 0.8` with 99% CI upper bound `< 1` in IT and ZL, or `p_S > 0.01` with every bin's `theta < 1`. Otherwise *indeterminate*. Q28's published bound (shortening in the last rank closes at most 24.4% of the deficit, 58.0% in the last two ranks) is cited as external evidence, not redone.

## L - length

**L0 (identifiability, analytic).** Within the 2x2 table, the interaction is exactly the second difference of the log length-preference profile at L = 6; any 2x2 table can be fitted by some profile. Length is therefore not identifiable from the sixteen forms alone, and no test within them can decide it. This is stated before any computation.

**L1 (curvature ladder).** Three independent contrasts estimate `kappa(L) = log f(L-1) + log f(L+1) - 2 log f(L)`:

- `kappa(5)`: `log theta` on start = o (lengths 4/5/5/6, strata page x tall);
- `kappa(6)`: `log theta` on start = qo (lengths 5/6/6/7, strata page x tall);
- `kappa(7)`: `log OR` of the 2x2 (middle ee/eee) x (end y/dy) on start = qo (lengths 6/7/7/8, strata page x tall), with the same exact machinery.

Each is reported with its 99% CI (for `kappa(7)`, IT and ZL pooled counts are not used; each reading is reported separately and its CI comes from the same convolution).

**Decision L1.** A smooth length preference is *consistent* iff the three point estimates have the same sign and `max - min <= log 2`, with all pairwise 99% CIs overlapping. It is *refuted as a smooth preference* iff at least one pair of 99% CIs is disjoint or `max - min > log 2` in any reading. Otherwise *indeterminate*.

**L2 (external plausibility bound).** From the length pmf of clean words on the same pages (each page weighted equally), `kappa_ext(6) = log f(5) + log f(7) - 2 log f(6)`; and the same on the k/t + y/dy family after removing the sixteen forms. Pre-registered interpretation: the required `|kappa|` is `~0.8` (log 0.45); L2 can only say whether a preference of that curvature is of the same order as the corpus length distribution. It can neither confirm nor refute length on its own, because that distribution is itself shaped by morphology; this is stated in advance.

## G - context of the e/ee preference (descriptive)

For the k/t family `(o|qo)(k|t)(ee?)([a-z]+)`, the e/ee ratio by exact remainder R (n >= 30): the rank of `dy` among them, and the ratio by first character of R at fixed page and prefix (conditional OR for (e|ee) x (R starts with d vs not), exact test). Purpose: say whether `dy` is exceptional or one instance of ending-specific preferences. No decisive verdict.

## Controls

- **C1 estimator.** Fed the upstream `middle_strata.csv` (their own strata), our implementation must return IT `theta = 0.4516713`, 99% CI (0.3241594, 0.6262504), p = 1.515564e-10, and ZL `theta = 0.4272443`, CI (0.3037328, 0.5976424), p = 2.298663e-11, to 1e-4 on `theta` and CI, 5% relative on p. If it does not, the implementation is fixed before any manuscript number is used.
- **C2 power.** For each reading, 500 simulated data sets at `theta = 1` and at `theta = 0.45` (observed margins), same seed rule; the test is calibrated iff the false-positive rate at `theta = 1` is `<= 3%`. The power at 0.45 is reported; the hand and space subset tests are declared *informative* only if their simulated power at 0.45 is `>= 50%`.

## Verdict rules for Q31

- **CLOSED-EXPLAINED** if H or S is decided *explains*. (L cannot close it by design, see L0/L2.)
- **CLOSED-NOT-EXPLAINED-BY-MECHANICS** if H and S are decided *do not explain* and L1 is *refuted as a smooth preference*; the association is then a form-specific correspondence with no length, space or hand origin, and no value hypothesis is implied.
- **OPEN** otherwise, with the missing piece named: an independent measurement of the scribe's length preference (or a semantics-independent separation of length from morphology), and more data in variety A.

Every analysis is run on IT, ZL and same. Seeds: 20261217.

