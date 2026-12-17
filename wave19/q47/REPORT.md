# Q47 - Restart conditions after the S89 stop: a triage audit

Workstream Q47, wave 19, project *Voynich assault*, 2026-12-17. Folder `wave19/q47/`.
Companions: `PRE-REGISTRATION.md` (rules fixed before the audit), `src/audit.js`
(deterministic audit code), `data/` (fetched sources and `audit_results.json`).

**Resume (francais).** La question Q47 demande si l'une des trois conditions de reprise
enoncees apres l'etude 89 est remplie : une correspondance independante et attestee, une
observation materielle predite differemment par deux lectures, ou un lecteur reussissant a
l'aveugle sur de veritables abreviations. J'ai fixe les criteres d'avance, puis audite les
sources du depot et nos vagues. **Aucune des trois conditions n'est remplie.** C1 : zero
temoignage externe predisant le texte (23 elements inventaries, 0 proposition de premiere
main). C2 : les deux tables different sur 4 des 43 groupes, uniquement par la coupure
`ct·h` contre `cth`, sans prescrire de geste de plume ; aucune observation materielle ne les
departage. C3 : zero succes observes, et un lecteur parfait plafonnerait a un succes (ꝰ)
contre trois exiges dont `&`; il manque au moins 10 occurrences alignees directes. Le
depotage de l'arret S89 reste donc justifie. Le detail manquant est donne par condition.

## 1. Question and sources

