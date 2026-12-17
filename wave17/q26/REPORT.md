# Q26 - Attributing a concept to a row: verifying recurrence where the same thing is designated

Workstream Q26, wave 17, Voynich assault, 2026-12-17.
Folder: `wave17/q26/`. Status: **not closed - Q26 remains open** (the data
cannot decide it; the missing items are listed in §7).
No word of the manuscript is assigned a meaning anywhere in this work.

## Résumé (français)

Q26 demande comment, avant d'attribuer un concept à une rangée de la table du
générateur « avec perte », vérifier la reprise de cette rangée là où la même
chose est désignée. Nous reconstruisons exactement la loi GenB à partir des
fichiers publics (879 rangées, 51 068 formes ; tous les scalaires publiés
reproduits). Deux tirages indépendants partagent une rangée dans 1,23 % des cas
(1,04 % pour une rangée exactement identique), soit ≈ 96 rangées effectives :
la reprise est donc un test très discriminant, mais chaque couple « même
chose » doit être certifié indépendamment. Sur les 19 couples légende-dessin
publiés par l'étude 137, 17 étiquettes sont hors du modèle ; les 2 restantes
n'ont aucune reprise sur la page désignée, et les intersections trouvées sur
d'autres pages sont exactement celles attendues au hasard (1 observée, 1,0
attendue). Le lot ne peut donc pas trancher : il manque des couples d'identité
certifiée dont les deux formes appartiennent au modèle. Deux à trois couples
partageant leur rangée suffiraient (p ≈ 10⁻⁴).

## 1. The question and its source

