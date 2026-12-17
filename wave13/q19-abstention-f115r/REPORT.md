# Q19 - Abstention on f115r and the two Davis sign expansions

Workstream Q19, wave 13, Voynich assault, 2026-12-16. Folder
`wave13/q19-abstention-f115r/`. Pre-registration: `PRE-REGISTRATION.md`,
written before any confirmatory statistic was computed. No word is assigned a
meaning anywhere in this work.

## Résumé (français)

La question Q19 (dépôt `alxbouchard/voynich-research`, `docs/PISTES.md` après
l'étude 144) demande de respecter l'abstention sur f115r et de tester les deux
expansions de signes proposées par L. F. Davis (`f = te`, `p = ke`) par une
prédiction hors de leur voisinage immédiat. Sur f115r, je vérifie d'abord les
faits: 45 lignes P0 dans ZL et IT, 13 débuts de paragraphe, marques de main
`H=2` à la ligne 1 et `H=3` à la ligne 13 dans les deux éditions - marques
éditoriales qui répètent l'attribution de Davis, et non un contrôle indépendant.
Un test de changement de régime purement textuel donne p = 0,059 (ZL) et 0,078
(IT) à la limite 12, p = 0,023 et 0,027 à la limite 18, le maximum étant à la
limite 25 (p = 0,006 / 0,013): toutes ces limites coïncident avec des débuts de
paragraphe, et les contrôles positifs par épissure sont fortement détectés
(p = 0,0005). Le texte ne départage donc rien et l'abstention reste respectée.
Pour les expansions, je pré-enregistre une prédiction d'ordre 3: après avoir
conditionné sur le voisin immédiat `c1`, le caractère suivant `c2` doit être
mieux prédit par le contexte se terminant par `e` (si `f = te`) que par le
contexte `t`. Sur ZL, Δ_f = −0,647 [−0,738 ; −0,552] et Δ_p = −0,635
[−0,688 ; −0,577] (IC 97,5 %, bootstrap par pages), contre Δ_te = +0,447 et
Δ_ke = +0,459 pour les contrôles positifs naturels; IT reproduit (Δ_f = −0,653,
Δ_p = −0,691). La puissance calibrée vaut 1,0, un monde synthétique où `te`
devient réellement `f` retrouve l'effet (+0,437 contre +0,414), et les contrôles
par permutation du voisin immédiat sont extrêmes (p = 1/1001). Le test
pré-enregistré ne soutient donc pas les expansions de Davis; il exclut un effet
de moitié celui de `te`. Limites: le modèle trigramme ne teste que la position
`c2`, ZL et IT sont deux éditions du même manuscrit, et le test ne dit rien
d'autres expansions possibles. Prochain test: étendre la prédiction à la fin de
mot et à la position dans la ligne, avec un modèle à contexte plus long.

## Question and source

Q19 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (after study 144):

> S144: respect the abstention on f115r; the two Davis sign expansions require a
> prediction outside their immediate neighbourhood.

Source material fetched from the Codex repository and elsewhere (copies in
`data/`):

- `research/2026-12-15-main-et-encre/RAPPORT.md`, `METHODS.md`, `PROTOCOLE.md`
  (study 144, hand and ink on f115r).
- `research/2026-12-15-lettres-abregees/RAPPORT.md` (study 145). It tested the
  Davis expansions on a Latin abbreviation corpus; the historical control gave
  only 13 new spellings against 30 required per mark, so the ranking on
  Voynich words was **not executed** and the hypothesis stayed open.
- L. F. Davis, *Voynich Paleography*, CEUR-WS Vol-3313, keynote2 (2022),
  sections 5.1-5.2 (PDF SHA-256 `cd56145b65b802b2503151957cd9e1ecf0846e992212b6ce6210e0a84f6bc14a`).
  The claim tested here is hers: `f` abbreviates `te`, `p` abbreviates `ke`.

## Data

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA) - primary.
- `tmp/voynich-2026-12-16/IT2a-n.txt` (IT, EVA-T) - replication.
- GC2a excluded: v101 alphabet, not EVA-comparable.
- Prose lines only (`P0`). Tags removed, `{...}` and `[...]` alternatives
  removed, `,` treated as a word separator, words kept if `^[a-z]+$`.
  ZL: 33 052 words on 203 pages; IT: 32 617 words on 203 pages.

