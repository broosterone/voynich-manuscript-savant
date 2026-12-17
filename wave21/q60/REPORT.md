# Q60 - Label-object association: a different design

Workstream Q60, wave 21. Date: 2026-12-17. Folder: `wave21/q60/`.
Pre-registration: `PRE-REGISTRATION.md`, sha256
`2fa333a69a6b07de9d4914cc98b3089d5214234f896c2c3fdfbdfd45a6e35b64` (written and
hashed before any statistic on the manuscript data was computed).
No word is assigned a meaning; every token is an unread form.

**Résumé (français).** Q60 demandait si un autre dispositif pouvait tester le lien
entre la forme d'une étiquette et l'objet voisin. Deux dispositifs différents ont été
pré-enregistrés puis exécutés sur ZL et IT : une statistique d'appariement par
similarité de chaînes (D1) et une prédiction du type d'objet sur une page laissée de
côté (D2). Aucun ne franchit le seuil : les tests principaux restent dans la
distribution nulle (p >= 0,06 pour D1, p >= 0,40 pour D2). Les contrôles synthétiques
montrent une puissance de 89 à 100 % sur un vocabulaire planté par type d'objet. Ce
qui manque n'est pas une statistique mais une variable objet indépendante du texte :
l'identité de l'objet vient du dessin, via le transcripteur, et aucun dispositif
purement textuel ne peut la rendre indépendante.

## Question and prior state

Q60 (Codex repo, `docs/PISTES.md`, "Mots et dessins"): *"Labels and objects: no link
between label form and neighbouring object was found; can a different design test
it?"*

- Codex `2026-12-10-etiquettes-et-objets`: within-page comparison of label units
  (first word, 1-3 sign prefixes/suffixes), max statistic over 54 units, 5,000
  within-page permutations, threshold 0.0167. **Nothing passed.** Nearest: container
  labels with no final `r` (0/36 vs 22/141 plant fragments; corrected p = 0.087),
  balneological `o-` (p = 0.09), label length (p = 0.026/0.031, uncorrected).
- Codex `2026-12-12-recipients-fin-r`: 0/36 ZL and 0/33 IT readable container labels
  end in `r`; the only new prediction (tubes/basins) **failed** (p = 0.55/0.17); about
  half of the container attributions are uncertain; the observation came from 54
  tried units and stays unconfirmed.
- Our `wave3/b3-labels` (repeated labels not above chance) and
  `wave4/b4-label-registers` (cross-register overlap below chance, within-register
  repeats above, both carried by single-character labels and page clustering).
  Neither tested object association.

## What is different in this design

1. **No scan over units**: one multivariate statistic per contrast instead of a max
   over 54 units.
2. **D1 is a pairwise U-statistic** over all token pairs (string similarity), not the
   presence of one prefix/suffix.
3. **D2 is held-out prediction across pages** (leave-one-page-out): it asks whether
   a kind's label style generalises to a page the model has never seen.
4. The object variable is the **full qualifier taxonomy** (container, fragment, star,
   nymph, tube, zodiac), not three hand-picked comparisons.
5. An **in-data negative control** (random splits of one kind) is added to the
   synthetic controls.

## Data

- ZL (`ZL3b-n.txt`, Eva- 2.0 v3b) and IT (`IT2a-n.txt`, EvaT 2.0 v2a), via the
  extended label catalog of wave4/b4 (frozen copy
  `data/input_label_occurrences.csv`, sha256 `fbe05bf8...c0265188`; ZL 1,029 / IT
  1,039 label occurrences).
- Kinds from the IVTFF qualifier: `c` container, `f` plant fragment, `s` star,
  `n` nymph, `t` tube/basin, `z` zodiac. Other qualifiers carry no object
  distinction and are excluded.
- **Mixed pages** (>= 2 kinds with >= 2 tokens): 17 per transcription - 11
  pharmaceutical pages (container/fragment) and 6 balneological pages (nymph/tube).
  These are the only pages where a within-page object contrast exists at all.
- GC2a (v101) is not used: its alphabet is not interchangeable with EVA
  (wave1/b1-corpus), so sign-level observations cannot be corroborated there.

## Methods (summary; full detail in PRE-REGISTRATION.md)

- **D1**: token similarity = Jaccard of character-bigram sets (with `^`/`$`
  boundaries). Statistic Delta = mean similarity of same-kind pairs minus
  different-kind pairs, pooled over the contrast's pages. Null: kinds shuffled within
  page, 10,000 permutations, seed 20261217, one-sided.
- **D2**: per held-out page, add-0.5-smoothed character-bigram models per kind trained
  on the other pages; each token ranked among the 6 kinds; normalised rank
  r = (rank-1)/5; T = mean r (smaller is better). Null: kinds shuffled within page,
  10,000 permutations, one-sided.
- **Claim rule**: p < 0.025 in both ZL and IT. Otherwise suggestive (p < 0.05 in one
  transcription) or nothing.

## Results

### D1 - pairwise similarity (primary; Jaccard)

