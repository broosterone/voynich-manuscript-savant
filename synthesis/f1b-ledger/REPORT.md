# F1b - Contribution ledger

Workstream F1b, synthesis wave, Voynich assault, 2026-12-17. Folder `synthesis/f1b-ledger/`.
No new experiment was run: every number below is extracted from the wave reports, each cited by its folder.

## Résumé (français)

Ce rapport construit le registre des contributions de l'attaque du manuscrit de Voynich : 117 workstreams répartis sur 21 vagues. Pour chacun, `data/contributions.csv` donne la question, la métrique principale, sa valeur, son contrôle et, quand le rapport en fournit un, un indice de gain comparable (taille d'effet, z, bits, exactitude contre référence, rapport de cotes). Les cinq résultats les mieux étayés sont classés dans `TOP5.md` selon trois critères (pré-enregistrement, contrôles à réponse connue, réplication sur une seconde transcription). Bilan agrégé : 112 workstreams sur 117 ont un pré-enregistrement (dont 107 avec un fichier dédié), 97 disposent de contrôles externes (76 à réponse connue, 21 sur corpus de contrôle), et parmi les 64 où une réplication a un sens, 38 se répliquent, 23 partiellement, 3 pas du tout. Aucune famille d'hypothèses n'est établie ni réfutée ; les anomalies textuelles les plus solides restent la dépendance intra-ligne, le registre de fin de ligne, l'identité stable des signes répétés et la réfutation de l'hypothèse d'anagramme S127.

## 1. Question

What did this attempt contribute, with comparable numbers or gain indexes, and which five findings are the most evidentially solid? (REPORT_REQUIREMENTS.md, items 1-2.)

## 2. Method

- Source: the 120 `REPORT.md` files under `wave1/` to `wave21/`; 3 nested copies inside `wave7/p1-codex-package/` were excluded as duplicates (the same X1/X2/X3 reports are filed in `wave6/`), leaving **117 unique workstreams across 21 waves**.
- For each report I extracted one headline quantitative result (the confirmatory statistic or the main verdict) and, where the report states one, a comparable gain index: effect size against its control, z-score, bits, accuracy against baseline, odds ratio or Cramér V.
- The `gain` column is heterogeneous by design: the reports use different scales (bits, odds ratios, percent accuracy, standardized shares). No single cross-workstream index can be invented without new computation, which this synthesis is not allowed to do; the column keeps each reported gain next to its own control.
- Per-workstream classification (`data/workstream_classification.csv`) records: pre-registration (file / in-report text / none), controls (known-answer / control corpus / null only / source verification / none), and replication (yes / partial / no / not applicable).
- Ranking rule for the top 5 (declared before ranking): score 0-2 on pre-registration, known-answer controls and cross-transcription replication, ties broken by number of independent editions, then by separation from the control.

## 3. Aggregate statistics

```
workstreams ..................... 117 (21 waves)
pre-registration
  dedicated PRE-REGISTRATION.md . 107  (91.5%)
  + in-report pre-registered .... 5    (a1, b1, c1, d1, e4)
  inclusive ..................... 112  (95.7%)
  no pre-registration ........... 5    (e2-lit, a5, f0-matrix, q1, q2)
controls
  known-answer positive controls 76
  control corpora only .......... 21
  null only ..................... 9
  none .......................... 8
  source verification ........... 3
replication in a second transcription/corpus (where applicable: 64)
  yes ........................... 38   (59.4%)
  partial ....................... 23   (35.9%)
  no ............................ 3    (b2-zodiac, b9-paragraph-chain, q14-stacking-marks)
  not applicable by design ...... 53
```

(`data/aggregates.json` holds the same counts machine-readably.)

## 4. Wave-by-wave overview

