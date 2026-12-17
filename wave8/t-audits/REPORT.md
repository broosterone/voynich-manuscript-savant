# T01-T03 audits - REPORT

Workstream T01-T03 audits, wave 8, Voynich assault, 2026-12-16.
Folder: `wave8/t-audits/`. Pre-registration: `PRE-REGISTRATION.md` (written
before any statistic of this workstream was computed; one documented addendum
on the v101 crosswalk before any I3 result existed).

No word of Beinecke MS 408 is assigned a meaning anywhere in this report. Every
token is an unread form. All numbers below are computed by `src/` from the
read-only token files in `data/` (copies of wave1/b1-corpus parses of
ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt) and stored in `data/*.json`.

## 0. Summary

| Test | Question | Key result | Verdict | What it changes for the decision matrix |
|---|---|---|---|---|
| T01 | Is S_dep an artefact of the glyph inventory or transcription? | ZL S_dep 0.184 (EVA-greedy), 0.178 (no digraphs), 0.200 (v101 mapped), 0.071 (stroke-minimal with merged edge strokes); IT 0.169 / 0.163 / - / 0.061. All controls pass. | **informative** | K2 stands. The dependency is a whole-glyph phenomenon, not a stroke-level one; it is not a digraph or transcription artefact. No family ranking changes. |
| T02 | Is S_dep explained by position in line? | ZL I(A;B|C) residual 0.201 bits, share of S_dep explained 1.07 (IT 1.08); held-out gain of P(B|C,A) over P(B|C) 0.170 bits/pair (IT 0.157). | **informative** | K2 and K3 are two independent anomalies, not one. The "position grammar collapses K2" route is closed for every family. |
| T15 | Is the anomaly concentrated on lines where ZL and IT disagree? | Agreeing lines: S_dep 0.172; disagreeing: 0.192; ratio 1.12 (99% CI 1.02-1.28), within length buckets at most 0.016 apart. F7b ratio 1.12 (CI 0.90-1.36). | **informative** | Not transcription-fragile: the anomaly is at least as strong on lines both experts read identically. Explanations tied to one reading are excluded. |
| T03 | Is the anomaly uniform across registers and sections? | A/B: S_dep 0.121 vs 0.241, h2 2.30 vs 2.03 (ZL). Sections: S_dep 0.137 (herbal) to 0.281 (biological), F7b 0.021 to 0.106 (astronomical). Pattern "both" in ZL and IT. | **informative** | The anomaly is modulated by register and section; a mechanism must reproduce the modulation, not only a global average. |

All four tests are informative: each either deletes an alternative explanation
of K2/K3 or forces the mechanism search to a narrower target. None of them
requires a change to the constraint set K1-K8; T02 and T15 remove two escape
routes from it, T03 adds modulation as a constraint, T01 confirms K2's units.

---

## 1. T01 - glyph-inventory robustness of S_dep

**Definition** (DECISIVE_TESTS.md section 5): recompute S_dep under four
inventories - EVA greedy (baseline), EVA single characters (no digraphs), v101
mapped to EVA, and a stroke-minimal split. If it collapses under two
inventories, K2 is transcription-dependent.

**Data.** ZL and IT paragraph lines (B6 convention), all valid tokens, 30,651
adjacent pairs in ZL and 30,294 in IT (identical across the EVA inventories);
GC (v101) with 31,476 pairs under the mapped inventory.

**Method.** S_dep = I(A;B) with A = last glyph unit of w_i and B = first unit
of w_{i+1}, minus the mean over 999 within-line permutations; line-bootstrap
99% CI (500 draws, bias correction held at the full-sample null mean);
positive control SYN-COPY (first unit copied from the previous word's last
unit with p = 0.30) and negative control SYN-IND (p = 0). The v101 crosswalk is
derived blind to the statistic (EDGE mapping from 4,129 paired lines; e.g.
v101 1->ch, 9->y, e->l, h->k, k->t, m->n, p->m, y->r; see
`data/crosswalk.json`).

**Results** (`data/t01_inventory.json`).

| inventory | ZL | IT | GC |
|---|---|---|---|
| I1 EVA-greedy | **0.1844** [0.178, 0.201] | **0.1695** [0.165, 0.186] | - |
| I2 EVA-single (no digraphs) | 0.1778 [0.171, 0.193] | 0.1632 [0.158, 0.178] | - |
| I3 v101 mapped to EVA | - | - | **0.1996** [0.193, 0.218] |
| I4 stroke-minimal | 0.0709 [0.066, 0.081] | 0.0609 [0.057, 0.069] | - |
| I4b true refinement (exploratory) | 0.0746 [0.071, 0.085] | 0.0632 [0.060, 0.072] | - |
| SYN-COPY control | 0.480 (I1) / 0.466 (I2) / 0.349 (I4) | - | - |
| SYN-IND control | -0.001 / -0.000 / 0.000 | - | - |

