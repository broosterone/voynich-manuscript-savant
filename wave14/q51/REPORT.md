# Q51 - Spaces: junction-test sensitivity and complete series vs post-hoc stops

**Wave 14, Q51 · 2026-12-16 · Brooster One (SubQ Savant 1.4) · Voynich assault**

## Résumé (français)

**Question.** Le test de jonction manque-t-il de sensibilité, et l'inventaire des tiges multiples
distingue-t-il vraiment les séries complètes des rapprochements qui exigent un arrêt choisi
après coup ?
**Source.** docs/PISTES.md (bulle « Espaces »), via TRAVERSEE_RESULTAT.md, MULTIPLES.md et
LIMITE_JONCTION.md du dépôt alxbouchard/voynich-research (étude du 2026-12-12).
**Données.** ZL3b-n.txt et IT2a-n.txt, dont les empreintes SHA-256 correspondent exactement à
celles figées par le projet Codex.
**Méthode.** Réimplémentation fidèle de successor.py, labels.py, multiple.py et across.py, avec
pré-enregistrement et contrôles.
**Résultats.** Les 20 vérifications de l'inventaire passent (29 triplets et 8 quadruplets lisibles,
19 séries complètes, 2 713 et 1 779 témoins ordinaires, aucune série complète attestée, et
exactement les deux fenêtres partielles f26r.8 « sokol » (1 bifeuillet) et f36r.5 « sor » (9)).
L'étalonnage de la jonction redonne exactement 0/500 évaluable à taux nul, 16/500 à 10 % et
441/500 à 50 % d'injection (15 197/114 000 injections attestées à 100 %).
**Limites.** Travail purement textuel, sans inspection d'images.
**Prochain test.** Un dispositif visant ≥80 % de puissance pour un taux de coupure de 10 %.

## 1. Question and source