Q47 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from `docs/PISTES.md`
(*Arret precedent apres l'etude 89*, repo state `stopped`, our status `partial`):

> Restart conditions after the S89 stop: an independent attested correspondence, a
> material observation predicted differently by two readings, or a blind reader succeeding
> on real abbreviations.

The S89 report (`research/2026-12-14-gestes-du-scribe/RAPPORT.md`) closes with: "Une
correspondance independante attestee, une contrainte materielle entrainant des predictions
opposees pour deux lectures, ou un lecteur valide en aveugle sur des abreviations reelles
pourraient changer cette decision. Une nouvelle variante ajustee aux exemples deja vus ne le
ferait pas."

Source files read from `alxbouchard/voynich-research` (main, raw.githubusercontent.com,
2026-12-17): `docs/PISTES.md`; study 89 `RAPPORT.md`, `LECTEUR.md`, `DECISION.md`,
`history89.py`, `resultats/20-ordre/scores.csv`, `21-historique/decisions.csv`,
`22-arbitrage/scores.csv`, `23-limites/roundtrip.csv`; `research/2026-12-13-coupures-obligatoires/BILAN_FINAL.md`
and `EXEMPLES.md`.

Our wave reports used: `wave7/e4-decisive`, `wave2/c2-solver`, `wave6/x1-refill-visibility`,
`wave6/x3-pause`, `wave5/d5-pen-pilot`, `wave15/q07-contemporary-witness`,
`wave1/a1-anchors`, `wave4/a4-people`.

## 2. Method

The three conditions were operationalised in `PRE-REGISTRATION.md` before any derived
computation: C1 requires an external, attested source that fixes a specific prediction
about MS 408 without using the manuscript; C2 requires two readings that *necessarily*
predict different material observations, obtainable by a stated method; C3 is the repo's own
pre-registered reader rule, with the bar stated in `LECTEUR.md`: "au moins trois succes
historiques comprenant `&`". Every threshold is the repo's own; none was changed.

`src/audit.js` parses the fetched CSVs and recomputes each criterion. Its output is
`data/audit_results.json`. The audit is a recomputation from published result files; it
does not re-run the PEN reader or the image measurements.

## 3. Results

### 3.1 C1 - independent attested correspondence: **NOT MET**

Candidate classes in the record, scored against (a) external, (b) attested, (c) predictive:

| Candidate class | Examples in the record | a | b | c | Witness |
|---|---|---|---|---|---|
| Contemporary testimony on intention | 23 elements in `q07_witnesses.csv`; 14 attached; 3 intention propositions, all second-hand or modern; 0 first-hand | yes | partly | no | no |
| Documentary chain | Marci 1665/66, Baresch 1639, Kircher: attested letters | yes | yes | no (silent on the text) | no |
| Conjectural astronomic readings | 9 correspondences from 5 readings (`voynich_phase40`) | no (chosen from the manuscript) | no (conjectural) | yes | no |
| Davis sign expansions `f = te`, `p = ke` | Study 145 / our Q19: shape-based, not independent; our pre-registered test does not support them | no | no | yes | no |
| Latin abbreviation tradition | ꝰ = us etc.: attested for Latin | yes (for Latin) | yes | no (mapping to Voynich signs would use the manuscript) | no |

**Count of C1 witnesses: 0.** Supporting figures: Q07 finds 0 witnesses W* (0 strict, 0
generous) and a 199-235 year gap between the vellum (1404-1438) and the first attached
testimony; A1 finds 0 of 3 sought inventories and grades the eight hand-offs as 3
documented, 2 inferred, 2 speculative, 1 documented transaction with speculative identity.
The Codex `BILAN_FINAL.md` itself says "les reperes historiques restent conjecturaux".

### 3.2 C2 - material observation predicted differently: **NOT MET**

The two competing tables (19 units each) differ on 4 of the 43 concordant groups, and only
by `ct·h` versus `cth`:

| Locus | EVA | Table I | Table II | Rendered EVA identical |
|---|---|---|---|---|
| f68r1.9 | odchecthy | o d ch e ct h y | o d ch e cth y | yes |
| f68r1.13 | octhey | o ct h e y | o cth e y | yes |
| f68r1.17 | cphocthy | cp h o ct h y | cp h o cth y | yes |
| f68r3.18 | cthyd | ct h y d | cth y d | yes |

- 43/43 groups render the same EVA string under both tables; **0 material differences**
  (`data/audit_results.json`).
- The S89 report states: "Les deux tables rendent la meme transcription. Elles ne
  prescrivent aucune maniere particuliere de poser la plume." `DECISION.md` fixes the
  requirement: a pixel experiment "ne resout le choix de `ct·h` ou `cth` que si les deux
  tables predisent necessairement des observations differentes".
- The repo's own controlled simulation caps image-based discrimination: "Avec une encre
  uniforme dans ce modele, inverser l'ordre laisse exactement les memes pixels dans les 78
  cas" (78/78; decision ceiling 78/156).
- Our material-model waves agree that the observable is weak: X1 finds refill and
  pause-recovery deposit profiles identical to `2.06×10^-13 q0` in the pre-registered
  non-identifiable cases; X3 finds the pause inversion is not identifiable, with the late
  window at chance (AUC <= 0.68) and a balanced error of 6.0% at the D5 noise level
  (sigma = 0.082) only for the smallest dip under its most favourable observation model.
- The one geometric difference the study does establish (stem spacing +11.12%,
  97.5% CI 4.54-18.25, corrected p = 0.001) is between crossed and adjacent gallows forms,
  not between the two tables.

**Count of C2 witnesses: 0.** Even the strongest interpretation (a unit cut read as a
mandatory pen lift) would give 4 candidate loci, but the report explicitly denies that
interpretation, so the count is 0.

### 3.3 C3 - blind reader on real abbreviations: **NOT MET**

Recomputed per sign from the repo's own CSVs (rule of `LECTEUR.md` / `history89.py`):

| Sign | Expansion | Occurrences | Aligned n | Direct | Direct rate | Half-rule margin | Reference | Reader proposal | Success | Min. extra direct |
|---|---|---:|---:|---:|---:|---:|---|---|---|---:|
| `&` | et | 61 | 23 | 15 | 65.2% | -15 | ? | ? | 0 | **9** |
| ꝰ | us | 313 | 157 | 120 | 76.4% | +1 | us | ? | 0 | 0 |
| ꝓ | pro | 100 | 49 | 40 | 81.6% | -2 | (pro, insufficient) | ? | 0 | **1** |
| ꝯ | con | 51 | 29 | 16 | 55.2% | +7 | ? | con | 0 | **23** |

- **Observed successes: 0 of the required 3 (including `&`).**
- The only sign whose alignment evidence is sufficient is ꝰ (us), with a half-rule margin
  of a single occurrence and 2.25 cases above the 75% line. The reader abstained on it:
  its own compatibility rank was 0.0575, below its 0.10 threshold. Its one proposal
  (ꝯ = con) is on a sign whose alignment reference is `?` (16/29 direct, 55.2%).
- **Perfect-reader control:** a reader that proposed the reference whenever it is
  sufficient would score **1** success (ꝰ), not 3, and `&` would still fail. C3 is
  therefore bounded by the alignment data, not only by the reader's quality.
- Shortest path to the bar: at least **10 additional correctly aligned direct occurrences**
  (9 in `&`, 1 in ꝓ), plus a reader that proposes the reference on ꝰ, ꝓ and `&`.
  `&` is mandatory and is the hardest sign (65.2% direct, 38 unaligned occurrences).
- Partial blindness caveat, from `LECTEUR.md` itself: "L'essai n'est aveugle que dans le
  sens ou le calcul de similitude n'a pas acces aux solutions. Le concepteur connait les
  expansions qu'il propose."

## 4. Controls

| Control | Expected | Observed |
|---|---|---|
| PC-C1 synthetic (external + attested + predictive) | MET | MET |
| PC-C1 Marci letter (attested, no text proposition) | NOT MET | NOT MET |
| PC-C2 synthetic (necessary pen-lift difference at an interrupted crossing) | MET | MET |
| PC-C2 actual `octhey` pair | NOT MET | NOT MET |
| PC-C3 perfect reader (sufficient signs) | count | 1 (< 3) |
| C3-N: our C2 solver on Naibbe (known answer) | validated? | no: 0.035 token / 0.228 char vs 0.60 / 0.80 pre-registered |

The procedure is not a constant-negative: both synthetic positive controls return MET.
The Naibbe control is context only - a blind reader can fail even when a correspondence is
guaranteed - and is never counted as a C3 witness.

## 5. What is missing, and why text alone cannot supply it

| Condition | What is missing | Why no further progress from text alone |
|---|---|---|
| C1 | One external, documented source that fixes a Voynich mapping or parallel passage without using the manuscript | Requires a new archival or documentary find. Statistics of MS 408 cannot create an external witness; the record currently has none (0/23 elements, 0/3 inventories). |
| C2 | A reading pair that commits to different stroke orders or pen lifts at an imageable locus, plus an imaging modality sensitive to ink layering | Both current tables are unit cuts of the same stroke string and prescribe no pen placement. The repo's uniform-ink simulation is pixel-identical under order inversion (78/78); flat scans cannot decide it. This needs a materially committed reading and physical imaging, not more text analysis. |
| C3 | At least 10 additional correctly aligned direct abbreviation occurrences (9 in `&`, 1 in ꝓ) and a reader that proposes sufficient references | The evidence lives in external Latin abbreviation corpora (PEN), not in the Voynich. Better alignment on Latin is the only text-side route, and `&` would remain mandatory and hardest. |

This matches E4's design conclusion in our project: the decisive bottleneck is not more
statistics on the manuscript but external witnesses, control corpora and mechanism
challenges. It also matches C2's outcome: a blind solver failed its pre-registered
calibration on a known cipher, so the "blind reader" condition has no validated
implementation to appeal to.

## 6. Verdict

Q47 is **closed negatively for the current record**: C1, C2 and C3 are all NOT MET, none is
UNDECIDABLE, and each missing piece is named above. The S89 stop remains justified. A
restart would require one of the three conditions to turn MET, which cannot happen through
further analysis of the Voynich text alone.

## 7. Limits

- The audit recomputes from the repo's published result files; the PEN parquet, the reader
  and the image measurements were not re-executed.
- The alignment ground truth is the repo's own automatic alignment; a different conservative alignment would change the per-sign counts.
- ZL and IT are two editions of one manuscript, not independent witnesses.
- The blindness of the reader attempt is partial by the authors' own statement.
- The material-model numbers (X1, X3) come from our models with the repo's physical
  constants, not from new measurements on the manuscript.

## 8. Files

- `PRE-REGISTRATION.md` - criteria, thresholds and controls fixed before the audit.
- `src/audit.js` - audit code (same code executed for the report).
- `data/` - fetched sources: `history89.py`, `lecteur_decisions.csv`,
  `lecteur_scores.csv`, `ordre_scores.csv`, `roundtrip.csv`, `EXEMPLES_coupures.md`,
  `q07_witnesses.csv`; computed output `audit_results.json`.
