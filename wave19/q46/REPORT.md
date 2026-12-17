# REPORT - Q46: restart conditions after the S101 stop

Workstream Q46, wave 19, Voynich assault, 2026-12-17. Folder: `wave19/q46/`.
Pre-registration: `PRE-REGISTRATION.md` (written before the new battery was run).
**No decipherment is claimed.** No word of Beinecke MS 408 is assigned a meaning.

## Résumé (français)

**Question.** Que faudrait-il pour reprendre le déchiffrement après l'arrêt S101 : un modèle illustré identifié sur des preuves extérieures, une glose datable et alignée, ou un lecteur qui récupère des clés cachées et s'abstient sur des témoins adverses ?
**Méthode.** Les trois conditions sont ramenées à une seule porte d'acceptation (source indépendante, règle gelée, prédiction hors échantillon, seuil pré-déclaré, rejet des leurres), puis auditées contre nos vagues 1-18 et le dépôt Codex ; la seule clause testable sans preuve extérieure (l'abstention) est testée par une batterie pré-enregistrée.
**Résultat.** Aucune des trois conditions n'est remplie ; chacune exige une information extérieure au texte. La batterie d'abstention étend la porte L3 de Q09 à des témoins plus forts (mots mélangés, faux de Markov, faux Timm) : les cinq faux témoins restent calibrés (0-5 % de rejets à tort, borne haute exacte au plus 11,3 %) et le contrôle positif par substitution est détecté dans 95 % des cas ; un vrai chiffre Naibbe n'est jamais détecté (0/100) malgré 77 % d'appariement brut. Q46 se ferme donc comme critère : la clause d'abstention est opérationnelle au niveau de l'alignement, la clause de récupération reste négative pour une classe de chiffre réaliste.
**Limites.** Simulation-jouet, une seule glose latine, p-values à 99 permutations.
**Prochain test.** Aucun sur le texte : fournir un modèle illustré externe, une glose datée, ou un lecteur validé sur un contrôle à clé connue.

## Question and sources

Q46 from `OPEN_QUESTIONS_MAP.md`: *"Restart conditions after the S101 stop: an externally identified illustrated model, a datable aligned gloss, or a reader that recovers hidden keys and abstains on adversarial witnesses."*

Sources read for this workstream (read-only):

- `alxbouchard/voynich-research`, `docs/PISTES.md`, paragraph "Décision antérieure après l'étude 101" (saved copy `src/PISTES.md`): *"Arrêt du déchiffrement avec les données disponibles. Il faudrait une information qui départage les lectures encore compatibles. Un modèle illustré identifié sur preuves extérieures pourrait prédire de nouveaux détails. Une glose datable et alignée, ou un lecteur qui récupère des clés cachées et s'abstient sur des témoins adverses, pourraient aussi justifier une reprise. Vérifier ensuite une prédiction indépendante, avant tout ajustement aux réponses."*
- `alxbouchard/voynich-research`, `research/2026-12-14-alphabet-de-ligne/BILAN_FINAL.md` (local copy in `wave9/q1-open-questions/data/repo/`), the S101 stop document: *"Il faudrait ensuite figer la règle et annoncer la lecture d'un passage vérifiable avant d'en obtenir la confirmation."*
- `docs/REPRISE.md` (saved copy `src/REPRISE.md`): *"Avant de lancer un test, indiquer les deux résultats discriminants et vérifier que les données permettraient de les observer."*
- Our waves: `wave7/e4-decisive`, `wave2/c2-solver` (the two waves the map lists), plus `wave16/q09` (the S154 restart question), `wave18/q37` (known-value letters), `wave15/q54`, `wave15/q06`, `wave6/f0-matrix`, `wave1/b2-zodiac`, `wave4/b4-label-registers`, `wave1/a1-anchors`, `wave4/a4-people`.

## What S101 actually stopped

The final bilan of studies 90-101 (2026-12-14) declares the decipherment stopped *with the available evidence*: the best hypothesis aligned all 17 positions of the f57v wheel in-sample, but a held-out quarter recovered only 26 of 68 positions. The two hidden-key readers of S101 passed 24/40 Latin and 27/40 Italian trials against 32 required in each language, and made 40/40 score improvements with 0/40 sufficient key recoveries. The bilan explicitly does not claim the manuscript is undecipherable; it names reopening evidence instead.

## Method

### Part A - the three conditions are one gate

Read literally, S101 lists three alternatives. Formally they are three ways to supply the same six requirements G1-G6 of a restart gate:

| id | requirement | S101 wording |
|---|---|---|
| G1 | **source independence**: the model/gloss/reader is obtained without using the target text as its source | "identifié sur preuves extérieures", "datable", "messages inconnus de l'analyste" |
| G2 | **frozen rule**: fixed before seeing the target's answer | "figer la règle" (bilan) |
| G3 | **held-out prediction**: predicts details not used in identification | "prédire de nouveaux détails", "dans l'ordre des détails encore cachés" |
| G4 | **pre-declared threshold**: a quantitative pass/fail fixed in advance | "annoncer la lecture ... avant d'en obtenir la confirmation" |
| G5 | **adversarial rejection / abstention**: rejects decoys built with the same connections, abstains on fake witnesses | "s'abstient sur des témoins adverses" |
| G6 | **independent verification**: checked on a passage that can be verified | "un passage vérifiable" |

C1 (illustrated model) supplies G1 by art-historical identification and G3 by image-linked predictions; C2 (datable gloss) supplies G1 by provenance and G3 by the glossed elements; C3 (reader) supplies G1 by training on known keys and G5 by abstention. This equivalence is the first result: **no condition is weaker than the others - each is only as strong as its weakest gate requirement**, and in particular a gloss or model without a held-out prediction is not a restart reason (Q09 proved this for glosses).

### Part B - the only text-testable clause

"Abstains on adversarial witnesses" (G5) is the only requirement that can be evaluated without external material, because adversarial witnesses can be synthesized. We extend the L3 alignment gate of Q09 (fit a gloss-letter to sign mapping on the first half, freeze it, predict the second half, calibrate by sign permutations) to five adversaries and two true-key witnesses; the battery, thresholds H1-H3 and the interpretation rule are in `PRE-REGISTRATION.md`. Parameters are Q09's: L = 300, delta = 30, 100 replicates, 99 permutations, seed 20261216.

## Results

### Part A - audit of the three conditions

| condition | what the record establishes | what is missing | can the text supply it? |
|---|---|---|---|
| **C1 illustrated model** | Images exist (Yale IIIF manifest in shared data). Label work found no verified vocabulary: B2 zodiac month names are not encoded; B3/B4 registers give no concept assignment. Codex S90 tested 64 related-manuscript proposals, all failed. D3 handles page order without pigment transfer. | An actual externally identified model (a related illustrated manuscript, identified without Voynich words) and a prediction of hidden details. | **No.** Identification is art-historical, comparative, and needs the images and external corpora. The text can only check the prediction once the model exists. |
| **C2 datable aligned gloss** | Q09: naive alignment (L1) "succeeds" on unrelated text in 100 % of replicates; corrected in-sample (L2) is calibrated but predicts nothing; only held-out prediction with a frozen mapping (L3) is decisive. Power table: a 70 %-accurate binary reader needs 13 predictions at p0 = 1/4, alpha = 0.01. A1-A4 mapped the documentary chain and archives; no gloss, bilingual or key exists. Q37: no letter of known value exists. | An actual datable document with an established hand and alignment. | **No.** "Datable" is provenance, and a gloss is external text aligned to the manuscript by definition. No statistic of the Voynich text produces it. |
| **C3 reader** | C2: unsupervised Naibbe solver 0.228 char / 0.035 token accuracy against 0.80 / 0.60 - not validated, not applied to ZL. Q37: a held-out reader needs known values for more than half the signs; none exist. Q54: HMM homophone reader powerless (10.7 % exact letters against a 50 % gate). Codex S127: word-order key 62.94 / 52.35 / 10.34 % against announced minima 75 / 55 / 12 %, and fails on the 23 following pages. | A reader that passes recovery on a known cipher of a plausible class, plus the abstention property. | **Partly.** Calibration on control ciphers (Naibbe) is text-side work, and it is exactly where the record is negative so far. The hidden keys of the manuscript itself are not available for training. |

### Part B - the abstention battery

Full per-replicate data in `data/results.json`; 100 replicates, 99 permutations per condition, L = 300, delta = 30.

| witness | p_L3 < 0.05 | CP95 exact | median held-out match | P(p_L3 <= 0.01) | L1 rate | L2 rate |
|---|---:|---|---:|---:|---:|---:|
| null_real (ZL span) | 4/100 | [0.011, 0.099] | 0.250 | 0.01 | 1.00 | 0.05 |
| null_shuffled | 0/100 | [0.000, 0.036] | 0.240 | 0.00 | 1.00 | 0.02 |
| adv_words | 4/100 | [0.011, 0.099] | 0.233 | 0.01 | 1.00 | 0.05 |
| adv_markov | 5/100 | [0.016, 0.113] | 0.240 | 0.01 | 1.00 | 0.06 |
| adv_timm | 1/100 | [0.000, 0.055] | 0.227 | 0.00 | 1.00 | 0.04 |
| true_sub (control) | 95/100 | [0.887, 0.984] | 0.973 | 0.95 | 1.00 | 1.00 |
| true_naibbe (descriptive) | 0/100 | [0.000, 0.036] | 0.767 | 0.00 | 1.00 | 0.78 |