| wave | workstreams | headline result |
|---|---|---|
| 1 | A1 B1 B2 C1 D1 E2 | 3/8 documentary hand-offs directly documented, 0/3 inventories; ZL/IT token agreement 47.5% vs 2.05% permuted (z ≈ 292); Naibbe implementation verified 305/305; 213 IIIF canvases (2.51 GP); 44 works, 0 full replications |
| 2 | B6 C2 E1 E3 | suffix × position V = 0.1127 vs 0.0224 control; solver NOT VALIDATED (token accuracy 0.035 vs 0.60) so C3 did not run; S_dep 0.180 bits vs Latin 0.032; line-final -dy not replicated as stated |
| 3 | A2 A3 B3 B5 C4 C5 | 11 documented Kircher-chain pieces; marginalia German, northern-French month forms; repeated labels NOT above chance; 183/188 section words replicate in IT; feature battery undecided; Schwartz procedure fails S_dep |
| 4 | A4 B4 B7 C6 D3 D4 | 25 archive pointers (5 direct); register token overlap below chance (p = 0.0001); paragraph-initial gallows OR 48.5; 3/3 strong findings robust in IT and GC; page-order reordering not supported; text features recover Currier A/B (ARI 0.857), not Davis's 5 hands |
| 5 | A5 B8 B9 C7 D2 D5 | 39/39 packet checks pass; adjacent dependence class-driven and local (C = 2.66); no paragraph chaining; no cipher/generator family matches the anomaly profile; no ink anomalies at this sensitivity; pre-registered pen-pilot protocol and power |
| 6 | B10 D6 F0 X1 X2 X3 | lines not metrical (CV 0.410 vs hexameter 0.080); full-resolution audit changes no D2 verdict; decision matrix: 0 families established, 0 refuted; refill NOT identifiable in general (12/12 predictions); ink bound M ≤ (n+1)C replicated on 7,500 pairs; pause inversion partially identifiable |
| 7 | E4 G1 G2 G3 P1 | power map of decisive tests; within-line dependence NOT position-mediated (share 0.95, Latin 0.69); suffix transition matrix indistinguishable from shuffle; positional null refuted (residual 0.1758 bits, 17× margin); Codex package merge-ready |
| 8 | A6 D7 H1 H2 H3 T | "other Voynich" = Rohonc Codex; f116v readings tabulated; line filling explains almost none (V 0.017-0.026 vs 0.113); length explains 14%; GC replicates G1/G3; S_dep survives every glyph-inventory audit |
| 9 | Q1 Q2 | 84 repo questions mapped: 5 addressed, 47 partial, 32 not; 0 issues ever, 9 PRs |
| 10 | P-HMM P-MZ Q24 Q38 Q41 Q57 | HMM gain cipher-like at glyph level; I_MZ high but a language-free topic model reaches 0.208; f56r cuts not significant; stable sign competence +0.396; free rearrangement fails; multi-spelling stays open |
| 11 | P-17SIG Q10 Q11 Q27 TH80 | 1/17 signatures robustly discriminative; 5/13 unit definitions keep the block pattern; inscriptions negative; MAP row contradicted by a random-row control; 80% pen bar not achievable or calibrated |
| 12 | P-HIST P-POSKEY P-SUPERUNI Q17 Q22 Q65 | historical percentiles 0 / 100 / 100 (h2, within-line MI, position NMI); position-dependent key negative; super-unicity fails at w = 6; space identifies optional substitutions; repeated dose: only E2/E3; 5,964 palaeographic candidate loci |
| 13 | Q13 Q14 Q15 Q16 Q19 Q23 | contact marks not recovered (no class-B positive control); stacking inconclusive; quire-mark 3 stroke shared across photos; no reclame pair in 3 transcriptions; Davis expansions NOT supported; fragment table cannot restore a plaintext |
| 14 | Q05 Q28 Q29 Q32 Q48 Q51 | ring-order rules cannot reject same-connection decoys; anticipation refuted as sufficient; descender gate fails coverage (66.7%); no true absence control for glyph spotting; 6,048 admissible tables; junction calibration exact |
| 15 | Q01 Q02 Q06 Q07 Q52 Q54 | bench requirements quantified; pause proportionalities exact; decoy ladder 27/29 predictions; 0 contemporary first-hand witnesses; f106r initials audited; HMM segmentation fails its positive control |
| 16 | Q08 Q09 Q12 Q18 Q20 | line-final power only 0.32; only held-out prediction counts; no reserved-space alignment (Z = 0.049); space above first line SUPPORTED (p = 0.00005 in ZL and IT); circle table not selective |
| 17 | Q21 Q25 Q26 Q30 Q31 Q33 | zodiac weight constraint not instantiated; figure vocabulary not identifiable; ~96 effective generator rows; assembly test only for one class; ee/dy not hand or space; line end is a real register (V = 0.244) |
| 18 | Q34 Q35 Q36 Q37 Q39 Q40 | inflections need an external anchor; stroke grouping not closable; S127 anagram hypothesis refuted; key transfer fails; length dominates the Hebrew distance; mark mechanism closed negatively |
| 19 | Q42 Q43 Q44 Q45 Q46 Q47 | 2016 Hebrew entry identified, anagram-free prediction at chance; lengths-only lead cannot become a reading; f103r phase not supported; independent reading BLOCKED; 0/3 restart conditions; S89 conditions not met |
| 20 | Q49 Q50 Q53 Q56 Q58 Q59 | reopening gate unified; okchdy blocked (no third occurrence); Italian control underpowered; page paths not decidable; order-free content is observationally nested; no word tied to green share or drawing size |
| 21 | Q60 Q61 Q62 Q63 Q64 Q69 | label-object no claim; zodiac ring only affects label length; extra fabrication gestures condemned; spaces best segmented (F1 0.78 vs 0.65); resource scaling all negative; no decisive progress from text alone |

## 5. Top 5

Ranked in `TOP5.md`: (1) within-line glyph dependency (0.180 bits, 5.7× Latin, 3 transcriptions, all audits); (2) the line-final position register (V = 0.1127 vs 0.0224 control, IT rho 0.988, GC replicates); (3) stable repeated-sign identity (competence +0.396 ZL / +0.401 IT / +0.267 GC vs Hebrew +0.130); (4) the S127 anagram hypothesis refuted with a calibrated witness across 3 editions; (5) section-specific vocabularies (183/188 replicated in IT, 199 significant in GC). Honourable mentions: Davis expansions not supported, Schwartz procedure negative, 80% pen bar not achievable, refill non-identifiability, paragraph-initial gallows OR 48.5.

## 6. Limitations

- Gain indexes are not commensurable across workstreams (bits, OR, V, accuracy, shares). The CSV keeps each index with its own control; no cross-workstream composite was computed.
- One headline row per workstream: secondary results (and multi-endpoint workstreams such as Q22) are compressed; the full detail is in the wave reports.
- The classification (controls, replication) is a documented judgment made from each report's own statements; borderline cases were classified conservatively (e.g. B7's Latin comparison counted as a null-only control).
- Two folders have no REPORT.md and are not rows: `wave7/d7-f116v` (retried in wave8) and `wave11/p-position-key-solver` (retried in wave12).
- Nothing here assigns a meaning to any Voynich word, and no family of hypotheses is established or refuted by this ledger.

## 7. Files

- `data/contributions.csv` - the ledger, 117 rows, columns wave, id, question, metric, value, control, gain, source file.
- `data/workstream_classification.csv` - per-workstream pre-registration / controls / replication.
- `data/aggregates.json` - aggregate counts.
- `TOP5.md` - ranked top 5 with full paragraphs.
- `build_ledger.py`, `extract_digests.py` - reproducible pipeline; working digests under `work/`.