ZL and IT are two editions of the same manuscript, not independent witnesses.

## Part A - f115r: respecting the abstention

### Established facts (checked, descriptive)

- f115r has **45 P0 lines** in both ZL and IT, and **13 paragraph starts**
  (paragraphs of 2-6 lines).
- Both editions carry `<@H=2>` on line 1 and `<@H=3>` on line 13: a boundary
  after line 12. These tags are editorial and repeat Davis's attribution
  (lines 1-12 hand 2, 13+ hand 3); re-reading them is not an independent
  control.
- Timm's 2021 comment observes a darker colour in the **first 18 lines**. That
  is a colour impression, not a hand claim; conservation or photography can
  produce it.
- Study 144 measured, on the image, contrast medians (0-255 grey) of
  **131.2** for lines 1-12, **132.2** for 13-18 and **91.7** for 19-30. Its
  shape-based hand classifier **failed its pre-registered control**
  (42/62 and 42/62 with image pixels, 43/62 and 39/62 with map pixels, against
  44/62 required at each position). It therefore abstained on naming the hand
  of lines 13-18. It also showed that the same 155 of 273 box centres lie
  before the limit under a sudden and under a horizontal profile, so that
  split alone cannot decide.

### Pre-registered text-only check

Per-line EVA unit counts (`ch`, `sh` one unit each), multinomial
log-likelihood ratio of a two-segment model against one segment at boundary b,
2000 permutations of line order, candidate boundaries b = 12 and b = 18 fixed
in advance (`PRE-REGISTRATION.md`, Part A).

### Results (`data/f115r.json`)

| test | boundary | LLR | p | max LLR (b) | p(max) |
|---|---:|---:|---:|---:|---:|
| ZL f115r | 12 | 17.73 | 0.059 | 31.79 (b=25) | 0.006 |
| ZL f115r | 18 | 20.87 | 0.023 | 31.79 (b=25) | 0.006 |
| IT f115r | 12 | 16.83 | 0.078 | 29.10 (b=25) | 0.013 |
| IT f115r | 18 | 20.32 | 0.027 | 29.10 (b=25) | 0.013 |
| control: 12 lines f115r + 12 lines of Currier-A f1r | 12 | 122.96 | 0.0005 | - | - |
| control: 12 lines f115r + 12 lines of Currier-B f31r | 12 | 29.19 | 0.0005 | - | - |

Reading. The boundary at 12 is **not** significant at 0.05; the boundary at 18
is nominally significant, but the strongest text change of the page is at
boundary 25, not 12 or 18. All three boundaries (13, 19 and 26 start
paragraphs) coincide with paragraph starts, so a change of paragraph or topic
explains them as well as a change of hand. The splice controls show that the
test does detect strong text changes; they do not show that it can detect a
subtle hand change of the same language and section.

### Conclusion for the abstention

Per the pre-registered rule (p(12) > 0.05, p(18) < 0.05), the result is a
**weak, confounded indication at boundary 18**, never a hand attribution. No
text-only or image-based evidence read here overrules study 144's abstention:
the hand of lines 13-18 remains undetermined.

### Image data that would be needed to redo the image part

- The Yale IIIF full-resolution JPEG of f115r (oid 1006274), or the seven
  photographic crops listed in `data/codex144-PHOTOS.md`.
- The pinned Ryan Allen glyph-map archive (22 November 2026, SHA-256
  `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`) for letter
  rectangles.