Q51 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`:

> Spaces: the junction test lacks sensitivity; the inventory of multiple stems must
> separate complete series from post-hoc chosen stops.

Origin: `docs/PISTES.md`, bullet **Espaces** (2026-12-12), pointing to
`research/2026-12-12-unites-de-lecture/images/TRAVERSEE_RESULTAT.md` (junction test),
`.../images/MULTIPLES.md` (multiple stems) and `.../images/LIMITE_JONCTION.md`
(calibration). The full study `research/2026-12-12-unites-de-lecture/RAPPORT.md` states the
same open point: "Une nouvelle comparaison devrait d'abord démontrer qu'elle peut les
détecter à faible fréquence."

Two distinct issues are bundled:
1. **Sensitivity.** Does the drawing-junction test have enough power to detect a low rate of
   genuinely split words? If not, a negative result says nothing.
2. **Post-hoc stops.** When several consecutive `<->` breaks occur, a readable "word" can be
   obtained by choosing where to stop reading. Such a join is not a complete series and must
   not be counted like one.

## 2. Data

| File | SHA-256 | Matches Codex frozen hash |
|---|---|---|
| tmp/voynich-2026-12-16/ZL3b-n.txt | bf5b6d4a...beccafc | yes |
| tmp/voynich-2026-12-16/IT2a-n.txt | 7f27a8b0...536fb5 | yes |

`GC2a-n.txt` is in the v101 alphabet, not EVA; it is not pooled with ZL/IT (see Limitations).

## 3. Method

`src/ivtff_lite.py` reimplements the IVTFF conventions used by the Codex
(`labels.py` parse/marker, `successor.py` strict tokenisation).
`src/multiples_replication.py` reimplements `multiple.py` (`prose`, `runs`, `span`,
`spaces`, `gap_windows`, `compare`, `s_rows`, `individual_controls`, `traces`) and evaluates
every assertion the Codex authors put in their own `validate()` plus the numbers stated in
MULTIPLES.md.
`src/junction_calibration.py` reimplements `across.py` (`pairs`, `strata`, `tail`,
`evaluate`, `calibrate`) with the same 500 replicates, seed 4821189 and injection rates.

`PRE-REGISTRATION.md` (written before any run) fixes the checks and thresholds. The
public numbers were already known and are the replication target; nothing was tuned after
seeing the local results.

## 4. Results

### 4.1 Multiple-stems inventory - exact replication (20/20 checks)

Corpus: 2,334 concordant P0 lines, of which 1,048 herbarium (H) lines.
External lexicon (groups outside all H bifolia): 2,556 types attested at least once,
**792 types on at least two bifolia**, longest such type **9 signs**.

| Quantity | Reproduced | Source |
|---|---:|---:|
| Readable gap windows: triplets / quadruplets | 29 / 8 | 29 / 8 |
| Complete series (whole run, no adjoining break): triplets / quadruplets | 11 / 8 | 11 / 8 |
| Ordinary-space controls: triplets / quadruplets | 2,713 / 1,779 | 2,713 / 1,779 |
| Attested gap windows (>=1 outside bifolium) | 2 | 2 |
| ... f26r.8 `sokol` / f36r.5 `sor` (bifolia) | 1 / 9 | 1 / 9 |
| Attested at >=2 bifolia | 1 (`sor`) | - |
| Ordinary windows with external attestation | 0 | 0 |
| Matched comparison (sheet rule, all): n=3 / n=4 | 3 vs 6 / 0 vs 0 | 3 vs 6 / 0 vs 0 |
| Standalone `s` before break: H / outside H | 14 / f88r.26, f99v.10 | 14 / same |
| Local overlaps sdydy / rorol / olr | 0 / 1 / 2 bifolia | 0 / 1 / 2 |

All 20 pre-registered checks pass (`data/inventory.json`, `all_pass: true`).

### 4.2 Junction-test sensitivity - exact replication

500 replicates per rate; a "pass" is >=8 informative bifolia and one-sided sign-inversion
p <= 0.01.

| Injection rate | Passes / 500 | Evaluable (support) | Source |
|---|---:|---:|---:|
| 0 | 0 | 0 | never 8 bifolia |
| 0.10 | **16** | 55 | **16** |
| 0.25 | 160 | 331 | - |
| 0.50 | **441** | 488 | **441** |
| 1.00 | 500 | 500 | 15,197 / 114,000 attested injections |

At a 10% true-split rate the test detects the signal in 3.2% of replicates; at 50% in 88%.
The two published counts (16 and 441) and the 15,197/114,000 figure are reproduced exactly,
which is strong evidence the reimplementation is faithful.
**The "lacks sensitivity" premise is confirmed quantitatively.**

### 4.3 Complete series vs post-hoc chosen stops

In 21 runs there are 37 readable windows: **19 complete series and 18 partial windows**.

- Complete series: **0/19** externally attested (at >=1 or >=2 bifolia).
- Partial windows: **2/18** attested at >=1 bifolium, 1 at >=2.

The two attested joins are precisely the source's flagged cases:
- **f26r.8**, run of 4 groups: `s+ok+ol` = `sokol` (1 bifolium) but `ok+ol` = `okol`
  (9 bifolia) and the fourth group is not readable - the stop after 3 is post-hoc.
- **f36r.5**, run of 4 groups: `s+o+r` = `sor` (9 bifolia), while `o+r` = `or` (14) and the
  complete series `s+o+r+chy` = `sorchy` is **not** attested (0).
- f36r.5 is the only run with both a readable complete series and an attested partial window.

So the inventory does separate the two categories: every attestation lives on a window whose
stop is not the run end, and no complete series is an external word. With 19 vs 18 windows and
only 2 attestations this separation is a classification, not a statistically established
enrichment (one-sided Fisher-type probability that both attested cases fall among partials =
(18/37)(17/36) = 0.23).

### 4.4 Controls and pre-registered predictions

- **D1 (positive control of the injection), FAILED as pre-registered:** only
  15,197/114,000 = 13.3% of injected splits are attested on >=2 bifolia (threshold 80%).
  The injection pool contains many words attested on a single bifolium. The aggregate
  positive control still works: at rate 1, 500/500 replicates pass.
- **C4 (ordinary-window positive control), WEAK:** no ordinary H-line window of n=3/4 has any
  external attestation, and no ordinary 1+1+1 / 1+2+2 triplet exists in concordant P0 prose.
  The lexicon-based control therefore cannot demonstrate that the method finds joins in
  ordinary text; this limits how much the absence of ordinary attestations means.

## 5. Interpretation for Q51

1. The junction test is a **dense-signal detector only**. It needs roughly half of the cuts to
   be real words before it passes half the time, and detects a 10% rate in about one replicate
   in thirty. A non-significant result on it cannot be used to argue that drawings never split
   words. The source's own statement is correct and now independently reproduced.
2. The multiple-stem inventory **does** make the required distinction: 19 windows cover whole
   runs and can be evaluated as units; 18 do not. All observed attestations belong to the
   second class, i.e. they depend on a stop chosen after inspection. Neither attested string
   should be treated as evidence of a word boundary.

## 6. Limitations

- **Text-only; no image inspection.** The image-verified part of the junction test was not
  rerun. To do it one would need: (a) the Codex `jonctions/locations.csv` with the
  `verified`/`both` columns (RTFO status per boundary) to run the `image_checked` scenario;
  (b) high-resolution IIIF crops (e.g. f22v.10, f36r.5, f26r.8, f87v.15) with an independent
  annotation of where drawing ink covers the writing and where word boundaries are; (c) the
  five-transcription passages (`multiples/passages.csv`) aligned to the scans to adjudicate
  whether each run is really interrupted at both ends; (d) a palaeographic reading of
  `s` before drawings.
- The outside lexicon is strict and small (792 two-bifolium types), and it inherits ZL/IT EVA
  conventions; counts are not pooled across alphabets (GC2a is v101).
- Only 2 attestation events: the complete/partial contrast is exact as a classification but
  not significant as an enrichment.
- The Macer Latin control of LIMITE_JONCTION.md was not rerun (it needs the external Latin
  corpus, sha256 c251598b..., absent from the local data).

## 7. Next test

Pre-register a junction test with an explicit **power target**: >=80% detection of a 10%
split rate at p <= 0.01, with a positive control that can actually produce attestations in
ordinary matched text. Concretely: use all five transcriptions to require boundary agreement,
extend the context beyond one group on each side, and calibrate on injected splits drawn only
from words attested on >=2 bifolia (the current pool dilutes the signal). In parallel, have an
independent annotator verify the 229 matched interruptions on the scans before any further
interpretation.

## Files

`PRE-REGISTRATION.md` · `src/ivtff_lite.py` · `src/multiples_replication.py` ·
`src/junction_calibration.py` · `data/inventory.json` · `data/calibration_training.csv` ·
`data/calibration_simulations.csv` · `data/windows.csv` · `data/spaces.csv` ·
`data/comparisons.csv` · `data/s.csv` · `data/shapes.csv` · `data/traces.csv` ·
`data/subwindows_f26r8_f36r5.csv` · `data/junction_positions.csv` ·
`data/calibration_inventory.json`

Sources (read-only): https://github.com/alxbouchard/voynich-research - `docs/PISTES.md`,
`research/2026-12-12-unites-de-lecture/` (RAPPORT.md, images/TRAVERSEE_RESULTAT.md,
images/MULTIPLES.md, images/LIMITE_JONCTION.md, images/multiple.py, images/across.py,
images/successor.py, images/labels.py).