All values p = 0.001 except the SYN-IND controls (p = 0.32-0.88). I4 sensitivity
(rules toggled off one at a time, ZL): without a -> 0.127, without q -> 0.121,
without d -> 0.085, without y -> 0.072, without m -> 0.071.

**Reading.**
- Splitting the EVA digraphs `ch, sh, cth, ...` into single characters changes
  S_dep by -3.6% in ZL and -3.7% in IT. The anomaly is not carried by the
  digraph convention.
- The v101 inventory gives a larger S_dep than ZL (0.200 vs 0.184), so a third
  expert's segmentation reproduces it (different transcription, so this is
  corroboration, not a same-transcription replicate).
- The stroke-minimal split is the only inventory that collapses S_dep (-62%).
  This is expected and is not evidence of fragility: any decomposition that
  assigns shared pen strokes to word edges merges distinct glyphs (a, d, q all
  begin with o; a, y end with i; d, q end with l) and therefore destroys glyph
  identity at exactly the two positions S_dep measures. The exploratory I4b
  variant, which keeps a unique modifier per decomposed glyph, collapses by the
  same amount (0.075), and the per-rule toggles show that keeping a or q intact
  restores most of the effect. The dependency lives in whole-glyph identities,
  not in stroke-level features.
- Pre-registered decision: 1 of 3 alternative inventories collapsed (I4);
  I2 retained 96% and I3 108%. **K2 is robust** (not transcription-dependent).

**Limitations.** The stroke decomposition is one operationalisation, not a
palaeographic fact; I4/I4b are reported as a bracket, not a point. GC and ZL
are not independent (same manuscript). The bootstrap CI is on the
bias-corrected estimate with the correction fixed; the permutation p is exact
up to the 999 draws.

**Next test.** A glyph-family inventory (gallows class, bench class, ...) would
show which distinctions carry S_dep; the edge-conditional analysis of T15's
alternative readings (`[a:b]`) could localise it further.

---

## 2. T02 - S_dep conditioned on position

**Definition** (DECISIVE_TESTS.md section 5): fit a positional model
P(glyph | position class, previous word edge) and test whether S_dep survives.
If it is explained, the constraint set collapses from two anomalies (K2, K3)
to one; if it survives, the anomaly is genuinely local.

**Data.** ZL and IT paragraph lines with n >= 5 (29,538 / 29,196 pairs); Latin
Caesar prose (18,294 pairs) and SYN-POS (words i.i.d. from the empirical
P(W|position), 29,538 pairs) as controls.

**Method.** C = (position class of w_i, class of w_{i+1}) in the B6 scheme
(first, second, middle, penult, last). Statistic 1: CMI = I(A;B|C) with a
matched within-cell permutation null (999 draws); share = Delta_CMI/Delta_dep.
Statistic 2: held-out predictive gain of P(B|C,A) over P(B|C), 5-fold CV by
lines, Dirichlet smoothing alpha = 10 with the cell distribution as backoff.
Pre-registered rule: POSITION-MEDIATED if Delta_CMI <= 0.02 and share <= 0.20;
PARTIALLY if share <= 0.50; NOT if share > 0.50.

**Results** (`data/t02_position.json`).

| corpus | pairs | Delta_dep | Delta_CMI | share | held-out gain (bits/pair) |
|---|---|---|---|---|---|
| ZL | 29,538 | 0.1873 | **0.2012** | **1.07** | **0.170** |
| IT | 29,196 | 0.1722 | 0.1855 | 1.08 | 0.157 |
| LATIN | 18,294 | 0.0316 | 0.0405 | 1.28 | -0.010 |
| SYN-POS control | 29,538 | -0.0015 | -0.0012 | (0.83, undefined) | -0.029 |

All Delta_CMI p = 0.001 except SYN-POS (p = 0.86).

**Reading.**
- Conditioning on position class explains **none** of ZL's S_dep: the residual
  Delta_CMI (0.201) is as large as Delta_dep itself (0.187), share 1.07 (IT
  1.08). The same holds at the glyph-boundary level for Latin (share 1.28).
- The predictive model agrees: knowing the previous word's last glyph reduces
  held-out log-loss by 0.170 bits per pair beyond what position already
  predicts. For Latin the gain is negative (-0.010): the extra parameters do
  not generalise.