| Contrast | pages | pairs ZL/IT | ZL Delta [null 95%] | p | IT Delta [null 95%] | p |
|---|---:|---:|---:|---:|---:|---:|
| container/fragment | 11 | 1955/2019 | -0.0032 [-0.018, 0.016] | 0.574 | 0.0113 [-0.015, 0.019] | 0.133 |
| nymph/tube | 6 | 805/870 | 0.0100 [-0.025, 0.019] | 0.108 | 0.0128 [-0.026, 0.018] | 0.061 |

### D2 - held-out kind prediction (primary)

| Transcription | tokens | T | null mean [95%] | p |
|---|---:|---:|---|---:|
| ZL | 286 | 0.325 | 0.323 [0.304, 0.342] | 0.571 |
| IT | 292 | 0.336 | 0.338 [0.319, 0.358] | 0.402 |

**No claim.** Neither design passes in either transcription. In D2 the absolute T is
well below 0.5, but the permutation null has the same mean: the raw rank is dominated
by section style (some kinds always score better for every token), and the true kind
adds nothing on top of it.

### Sensitivities (pre-declared, no claim)

All 30 sensitivity rows are in `data/test_results.csv`. Only two have p < 0.05, both
in the same sensitivity: **S4 (prefix similarity), nymph/tube**, ZL Delta = 0.0176,
p = 0.038; IT Delta = 0.0268, p = 0.008. The same contrast is directionally positive
in the primary analysis (0.108 / 0.061). ZL does not reach 0.025 and S4 is a
sensitivity, so this is reported as **suggestive only** - a direction worth a fresh,
independent test, not a result. The container/fragment contrast is flat in every
variant (p >= 0.08).

### Controls (100 seeds, B = 999, rejection rate at alpha = 0.05)

| Control | ZL: D1-C1 / D1-C2 / D2 | IT: D1-C1 / D1-C2 / D2 |
|---|---|---|
| N1 null (i.i.d. tokens) | 10% / 3% / 9% | 8% / 3% / 7% |
| N2 page style only | 5% / 3% / 11% | 6% / 3% / 2% |
| P1 planted kind vocabularies | 97% / 96% / 100% | 99% / 89% / 100% |
| R1 container random split | 5% | 6% |

- **Calibration:** pooled over the 12 null/page cells, the rejection rate is 5.8%
  (70/1200) against the nominal 5% - consistent with nominal, though individual
  cells fluctuate up to 11%. The tests are therefore at most mildly anti-conservative
  at alpha = 0.05; at the claim threshold (0.025 in both transcriptions) no claim
  arises anyway, so the negative conclusion is not threatened by this.
- **Power:** 89-100% on planted kind-specific vocabularies. The negatives exclude a
  moderate-to-strong object-specific vocabulary; they do not exclude a weak one.
- **R1:** random splits of one kind are calibrated (5%/6%).

## What this establishes

1. Two structurally different designs - a pairwise similarity U-statistic and a
   held-out predictive test - over the full qualifier taxonomy find **no label-object
   link beyond page style**, matching the Codex study and our b3/b4.
2. The absolute predictive signal in D2 is section style, not object identity: the
   null distribution is centred on the observed value.
3. The negatives are informative up to moderate effect sizes: a planted vocabulary
   of the strength used in P1 is detected 89-100% of the time.
4. The one suggestive direction (nymph/tube prefix similarity) is weak: it needs a
   new design on new data before it could mean anything.

## What is missing, and why no further progress from text alone

- **Object identity is extra-textual.** The kind of object is the transcriber's
  judgment from the drawing. Both new designs, like every text-only design, reuse
  that same attribution; no statistic can make it independent of the label text.
- **The contrasts are exhausted.** Only two within-page contrasts exist
  (container/fragment, nymph/tube). Star labels sit on 4 pages and form no mixed page
  (>= 2 tokens per kind), so they have no power; the 350/367 zodiac labels have no within-page object
  contrast at all.
- **The container final-`r` hint cannot be confirmed from text.** It rests on the
  same 36-40 labels (token level, ZL 0/40; IT 1/40, the single case being `ker`,
  first token of the uncertain label `ker ron??` on f102v1 where ZL reads
  `keoraiiin`; the Codex follow-up counted 0/33 readable labels). GC cannot help: its v101 alphabet is not
  interchangeable with EVA.
- **What would close it:** a blind, independent annotation of object kinds from the
  images (the Codex follow-up's two-reader protocol is a starting point - about half
  of the container attributions were judged uncertain), plus more labelled objects.
  Until then, any new text-only statistic re-tests the same labels and the same
  attribution, and cannot produce independent evidence.

**Q60 verdict: answered negatively for the text-only design family.** The question
stays open only for an image-based independent object annotation.

## Files

- `PRE-REGISTRATION.md` - design, thresholds, controls (hashed before results)
- `data/pre_registration.sha256`
- `data/input_label_occurrences.csv` - frozen input catalog (from wave4/b4)
- `data/structure_inventory.csv` - page x kind structure of mixed pages
- `data/descriptives.json` - inventory, lengths, final-`r` rates by kind
- `data/test_results.csv` / `.json` - all 36 primary + sensitivity rows
- `data/self_test_results.json` - synthetic and in-data controls
- `src/q60lib.py` - parsing, D1 and D2 machinery
- `src/descriptives.py`, `src/run_tests.py`, `src/self_test.py`