**Pre-registered verdicts.** H1 (nulls calibrated): met, 4 % and 0 %. H2 (abstention on the three new adversaries): met, 4 %, 5 % and 1 % - the point estimates are all at or below the 10 % bound; the exact upper confidence bound for adv_markov is 11.3 %, so a true rate slightly above 10 % is not excluded for that one witness. H3 (power on the positive control): met, 95 % against a 80 % requirement. The abstention clause of S101's third condition is therefore **operational at the alignment level** for this battery.

**The raw-match lesson.** On the Naibbe witness - a true key - the frozen mapping predicts 76.7 % of held-out gloss letters (chance 5 %), yet its permutation p-value is not significant (median 0.2, 0/100 below 0.05): permuting the signs preserves their frequencies, and a fixed mapping that merely matches the most frequent homophone of each letter transfers equally well to the permutation. A held-out match percentage alone is never evidence; only the calibrated p is. This is Q09's P5 result extended to a real cipher.

**What the battery does not show.** It does not show that any reader recovers a homophonic key: the true-key Naibbe witness is not detected by this gate at all, consistent with C2 (calibration failed) and Q37 (needs known values for more than half the signs). The abstention property is satisfied precisely because the gate is conservative and substitution-shaped; a reader able to recover Naibbe-like keys would have to be a different, stronger machine.

## Answer to Q46

**Can Q46 be closed from the data? Not positively; yes as a criterion.** The three S101 conditions are one gate with six requirements (G1-G6, Part A). Each supplies G1 in a different way, and G1 is the requirement no Voynich statistic can supply:

1. **Externally identified illustrated model** - needs art-historical identification on the images and comparative manuscript corpora. Our side has only the Yale IIIF manifest and label statistics without a verified vocabulary (B2/B3/B4); the Codex S90 proposals failed 64/64. Missing: the model itself, plus a prediction of hidden details.
2. **Datable aligned gloss** - needs a dated document with an established hand. Q09 proved that naive alignment is vacuous (L1 passes on unrelated text in 100 % of replicates) and that only held-out prediction with a frozen mapping (L3) counts; the documentary chain (A1-A4) contains no gloss, bilingual or key, and Q37 established that no letter of known value exists. Missing: the datable gloss.
3. **Reader that recovers hidden keys and abstains on adversarial witnesses** - the only condition with a text-testable half. Recovery: negative everywhere (C2 0.228 char / 0.035 token against 0.80 / 0.60; Q54 powerless; Codex S127 fails its minima; Q37 needs known values for more than half the signs). Abstention: this wave's battery shows the L3 gate abstains correctly on five fake witnesses (0-5 %) while detecting a substitution control in 95 %; it also shows that even a true Naibbe key is not detected (0/100), so the gate class is too weak for the cipher family the manuscript plausibly has.

**What we established instead.** (i) The equivalence of the three conditions and the exact gate G1-G6. (ii) A pre-registered, reproducible abstention battery: the abstention requirement is satisfiable and satisfied by a calibrated held-out gate, and raw held-out match percentages are shown to be non-evidence (76.7 % on a true key with a non-significant p). (iii) The full negative audit of the recovery requirement across both projects.

**Why no further progress is possible from text alone.** G1 requires information independent of the target text. Every text-internal statistic is a function of the same signs, and Q06 proved with exact decoy constructions that for any finite feature set there is a text preserving it - more pages, thresholds or weights cannot break the tie. The manuscript supplies no known keys, no dated gloss and no externally identified model, and neither transcript nor statistic can manufacture them.

**Status.** Q46 moves from *partial* to *addressed as a criterion*: the gate is defined and operationalized, the abstention clause is tested and passes for the gate class, the recovery clause stays negative, and the remaining branch is external by definition (like Q09 and Q06).

## Limitations

- The battery is a toy model: one gloss corpus (Gellius), a fixed 20-sign inventory, a substitution alignment. It tests the specificity of the L3 gate, not the difficulty of any real cipher.
- With 99 permutations the p-value granularity is 0.01; the H2 bound (0.10) is a screening criterion at 100 replicates.
- The Markov fake is fitted on ZL words with length resampling; it is one adversary, not the strongest possible one.
- The Naibbe row is descriptive: the aligner models a fixed letter-to-sign mapping, which a homophonic polyalphabetic cipher is not.
- Part A is an audit of published reports; no number from waves 1-18 was recomputed here.

## Files

- `PRE-REGISTRATION.md` - protocol, thresholds and interpretation rule.
- `src/abstention_battery.py` - the battery (alignment engine adapted from wave16/q09).
- `src/PISTES.md`, `src/REPRISE.md` - read-only copies of the Codex sources.
- `data/results.json` - per-replicate values and summaries; `data/run.log`.