Q26 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (Après l'étude 137):

> S137: attributing a concept to a row would require verifying its recurrence
> where the same thing is designated.

Study 137 (`research/2026-12-15-concept-et-rangee/RAPPORT.md`) follows study
136's remark: a table can leave several candidate rows for one form, so
attributing a concept to a row would require checking its recurrence where the
same thing is designated. The lossy-generator hypothesis (Showerhead,
`dapmeupfam/voynich-lossy-generator`) proposes a physical lookup table: the
scribe picks a row (an address) for an idea and varies the middle slots when
writing it. Under that hypothesis a concept `C` that occurs at two places must
produce two written forms that both come from the same row.

Our relevant wave is `wave4/b4-label-registers` (register overlap and label
repetition measured; no concept assignment). Waves `wave1/b2-zodiac` and
`wave3/b3-labels` provide the token-level label context.

## 2. Data (read-only)

- `tmp/voynich-2026-12-16/IT2a-n.txt` - Takahashi EVA-T transcription, the one
  on which the row model was built. `ZL3b-n.txt` only for descriptive checks
  (the row model is not defined on EVA-).
- Published upstream files (downloaded into `data/`):
  `row_clusters.json` (879 row signatures, token counts, pages),
  `slot4_decomposition.json` (middle-slot distributions),
  `parse_ivtff.py` (parser).
- Published study-137 files: `resultats_inverse.json` (row-law summary),
  `resultats_paires.csv` (19 label-target pairs in 4 editions), plus
  `METHODS.md`, `PROTOCOLE.md`, `CALIBRATION.md`, `selection.csv`.

## 3. Method (full design in PRE-REGISTRATION.md, written before any statistic)

The row law is rebuilt exactly as in study 136's `table136.py`: a word is a
7-slot sequence a b c x y z d; the outer row is (a,b,c,d); x, y, z come from the
three middle distributions; a path has weight n(row)·i(x)·j(y)·k(z);
`J(w,r)` sums the path weights of surface `w` from row `r`; `p_r` is the row
marginal; `q_w(r) = J(w,r)/J(w,·)` is the row posterior of form `w`.

- **A1 (control)** - the reconstruction is valid only if it reproduces the
  published scalars of `inverse.json` to 1e-9.
- **A2** - row-collision baseline `c = Σ p_r²` and exact word-pair share
  probability (inclusion-exclusion over each form's row set).
- **A3** - recurrence criterion on the 19 published pairs: for a label `w`
  and a page with words `u_i`, `P0 = Π_i (1 - <q_w, q_{u_i}>)`; statistic
  `M` = number of labels with a shared row on the nominated page.
- **A4** - off-target intersections on competitor pages (same quire × Currier
  block), Poisson-binomial interval.
- **A5** - power statement: how many verified pairs `k` would be needed.
- Controls: C1 calibration (100,000 independent draw pairs), C2 positive
  control (1,000 same-row pairs), C3 reproduction of the published `row_n`
  column, C4 Monte-Carlo check of the A3 formula.

## 4. Results

### A1 - Law reconstruction (control)

All pre-registered scalars are reproduced **exactly** (relative error 0):
879 rows, 29,973 row occurrences, 51,068 forms, 49,398 / 1,668 / 2 forms with
1 / 2 / 3 rows, total weight 7.63234896456024e17, best-row recovery
0.9823406295322309, single-row mass 0.8045272022806598, row entropy
7.541993706178548 bits, mutual information 7.480150907410385 bits. The
published `prior_rate` 0.030327294565108597 is also reproduced, but it is the
**largest row marginal**, not a collision rate.

### A2 - Row-collision baseline

| quantity | value |
|---|---|
| row collision c = Σ p_r² (two draws from the same row) | **0.010381** |
| effective rows 1/c | **96.3** |
| word-pair share probability (≥ 1 common row) | **0.012329** |
| max row marginal (published `prior_rate`) | 0.030327 |

The row posterior is nearly deterministic given a form (98.2% best-row
recovery, 0.062 bits remaining), but the row→form map is diffuse: about 96
effective rows, and two independent words share a row only ~1.2% of the time.
A shared row between two occurrences is therefore a specific event, and one
pre-certified pair sharing a row would give a one-sided p = c = 0.010 (two
pairs: 1.1e-4).

### A3 - Recurrence on the 19 published label-target pairs (IT edition)

- 17 of the 19 labels are **outside** the row model (no row at all).
- The 2 in-model labels are `okam` (row `o||k|m`) and `opchor` (row `o||p|r`).
- For both, **no word on the nominated target page contains the label's row**
  (expected λ = 0 for each), so `P(M ≥ 1 | null) = 0` and the observed
  `M = 0` has a likelihood ratio of 1: it is equally predicted if the pairs
  are true or false. The statistic is degenerate - the row simply never occurs
  on those pages.
- The pre-registered decision rule, applied mechanically, returns
  "informative negative" because it used `P(M ≥ 1 | null) ≤ 0.05`. That rule is
  mis-oriented for this configuration: when `P(M ≥ 1) = 0` the observation
  `M = 0` is forced under both hypotheses and is **not** evidence. The
  conservative and correct reading, adopted here and stated as a post-hoc
  correction of the rule's interpretation (not as a new test), is
  **uninformative**.
- The ZL edition gives the same descriptive picture: the same 2 in-model
  labels, 0 nominated-page matches, the same 2 competitor pages.

### A4 - Off-target intersections (descriptive)

For the 2 in-model labels over their competitor pages: expected number of
labels with at least one intersection = **1.0**; observed = **1** (`opchor`
on f51r and f96v); central 95% interval [0, 2]. The intersections are exactly
what chance predicts - and they are forced: `opchor`'s row occurs on those
pages, so `P(any hit) = 1` for it. They are not evidence of a concept link;
they are the multiple-candidate problem named by study 136.

### A5 - What would be needed (design statement)

With c = 0.0104: one pre-certified pair sharing a row gives p = 0.010; two give
p = 1.1e-4; the number of verified pairs for 80% power (half of them true) is
**2**. The recurrence criterion is thus statistically achievable with a
handful of certified pairs - it is not an impossible test.

### Controls

| control | result |
|---|---|
| C1 calibration (100,000 independent pairs) | share rate 0.01208 vs exact 0.01233: z = -0.71, **pass**; vs c = 0.01038: z = 5.30, fail - explained by multi-row forms (c ignores them) |
| C2 positive control (1,000 same-row pairs) | 0 failures, **pass** |
| C3 published `row_n` column | reproduced (2 labels with 1 row, signatures identical; 17 with 0), **pass** |
| C4 Monte-Carlo vs analytic P0 | 1.0 vs 1.0 for both labels, agrees |

## 5. What our waves add

- `wave4/b4-label-registers`: label vocabularies of different registers are
  nearly disjoint (primary overlap p = 0.0001 ZL / 0.0092 IT) and within-
  register repetition is driven by single-character tokens. There is no
  cross-register label vocabulary that a concept could recur through.
- `wave1/b2-zodiac`: no excess token recurrence across zodiac diagrams
  (upper-tail p ≈ 0.99) and no clock-position consistency (p = 0.70).
- `wave3/b3-labels`: repeated labels are not more common than token-frequency
  chance.

All three work at the token level, not at the row level; they are consistent
with A3-A4 but do not replace them.

## 6. Interpretation

The row model is identifiable in one direction only: a form almost always
names one row (98.2%), but a row spreads over dozens of forms (≈ 96 effective
rows). Hence "verify recurrence where the same thing is designated" is a
sharp criterion (a shared row is a ~1% event), but it needs *certified*
designations of the same thing, and those are the missing ingredient. The one
published batch of same-plant candidates cannot supply them: 17 of 19 labels
are not even forms of the model, and the 2 that are have no row occurrence on
their designated pages.

## 7. What is exactly missing

1. **Certified same-designation pairs.** The 19 links are proposed visual
   similarities: 6 "sure" attachments, 11 weak, 2 unscored; only one pair has
   a sure attachment and agreement of two AI readers (`PROTOCOLE.md`). None is
   a verified identity. Independent botanical or historical identification of
   "the same thing" is needed.
2. **Forms inside the model.** 17/19 labels (and many notice words) are not
   generated by the row table at all. Pairs with both written forms in the
   model are required.
3. **A row model independent of the tested pages.** The upstream algorithm was
   fitted on IT, including the compared pages (`PROTOCOLE.md`); an
   out-of-sample table is needed before any attribution.
4. **Enough certified pairs.** Given c = 0.0104, 2-3 pairs sharing rows would
   already be decisive (2 pairs: p = 1.1e-4; 3 pairs: p = 1.1e-6); currently 0
   pairs share a row on their designated page.

If items 1-3 were supplied for a few pairs, Q26's criterion could be applied
and the question closed either way. With the present data it cannot.

## 8. Limitations

No semantic claim is made anywhere. The row model is the upstream author's
hypothesis, fitted on IT; the visual links are not certified; the M statistic
assumed independent rows of independent words (checked in C4 only where the
row is present); the 4 editions are not independent (same 19 pairs). The
pre-registered A3 decision rule is reported with its outcome but its
"informative negative" reading is rejected as invalid in §A3; that correction
is stated openly rather than silently applied.

## 9. Files

- `PRE-REGISTRATION.md` - design, statistics, thresholds, decision rules.
- `src/q26_lib.py` - law reconstruction (rows + middle distributions).
- `src/run_q26.py` - controls A1-C4 and statistics A2-A5.
- `data/q26_results.json` - every number quoted above.
- `data/run_output.txt` - run log.
- `data/row_clusters.json`, `data/upstream/slot4_decomposition.json`,
  `data/upstream/parse_ivtff.py` - published upstream inputs.
- `data/resultats_inverse.json`, `data/resultats_paires.csv`,
  `data/resultats_selection.csv`, `data/METHODS.md`, `data/PROTOCOLE.md`,
  `data/CALIBRATION.md` - published study-137 inputs.
- `data/visuel_INVENTAIRE.json` - published repeated-plant inventory.
