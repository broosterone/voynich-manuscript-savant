# Q01 - Quill-gesture trial: what can be closed, what needs the bench

Voynich assault, wave 15, workstream Q01. 2026-12-16. Folder `wave15/q01-quill-trial/`.
Deliverables: this report, `PRE-REGISTRATION.md`, `src/`, `data/`.

## Résumé (français)

**Question.** Q01 demande un essai filmé des gestes de plume (recharges, pauses sans recharge, rotations, retouches) sur des scripteurs réservés, avec plumes, encre et support comparables et scans finaux appariés. **Source.** `docs/PISTES.md` du projet `alxbouchard/voynich-research` (après l'étude 161), avec `research/2026-12-16-physique-de-la-plume/QUESTIONS.md`, `SUITE.md`, `suite/README.md` et `suite/ESSAI.md`. **Données.** Aucune donnée nouvelle sur le manuscrit ; le modèle de plume à deux compartiments déjà validé dans notre vague 6 (X3), la borne de bruit mesurée sur le scan Yale f76v (D5), et nos rapports X1, X3, D5, D2, X2. **Méthode.** Décomposition de Q01 en clauses, inventaire des preuves, puis un calcul de conception pré-enregistré (Q01-A) : puissance du test de dépôt pour identifier (i) la loi de chargement du bec et (ii) le geste (pause contre recharge), en fonction du nombre d'événements filmés N. **Résultats.** Le port du modèle est exact (0,05975 contre 0,0598 et 0,16875 contre 0,1688 publiés). Avec N enregistrements, si le trempage équilibre les compartiments, un seul événement suffit pour séparer pause et recharge (erreur 0,048 à N = 1, bruit pessimiste). Si le trempage ne remplit que le bec, il faut 50 événements à z = 0,032 et **aucun N ≤ 50** ne suffit à z = 0,0569 (erreur 0,50). Surtout, un trempage de z = 0,176 est reproduit par un trempage équilibré de z' = 0,177 avec un résidu relatif de 1,2×10⁻⁷ (et 1,1×10⁻⁶ à gain connu) : aucune mesure de volume ne peut les séparer. **Limites.** Modèle idéalisé à deux compartiments, loi de débit d'un stylo moderne, pas de rotation ni de retouche modélisées. **Test suivant.** Banc physique d'ESSAI.md, complété par un canal de masse indépendant du gris et une caméra de l'état du bec, avec les tailles d'échantillon de Q01-A.

## 1. Question and source

Q01 of the open-questions map (`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`), from `docs/PISTES.md` of the Codex-built project (https://github.com/alxbouchard/voynich-research):

> Quill-gesture trial: film refills and pauses without refill, rotations and retouches on reserved writers, with comparable quills, ink and support, and matching final scans.

The map marks Q01 `partial`: our waves 6 (X1, X3) and 5 (D5) modelled and pre-registered the question, but the physical filmed trial was not run. This workstream tries to close it with what exists.

Related source documents, all read from the repo cache under `wave9/q1-open-questions/data/repo/` or fetched read-only on 2026-12-16:

- `docs/PISTES.md`, entries *Après l'étude 161*, *La pause sans encre ajoutée*, *Simulation après l'étude 161*.
- `research/2026-12-16-physique-de-la-plume/QUESTIONS.md` (sections 1-3 are Q01-Q03 of the map), `SUITE.md`, `suite/README.md`, `suite/ESSAI.md`.

The question is not a decipherment question. It asks whether the writing gesture (a return to the inkwell, a rest, a rotation, a retouch) can be recovered from what the page carries, using a filmed ground truth.

## 2. What Q01 requires, clause by clause

| # | Clause | What would establish it | Status on 2026-12-16 |
|---|---|---|---|
| 1 | Film refills | video of real dips with timestamps, nib visible, controlled load | missing; no film exists in our data |
| 2 | Film pauses without refill | same, with rest durations and no ink contact | missing |
| 3 | Rotations and retouches | nib-angle collar, retrace protocol, film | missing; D5 has the gesture protocol, no film |
| 4 | Reserved writers | blind writers, key held by a third party | missing; D5 designs 2 development + 6 validation writers |
| 5 | Comparable quills, ink, support | one quill batch, one ink batch, one parchment lot | missing; specified in D5 Section 9 |
| 6 | Matching final scans | 1200 ppi flatbed scans of every sheet | missing; scan protocol specified |
| 7 | Success on reserved writers | pre-registered success rule with power | designed in D5; not executed |

Every clause is a physical-experiment clause. None can be supplied by more text analysis: the transcription records neither time, pressure, nib angle nor ink volume.

## 3. Data used

- **No manuscript text and no new image measurement.** The question is about gesture, not about words.
- The two-compartment quill model of the Codex project, ported unchanged from `wave6/x3-pause/src/inkmodel.py` and `classify.py` (SHA-256 `5af88135...` and `b15bd696...`; the copies in `src/` are byte-identical).
- Noise bound from D5: on the Yale scan f76v, 5,691 text-like components, median core depth 0.3926, robust cross-component SD 0.082, plain SD 0.0735, within-component median SE 0.011. 0.082 is a pessimistic bound for fresh 1200 ppi scans.
- Prior results: `wave6/x1-refill-visibility/REPORT.md`, `wave6/x3-pause/REPORT.md`, `wave5/d5-pen-pilot/REPORT.md`, `wave5/d2-ink/REPORT.md`, `wave6/x2-ink-bound/REPORT.md`.

## 4. What our waves had already established

### 4.1 The deposit profile does not identify the refill (X1)

Twelve of twelve pre-registered predictions pass. A refill is **not identifiable in general** from the deposited-volume profile:

- Under constant supply, a refill while the tip is wet is invisible: the same profile, tip end 0.4667C in both (P3).
- After a dry restart, one refill of C and two of C/2 give the same 66 inked mm (P4).
- A pause recovery and a refill give the same profile, while the hidden total ink differs (0.400C versus 0.800C, P5).
- A refilled pen at 5 mm/s is matched by an unreplenished pen slowing from 3.1187 to 2.5055 mm/s to 2.06×10⁻¹³ q0 over 200 bins (P6).
- A jump proves an ink input only above the speed-window ratio q(1)/q(10) = 5.39855 (P8-P9).
- A third 30 mm stroke *does* separate two reserves that 40 mm confused: 0.136686 versus 0.082611 uL, ratio 0.604388 = 2 − e^{1/3} (P12) - but it requires controlling the future stroke, which a historical page cannot provide.

### 4.2 The inversion is not a pause signature (X3)

- A 5 s pause predicts a cumulative excess of +15.642 nL at 35 mm, still +11.430 nL at 100 mm, with a local deficit of −0.399 nL per 5 mm bin at 70 mm.
- An equilibrated dip without added ink inverts *more* strongly: +31.284 nL at 35 mm, +22.861 nL at 100 mm, −0.798 nL local.
- The inversion region carries essentially no information: late-window AUC ≤ 0.68 (0.55-0.68), early window 0.50-0.55. Full-window classification works only by fitting the whole curvature jointly.
- With D5 noise, separating pause from dip is possible only conditionally: BER 0.0598 at sigma 0.082 for the hardest dip if the pause duration T is known, 0.1688 if T is profiled over {1,5,10,15} s, 0.2238 for a 10 s pause.
- If the dip fills only the tip, pause and refill families touch: BER is exactly 0.5 for z ≤ 0.057 at every sigma.

### 4.3 The scan side is bounded (D5, D2)

- Study 161's profile reader localized 75.8% of injected strong jumps against an 80% bar (5,835 of 7,701 placements versus 6,161 required), so no Voynich page was scored.
- Our detector simulation: with the f76v noise bound, a jump of about J = 0.2 depth units is needed for a two-thirds hit rate; study 161's fade-penalty rule R2 is worse than the jump-only rule R1 in every simulated cell (0.58 versus 0.72 at sigma 0.05, J = 0.20).
- The D5 pilot protocol is powered for writer-level effects of about 0.04 in S2 (0.84-0.93), not for 0.02 (0.31-0.39).
- D2's scan-side retouch tests are **not sensitive**: the synthetic retouch positive control was not flagged (stage 1 A3), and the two-Gaussian BIC test also prefers two components on blank parchment, so it cannot establish a second ink layer. The honest verdict is "no evidence, with low sensitivity", not "no retouching".
- The repository draft pilot v1.1 is underpowered: at a per-refill hit rate of 0.5 its writer rule passes with probability 0.013.

### 4.4 Conservation bound (X2)

With total deposit M, capacity C and n additions, M ≤ (n+1)C, so n ≥ max(0, ceil(M/C) − 1). In the 40 versus 30 example a refill is forced exactly when the fractional error e < 1/7. This needs M and C measured, which a scan does not give.

## 5. New analysis Q01-A: what the film can and cannot buy

Pre-registered in `PRE-REGISTRATION.md` before the code was run. The film records the gesture type, the timing T and the number of events, but neither the added ink z nor the internal loading. The analysis asks how many filmed events N are needed to decide (i) the loading law if z is measured, and (ii) the gesture (pause versus refill) once the loading is fixed.

### 5.1 Control

The harness reproduces two X3 cells exactly with X3's seeds: BER 0.05975 against the published 0.0598 (T known), and 0.16875 against 0.1688 (T profiled). P1 passes; the port is valid.

### 5.2 Loading law, z known from a mass channel

Tip-only against equilibrated loading at the same added ink z, free gain and offset, pooled over N events (`data/loading_power.csv`):

| sigma_D | z = 0 | 0.0319 | 0.0569 | 0.1069 | 0.1569 | 0.2069 |
|---|---:|---:|---:|---:|---:|---:|
| 0.05 | 1 | 1 | 1 | 1 | 20 | 10 |
| 0.082 | 1 | 1 | 1 | 3 | 50 | 20 |

N* = smallest N with BER ≤ 0.05. The two loading laws are easy to separate at low fill and at high fill, but a trough near z ≈ 0.16-0.18 needs tens of events. This was not anticipated by the pre-registration (P2 concerned z = 0 only, where it passes).

### 5.3 Gesture, loading fixed, z profiled (film gives T)

Pause 5 s against a refill of size z, BIC threshold ln 25 per event (`data/gesture_power.csv`):

| loading | sigma_D | z = 0 | 0.0319 | 0.0569 | 0.1069 |
|---|---|---:|---:|---:|---:|
| equilibrated | 0.05 | 1 | 1 | 1 | 1 |
| equilibrated | 0.082 | 1 | 1 | 1 | 1 |
| tip-only | 0.05 | 1 | 3 | **none** | 3 |
| tip-only | 0.082 | 3 | 50 | **none** | 3 |

- Equilibrated loading: one filmed event is enough everywhere in the grid (P4 passes).
- Tip-only loading: at z = 0.0319 the bar is reached only at N = 50, BER 0.0494 (P3 predicted BER(50) > 0.05 and **fails by 0.0006**, 0.25 SE of the bar (SE 0.0024)). At z = 0.0569 **no N in the grid reaches it**: BER stays at 0.5000 (SE 0.0000), because the classifier never calls the refill.
- With z known (secondary condition, `data/gesture_z_known.csv`), the z = 0.0569 tip-only cell still needs more than 50 events: BER 0.0981 (SE 0.0033) at N = 50.

### 5.4 Why: the tip state is the observable

The profiles depend almost only on the tip fill fraction x. The histories collide when their x coincide (`data/tip_states.json`):

| history | x | y | total |
|---|---:|---:|---:|
| preparation end | 0.3921 | 0.9186 | 0.7431 |
| pause 5 s | 0.5676 | 0.8309 | 0.7431 |
| tip-only refill z = 0.0569 | 0.5628 | 0.9186 | 0.8000 |
| equilibrated refill z = 0.0569 | 0.8000 | 0.8000 | 0.8000 |
| tip-only refill z = 0.176 | 0.9201 | 0.9186 | 0.9191 |
| equilibrated refill z = 0.176 | 0.9191 | 0.9191 | 0.9191 |

A 5 s pause and a 27.6 nL tip-only refill leave x within 0.005 of each other. That is why their deposits agree and why no amount of scan averaging helps: the difference is in y, which contact releases only slowly.

### 5.5 Family overlap without a mass channel

For each tip-only z, the closest equilibrated profile over the full grid (`data/overlap_full.csv`, `overlap_post.csv`, `overlap_min.json`):

- Full-profile representation, free gain: minimum relative residual **1.20×10⁻⁷** at tip z = 0.176 against f = 0.9201 (z' = 0.1770).
- Post-event only, free gain: 4.20×10⁻⁸ at tip z = 0.175 against f = 1.0.
- Known gain (O1): 1.08×10⁻⁶ (full) and 2.01×10⁻⁶ (post).

The collision is not a gain artefact: even with a perfectly known gain the two histories differ by about one part per million. P5's descriptive threshold (0.01) is met by four orders of magnitude. An exploratory run at the collision point confirms it: BER 0.457 at N = 50 for sigma 0.082 (0.374 at sigma 0.05), against 0.5 at N = 1.

### 5.6 Verdict on the pre-registered predictions

| ID | Prediction | Outcome |
|---|---|---|
| P1 | control reproduces X3 (±0.01) | **pass** (0.05975; 0.16875) |
| P2 | loading z = 0: N* = 1 | **pass** |
| P3 | gesture tip-only z = 0.0319, sigma 0.082: BER(50) > 0.05 | **fail** (BER = 0.0494) |
| P4 | gesture equilibrated z = 0: N* ≤ 20 | **pass** (N* = 1) |
| P5 | descriptive overlap | min 1.2×10⁻⁷, far below 0.01 |

P3's failure is a boundary case, not a reversal: at the neighbouring z = 0.0569 the predicted failure of pooling is confirmed exactly (BER 0.5). The qualitative conclusion stands: pooling rescues the tip-only case only where the tip states already differ, and there a single well-chosen event would too.

## 6. Can Q01 be closed?

**No, not from text or scans.** It needs a physical experiment. Concretely, the following are missing:

1. **The film.** Uncut video of tip, support and inkwell with a length scale and a verifiable clock; separate records of contact periods, lifts, rotations, pressure changes and retouches (ESSAI.md Section 1).
2. **A mass channel independent of grey level.** Weighed supports with evaporation blanks and known deposits; the validation of recovered quantities, losses and precision must come first. A scan measures darkness, not liquid volume (X2, X1).
3. **The tip state during the lift.** ESSAI and X3 both point to it: it is the physical quantity that distinguishes capillary exchange from a refill, and a deposit profile throws it away.
4. **Controlled preparations and loads.** Real charge controlled before the path, nib/support/angle/rotation/force/speed/humidity recorded, repeated independent loads (not one pen repeated a hundred times).
5. **Reserved pens, support lots and durations**, and writers reserved before parameters are chosen; effect sizes and tolerances fixed from independent preparation trials.
6. **Rotations and retouches.** No quantitative model of either exists in our work. D2's scan-side tests cannot certify them (positive control failed). They can only be established by film plus a width/pressure measurement at full resolution.
7. **Matching final scans and a scan-side success rule.** D5's protocol supplies the design (8 calligraphers, 72 dips, E1 = 20/72, writer gate 4/6); it is powered for effects of about 0.04, not 0.02.

What we established instead is a map of the limits: the deposit profile is not invertible in this model family (X1); the pause inversion is shared with dips and the informative window is at chance (X3); the scan noise is 0.082 depth units on f76v (D5); retouch detection on scans is insensitive (D2); and now: the loading law and the gesture collapse exactly where the tip fill fractions coincide, e.g. a tip-only refill of z = 0.176 versus an equilibrated one of z = 0.177 (residual 1.2×10⁻⁷). At that point no N and no mass precision separates them from the deposit.

**Why no further progress from text alone is possible.** The transcription encodes glyph identity and word boundaries; a pause, a refill, a rotation or a retouch between words produces no symbol difference. Even corrections in the original are indistinguishable from retouches without the film. The scans add grey levels, and the grey level is a function of the tip state and the gain, neither of which is invertible (X1, X3, Q01-A). There is no remaining textual observable to test.

## 7. Limitations

- The model is one effective two-compartment tip with a demand law fitted to a modern pen on model substrates (Kim et al. 2011); pressure, angle, nib wear, evaporation and parchment absorption are absent. X3 says the same of its parameters.
- The noise bound comes from a compressed Yale JPEG at moderate resolution, not from a 1200 ppi pilot scan; it is an upper bound, so the power numbers are pessimistic there but optimistic in that real ink saturates.
- Rotations and retouches are outside the model entirely; nothing here quantifies them.
- Monte Carlo: 2,000 events per pool, 4,000 pooled draws; SE is in the tables. Pooled sums resample per-event scores, so they assume independence across events, which a filmed trial would have to enforce.
- No part of this gives a verdict on the Voynich manuscript, in either direction.

## 8. Next test

The minimal decisive bench, in order (all pre-registered above; ESSAI.md is the base):

1. **Bench, one pen, repeated independent preparations.** Randomised order: immediate continuation, very brief lift, rests of 5, 10 and 15 s, a real 5 s refill; rotation-only and approach-to-the-well-without-wetting controls. Measure deposit by mass. Predictions: single reserve without evolution → no effect of rest; linear exchange → a common ratio < 1 across rest durations, same crossover distance for all positive durations; true addition → a complete drain returns more liquid. Q01-A adds: record the tip state during the lift, and do not attempt to infer loading from the deposit shape alone.
2. **Nib rotation and retouch arms.** Full-resolution width and pressure measurement, with the film as ground truth; no deposit-based inference.
3. **Human pilot** (D5 protocol) only if step 1 passes its positive controls: 8 calligraphers, 2 development + 6 validation, 72 dips, E1 = 20/72, writer gate 4/6.

The decision rule is in D5 Section 19 (classes A-D). Q01 stays open until at least step 1 is executed; no further text analysis can change that.

## 9. Files

- `PRE-REGISTRATION.md` - Q01-A design, thresholds and predictions, written before the runs.
- `src/q01_film_audit.py` - all sections (`control loading gesture gesture_z overlap explore states`).
- `src/inkmodel.py`, `src/classify.py` - byte-identical copies of the X3 model (provenance digests in Section 3).
- `data/` - `control.json`, `loading_power.csv`, `loading_nstar.json`, `gesture_power.csv`, `gesture_nstar.json`, `gesture_z_known.csv`, `overlap_post.csv`, `overlap_full.csv`, `overlap_min.json`, `loading_explore.csv`, `tip_states.json`, `run_log.txt`.

Reproduce from `src/` with `python3 q01_film_audit.py` (NumPy only; deterministic seeds; a clean rerun reproduces every file byte-identically, checked).