- The per-rectangle photometry and the `PENDIGITS` shape-classifier training
  material of study 144 (`density144.py`, `pages144.py`), and a hand
  classifier that passes its pre-registered control.

## Part B - the two Davis expansions

### The claim

H_f: EVA `f` is an abbreviation of `te`. H_p: EVA `p` is an abbreviation of
`ke`. Davis's published support is local: allowed following sets, absence of
`fe`/`pe`, corollary trigram rules. Study 145 could not rank the expansions
because its Latin control failed. None of the local facts is used as the test.

### Method (pre-registered)

Prediction outside the immediate neighbourhood: in a word `u g c1 c2 s`, after
conditioning on the immediate neighbour `c1`, `c2` should be predicted by the
context ending in `e` (the last sign of the expansion) rather than by the bare
gallows context:

`Δ_g = mean over occurrences of [ log P(c2 | e, c1) - log P(c2 | x, c1) ]`,
with x = t for f and x = k for p.

- Interpolated character trigram, Witten-Bell smoothing, word boundaries
  `^`/`$`, no tuned parameter.
- Two folds by page; every evaluated occurrence is on a held-out page; models
  trained on words containing neither `f` nor `p` (nor the synthetic markers).
- Uncertainty: page-level bootstrap, 2000 resamples; 97.5% intervals for the two
  primary tests (Bonferroni over two hypotheses), 95% for the controls.
- Positive controls `Δ_te`, `Δ_ke`; negative controls `Δ_t`, `Δ_k`; null
  references `c d o a h l r s y q`; permutation of `c1` within glyph; synthetic
  Davis world with 50% of `te` replaced by `f` and `ke` by `p`.

### Results (`data/expansions.json`)

ZL, primary (mean per occurrence, page bootstrap):

| statistic | x | mean | 97.5% CI | n | pages |
|---|---|---:|---:|---:|---:|
| Δ_f | t | **-0.6469** | [-0.7384, -0.5515] | 353 | 138 |
| Δ_p | k | **-0.6345** | [-0.6877, -0.5771] | 1368 | 194 |
| Δ_t (negative control) | t | -0.5138 | [-0.5515, -0.4741] | 5201 | 203 |
| Δ_k (negative control) | k | -0.6763 | [-0.7264, -0.6174] | 8907 | 203 |
| Δ_te (positive control) | t | +0.4466 | [+0.3608, +0.5425] | 1211 | 141 |
| Δ_ke (positive control) | k | +0.4585 | [+0.4094, +0.5060] | 3172 | 174 |

IT replication: Δ_f = -0.6529 [-0.7496, -0.5541], n = 391; Δ_p = -0.6908
[-0.7436, -0.6386], n = 1412; Δ_te = +0.5020 [+0.4085, +0.5980];
Δ_ke = +0.5118 [+0.4496, +0.5724]; Δ_t = -0.5183; Δ_k = -0.6565.

The null references in ZL span -2.114 (`q`) to -0.121 (`s`); f and p sit
inside that single-sign range, while te and ke are the only positive values.
The estimated effect for f is close to the effect for t, and the one for p is
close to the one for k.

### Controls

- Positive controls pass: `Δ_te > 0` and `Δ_ke > 0`, intervals excluding 0.
- Synthetic Davis world passes: when `te` is really rewritten as `f`, the
  pipeline recovers Δ_f = +0.4371 [+0.3384, +0.5450] (n = 602), against
  Δ_te = +0.4142 on the remaining `te`; for p, +0.4618 [+0.3953, +0.5255]
  against Δ_ke = +0.4406.
- Power at the natural effect size: **1.0** for both f and p (1000 draws).
- Permutation of the immediate neighbour (1000 permutations): the observed
  value is lower than every permutation, p = 1/1001, null means +0.496 (f) and
  +0.405 (p) in ZL. The pairing between the glyph and its neighbour matters
  strongly.