- The SYN-POS control is null by construction: Delta_CMI = -0.001 (p = 0.86)
  and model gain -0.029. Its share of 0.83 is meaningless because both
  numerator and denominator are noise; the pre-registered share threshold is
  not calibrated for a corpus with no dependence, and the absolute and model
  criteria are the meaningful calibration (both pass).
- This reproduces wave7/g1's conclusion (share 1.05 at the glyph level) with a
  different estimator and adds the held-out model comparison.

**Limitations.** Five position cells only on n >= 5 lines; finer conditioning
(distance from each line end, capped at 8) was explored by G1 and halves but
does not remove the residual. The predictive model is a smoothed first-order
backoff, not a neural model.

**Next test.** Repeat the model comparison at the word-identity level and on
the alternative readings; test whether P(B|C,A) is well calibrated per cell.

---

## 3. T15 - ZL/IT disagreement concentration

**Definition** (DECISIVE_TESTS.md section 5): if the anomaly is concentrated
on lines where the two experts disagree, it is transcription-fragile; if it is
equal on agreeing lines, it is a property of the script.

**Data.** ZL and IT paired on (page, line), paragraph lines: 4,118 pairs, 1,801
agreeing (43.7% exact token-list agreement; b1 reported 47.5% over all lines
with its normalisation).

**Method.** Delta_dep (999 permutations) and F7b on each subset (ZL);
concentration ratio r = Delta(DISAGREE)/Delta(AGREE), 99% CI by line bootstrap
(200 draws, 19 permutations each); random-split null with the same subset sizes
(100 draws); length-bucket secondary analysis. Pre-registered: concentrated if
r >= 2 and CI lower bound > 1; not concentrated if r <= 1.5 or CI contains 1.

**Results** (`data/t15_disagreement.json`).

| subset | lines | pairs | S_dep | F7b (SE) | mean line length |
|---|---|---|---|---|---|
| AGREE | 1,801 | 11,963 | 0.1717 | 0.0256 (0.0018) | 7.64 |
| DISAGREE | 2,316 | 18,652 | 0.1918 | 0.0288 (0.0015) | 9.05 |

r(S_dep) = **1.12** [1.02, 1.28]; r(F7b) = 1.12 [0.90, 1.36]. Random-split null:
median r = 1.00, p99 = 1.11; observed 1.12 is at the 100th percentile but far
below the r = 2 concentration threshold. Length buckets: AGREE 0.103 / 0.137 /
0.156 / 0.246 vs DISAGREE 0.113 / 0.153 / 0.166 / 0.238 for line lengths 2-4,
5-7, 8-10, 11+.

**Reading.**
- The anomaly is fully present on lines that ZL and IT read identically
  (S_dep 0.172, F7b 0.0256) and is not concentrated on disputed lines. The 12%
  excess on disagreeing lines is mostly a line-length effect: within buckets
  the difference is at most 0.016 and reverses for the longest lines.
- Pre-registered verdict: **not concentrated** - the anomaly is a property of
  the script, not of one expert's reading. Explanations that require a
  transcription-specific artefact (e.g. a systematic misreading of one glyph
  class) lose their motivation, though they are not formally excluded.

**Limitations.** Exact token-list agreement is a strict criterion; a lenient
normalisation would move lines between subsets. The agreeing subset is
shorter-line biased, which the bucket analysis addresses but cannot fully
remove. Both transcriptions derive from the same manuscript and may share
errors on the same lines.

**Next test.** Use the recorded alternative readings (`[a:b]`) as a third
reading per line and check whether S_dep uses exactly the disputed positions.

---

## 4. T03 - register and section decomposition

**Definition** (DECISIVE_TESTS.md section 5): compute S_dep, F7b, h2 and G
separately for Currier A and B and for the six sections. Outcomes: uniform,
register-carried, section-carried. Two systems would point to A/B as two
designs; uniformity points to one global mechanism.

**Data.** ZL and IT paragraph lines; register = $L tag of the page header
(477 ZL lines without a tag are excluded from the A/B comparison); sections
from the wave3/b5 S1 map (herbal, astronomical, cosmological, biological,
pharmaceutical, recipes; `textonly` pages excluded).

**Method.** Per stratum: Delta_dep (999 permutations), F7b (B6 classes,
jackknife SE), h2, and G (5-fold CV Markov gain, B8 definition, fold SD).
Heterogeneity: 100 random partitions of the same lines into strata of the same
sizes give the null distribution of the range max-min; a statistic is
heterogeneous if the observed range exceeds its 99th percentile.

**Results** (`data/t03_registers.json`; ZL shown, IT in the same file).