### Decision (pre-registered)

- Support for H_f required Δ_f > 0, interval excluding 0, and
  Δ_f >= 0.5 Δ_te (+0.223): **not met**.
- No support at the pre-registered effect size: power >= 0.8 and upper bound
  < 0.5 Δ_te: **met** (-0.5515 < +0.2233), and likewise for p (-0.5771 <
  +0.2293).

Conclusion: the out-of-neighbourhood prediction of Davis's expansions is not
supported; the estimated effect is significantly in the opposite direction, and
a true effect half as large as the natural `te`/`ke` effect is excluded. This
constrains the claim `f = te`, `p = ke` as stated in EVA; it does not identify
what f or p are.

### Secondary observations (descriptive)

Immediate-neighbour distributions, ZL (this checks Davis's local claim in
frequency terms; it is not the test): after `f`, `c` 44.9%, `h` 15.8%,
`o` 14.4%, `a` 13.6%; after `te`, `e` 43.6%, `d` 28.3%, `o` 15.9%,
`y` 8.4%. After `p`, `c` 48.0%, `o` 15.4%, `h` 13.1%, `a` 11.1%; after
`ke`, `e` 56.5%, `d` 18.1%, `o` 13.3%, `y` 7.3%. The allowed sets overlap,
but the frequencies differ strongly: the claim that f/p are "contextually
essentially identical" to te/ke does not hold as a frequency statement.

Word-position profile, ZL: f is 27.4% word-initial and 4.1% word-final;
te 13.9% and 0.2%; p 36.6% and 2.0%; ke 11.2% and 0.03%.

## Limitations

- The trigram model tests exactly one position beyond the immediate neighbour
  (`c2`); under a Markov model the influence of an inserted `e` does not
  propagate further. A longer-context model could test more distant positions.
- The test distinguishes expansions ending in `e` (te, ke) from the bare
  gallows. It does not test `et`, a single `e`, or non-literal expansions.
- ZL and IT are two editions of the same document, not independent witnesses.
- Power is calibrated by resampling the natural `te`/`ke` effect; it assumes
  f occurrences would behave like te occurrences if the hypothesis were true.
- The synthetic world uses a 50% replacement, a simplification of any real
  abbreviation convention.
- Character-level EVA parsing: `ch` and `sh` are two characters, which affects
  contexts symmetrically for both hypotheses.
- Part A's change-point test is text-only; it cannot see ink, colour or shape.

## Next test

- Extend the out-of-neighbourhood prediction to word-final position and to
  line position, with an order-5 interpolated model, on ZL and IT, and
  pre-register the same decision rule.
- For f115r: repeat the image measurement with the Yale scans and a hand
  classifier that passes its control before any attribution, keeping the
  abstention until then.

## Deviations from the pre-registration

- The B-page splice control was taken from f31r (first eligible Currier-B page
  with 12 P0 lines) instead of a page of the same section as f115r; the choice
  was made programmatically, not by looking at results.
- The location of the maximum LLR (`b_max`) was added to the output; it does
  not enter any decision rule.
- No other deviation: exclusions, thresholds, bootstrap levels and decision
  rules are as pre-registered.

## Files

- `PRE-REGISTRATION.md` - design, thresholds, decision rules.
- `src/lib_q19.py` - parsing, Witten-Bell trigram, Δ statistic, bootstrap,
  permutation, synthesis.
- `src/test_lib.py` - unit checks on toy data (known expansion recovered,
  negative control negative).
- `src/run_expansions.py` - Part B (`data/expansions.json`).
- `src/run_f115r.py` - Part A (`data/f115r.json`).
- `src/explore_counts.py`, `src/explore_context.py`, `src/explore_alphabet.py` -
  disclosed exploratory counts (no endpoint).
- `data/codex144-*`, `data/codex145-RAPPORT.md`, `data/davis-2022-keynote.txt` -
  fetched source material.