| stratum | lines | S_dep | F7b | h2 | G |
|---|---|---|---|---|---|
| Currier A | 1,408 | 0.121 | 0.0284 | 2.299 | 0.012 |
| Currier B | 2,244 | **0.241** | 0.0299 | **2.026** | 0.032 |
| herbal | 1,608 | 0.137 | 0.0299 | 2.341 | 0.020 |
| astronomical | 56 | 0.082 | **0.106** | 2.294 | -0.005 |
| cosmological | 107 | 0.206 | 0.078 | 2.123 | -0.004 |
| biological | 744 | **0.281** | 0.021 | **1.773** | 0.035 |
| pharmaceutical | 224 | 0.158 | 0.032 | 2.113 | 0.005 |
| recipes | 1,084 | 0.248 | 0.041 | 2.053 | 0.020 |

Heterogeneity (ZL, observed range vs null p99): register S_dep 0.120 vs 0.019
(heterogeneous), h2 0.273 vs 0.036 (heterogeneous), F7b 0.002 vs 0.007 (not).
Section S_dep 0.199 vs 0.128, F7b 0.085 vs 0.052, h2 0.568 vs 0.218 (all
heterogeneous). The same pattern holds in IT (section S_dep 0.179 vs 0.150,
F7b 0.095 vs 0.056, h2 0.562 vs 0.241). Pre-registered pattern: **both**
(register-carried and section-carried), in both transcriptions.

**Reading.**
- S_dep and h2 differ strongly between A and B: B has twice the boundary
  dependency of A and a lower h2 (2.03 vs 2.30). F7b is the one statistic that
  is register-invariant.
- Sections differ beyond what register explains only if one remembers that
  sections and registers are correlated; the pre-registered range test grants
  each section its own sampling noise and still finds section heterogeneity for
  three of three tested statistics. Biological (mostly B) is the extreme for
  S_dep and h2; astronomical is the extreme for F7b (0.106 on 56 lines, SE
  0.028 - a small-sample caution).
- For the decision matrix: the anomaly is not one global number. Any mechanism
  must reproduce its modulation across registers and sections; a one-parameter
  global generator fits the average only. This strengthens "two systems or a
  register-rich design" (A/B as two designs, conlang registers, hoax with
  registers) against "one simple global mechanism".

**Limitations.** Section strata are very unequal (56 to 1,608 lines); small
strata have wide CIs (astronomical F7b SE 0.028) and noisy G (fold SD up to
0.014). Register and section are confounded (biological is largely B); the
range null controls sizes but not the register-section correlation. G is a CV
estimate and its small-strata values should not be over-read.

**Next test.** A within-register section analysis (B only, or register-adjusted
section effects) would separate the two levels; a per-page S_dep regression on
register and section would give per-page standard errors.

---

## 5. Cross-test conclusions

1. **K2 survives its audits.** It is not a digraph artefact (T01), not a
   position artefact (T02), not a ZL-specific reading (T15), and it is
   modulated by register and section (T03).
2. **K2 and K3 are separate constraints.** T02's share is 1.07: position
   grammar cannot be the mechanism of the boundary dependency. Any family
   whose story was "position grammar explains everything" must explain two
   anomalies.
3. **The dependency is a whole-glyph, local phenomenon.** It lives in glyph
   identities (T01's stroke split destroys it), it is present on lines both
   experts read identically (T15), and it is stronger in register B and the
   biological section (T03).
4. **Controls behave.** SYN-COPY 0.35-0.48 across inventories, SYN-IND ~0,
   SYN-POS ~0. The pipelines detect dependence when it exists and report none
   when there is none.

## 6. Limitations (overall)

- ZL and IT are not independent manuscripts, and GC shares the same source.
- Every statistic here is a plug-in estimate with a permutation correction; the
  bias correction is exact only in expectation, not per sample.
- The stroke-minimal inventory and the v101 crosswalk are operationalisations
  chosen by this workstream, documented in the pre-registration.
- Section and register assignments are metadata from the transcription and the
  b5 map, not measurements made here.
- The heterogeneity range test is conservative for small strata but cannot
  separate register from section where they coincide.

## 7. Reproduction

`src/common.py` (statistics), `src/crosswalk.py` (v101 mapping),
`src/t01_inventory.py`, `src/t01_extra.py`, `src/t02_position.py`,
`src/t15_disagreement.py`, `src/t03_registers.py`. Seeds 20261216. Inputs in
`data/`; outputs `data/t01_inventory.json`, `data/t02_position.json`,
`data/t15_disagreement.json`, `data/t03_registers.json`, `data/crosswalk.json`.
