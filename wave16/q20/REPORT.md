# Q20 - Closing the circle-presence association and the line-level hand check

Workstream Q20 of the Voynich assault. Folder: `wave16/q20/`. Date: 2026-12-16.
Both analyses were pre-registered in `PRE-REGISTRATION.md` before any count
was computed. Raw results: `data/t1_circles.json`, `data/t2_lines.json`.

## Résumé (français)

**Question.** L'étude 143 du dépôt Codex a cherché une table de mots (astres et
tempéraments d'un manuel de santé) dans les textes circulaires des dix signes du
Voynich par simple cooccurrence, puis demandé de fermer cette association et
proposé, comme vérification séparée, l'attribution de lignes d'un même feuillet
à des mains différentes. **Source.** alxbouchard/voynich-research,
`research/2026-12-15-astres-et-humeurs/`, entrée Q20 de `docs/PISTES.md`.
**Données.** Les loci circulaires (`@C*`) des pages f70v-f73v dans ZL3b et
IT2a, et 3 966 lignes de texte ZL étiquetées par main (`$H`). **Méthode.**
Pré-enregistrement : audit de sélectivité par décompte exact des 80 640
réattributions d'inventaires de signes, puis test de voisinage ligne à ligne
avec permutation des étiquettes de main entre pages. **Résultats.** La table AT
reste réalisable dans 68 256 / 80 640 réattributions (84,6 %), contre une
médiane de 93,2 % pour des tables aléatoires de mêmes tailles (5e centile
77,6 %) : l'association n'est pas sélective. Le rôle T_fle n'a qu'un candidat,
`oteos`, mot présent dans 9 des 10 signes. La variante exclusive échoue partout
(0 / 80 640). Au niveau des lignes, la main est retrouvée par plus proche
voisin à 67,5 % à langue égale (hasard 32,6 %, p = 0,002), mais le feuillet
f72r n'a que 10 lignes exploitables et son taux de voisins d'une autre main
(0,6) reste sous la moyenne des autres pages de main 4 (0,82) et sous le seuil
pré-enregistré (95e centile = 1,0) : aucune ligne ne peut lui être attribuée à
une autre main à partir du texte. **Limites.** Les étiquettes de main sont
confondues avec la langue de Currier et la section ; le test de feuillet est
sans puissance à n = 10. **Prochain test.** Appliquer le même test à un
feuillet d'au moins 30 lignes et obtenir une annotation paléographique
indépendante des 10 lignes de f72r.

## Question and source

Q20 as recorded in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`docs/PISTES.md` ("Après l'étude 143", 2026-12-15, repo state *open*):

> S143: close the circle-presence association; attributing lines of one folio
> to different hands offers a separate graphical verification.

The source study (Codex repo, `research/2026-12-15-astres-et-humeurs/`) asked
whether the recurring words of a real XVth-c. health manual (Penn LJS 463 and
Heidelberg cpg 291: a word per planetary image, per planetary affinity at the
end of each zodiac notice, and per temperament) can be matched to words
repeated across Voynich zodiac circular texts. Its main table AT requires five
distinct Voynich words, each present in every sign of a role's sign set:

| Role | Required signs | Size |
|---|---|---|
| T_fle (phlegmatic) | CA, LE, SC, PI | 4 |
| T_mel (melancholic) | TA, GE, VI | 3 |
| A_luna | AR, CA, SC | 3 |
| A_merc | GE, SA | 2 |
| A_venus | TA, LI | 2 |

The study's own conclusion was that the fit is very weak - "Je ferme cette
piste de dictionnaire par simple cooccurrence sur les signes" - and that any
continuation would need "une contrainte externe sur la fonction et
l'emplacement du texte". Q20 asks us to close the association and to examine
the proposed separate graphical verification.

Our relevant earlier wave: `wave4/d4-scribes` (page-level text clustering:
2 robust groups = Currier A/B, ARI 0.857; no reliable 5-hand structure, k=6
split-half ARI 0.441). Its pre-registered follow-up - line-level clustering
within one language - is exactly the second half of Q20.

## Data

- `ZL3b-n.txt` (EVA, ZL 3b) and `IT2a-n.txt` (EVA-T) from the shared
  read-only corpus. Circular loci only (IVTFF code kind `C`, e.g. `@Cc`):
  **84 ZL and 71 IT lines** on f70v1, f70v2, f71r, f71v, f72r1-3, f72v1-3,
  f73r, f73v. Figure legends, radial text and Latin-alphabet material are
  excluded. The ZL reader is local because the D4 parser drops text lines whose
  body starts with an inline comment - every ZL circular line starts with a
  `<!HH:MM>` timestamp.
- Sign -> panels map verbatim from the Codex `notices.csv` (see
  `data/SOURCES.md`). Ten signs: AR, TA, GE, CA, LE, VI, LI, SC, SA, PI.
- For T2: all ZL text lines with >= 4 cleaned tokens from pages carrying a
  `$H` hand label of the IVTFF header: **3 966 lines on 224 pages** (H1 113
  pages, H2 46, H3 31, H4 27, H5 7). The hand labels are used only as an
  evaluation target in T2; T1 uses no hand information.

## Methods (summary; full detail in PRE-REGISTRATION.md)

**T1.** A word is "present in sign s" if it occurs in the circular text of any
panel of s. Primary model: presence in both editions (joint strict); secondary:
each edition alone. At the identity assignment we count candidate words per
role and the exact number of complete AT tables (injective assignments, via
partition Mobius inversion). We then enumerate all **2! x 8! = 80 640**
reallocations of sign inventories (names swapped among the two double signs
AR, TA and among the eight single signs) and count those that still admit a
system of distinct representatives (SDR). Controls: the exclusive variant (a
word must appear in exactly the required signs), the 5! local permutation of
the five f72 signs, and 200 random role-set tables of the same sizes evaluated
on 500 sampled reallocations.

**T2.** Per-line features (13): character-bigram conditional entropy, mean word
length, TTR, and the fractions of the 10 most frequent 2-character suffixes.
Leave-one-page-out nearest-neighbour tests; the null permutes `$H` labels
across pages (500 permutations). Pre-chosen folio: f72r (three panels, 10 usable
lines, all `$H=4`).

## Results

### T1 - the circle-presence association is not selective

Joint vocabulary: 730 word types; per sign 35 (LE) to 99 (TA) words present in
both editions.

At the identity assignment (joint model):

| Role | Candidate words |
|---|---|
| T_fle | **1**: `oteos` |
| T_mel | 9: aiin, al, ar, cheol, okal, okeey, otaiin, oteos, otey |
| A_luna | 4: al, ar, oteey, oteos |
| A_merc | 6: air, ar, chey, chy, otey, otoar |
| A_venus | 7: aiin, cheedy, otar, oteey, oteos, otey, oto |

Complete AT tables at identity: **624**. `oteos` occurs in **9 of the 10
signs in both editions** (all but SA); only three ZL words reach 9 or more
signs (`ar` 10, `aiin` 9, `oteos` 9) and `oteos` is first in IT. The T_fle
role is therefore filled by one of the most widespread words of the corpus -
by construction, not by a semantic link.

Reallocation counts (80 640 per model):

| Model | Reallocations keeping a solution | Fraction |
|---|---:|---:|
| Joint strict | 68 256 | **84.6 %** |
| ZL only | 80 640 | 100 % |
| IT only | 70 272 | 87.1 % |
| Codex study (its own extraction/model) | 49 488 | 61.4 % |

Random role-set control (same sizes 4,3,3,2,2): median **93.2 %**, 5th
percentile 77.6 %, 95th percentile 99.8 %, range 69.6-100 %. AT's 84.6 % lies
between the 5th percentile and the median: **it is an ordinary value for an
arbitrary table of these sizes**. The ZL-only result (100 %) shows that with
this corpus the test is vacuous in that edition.

Exclusive variant: **0 complete tables, 0/80 640** reallocations. The version
in which each word must appear only in its role's signs fails outright.

Local f72 control (5! = 120): **120/120** reallocations keep a solution (Codex:
96/120 - their model is stricter), and in **60/120** the association T_fle =
`oteos` is forced (every complete table uses it, and `oteos` is not even a
candidate for another role) - the same 60/120 count as the Codex diagnostic,
despite the other differences.

**Decision (pre-registered rule: selective only if below the random 5th
percentile AND below 25 %): non-selective.** The association is closed as an
evidential route.

### T2 - line-level hand attribution

Page-level baseline (mean features, leave-one-page-out nearest centroid):
accuracy **0.705** versus a permutation null of mean 0.188 (95th percentile
0.268, p = 0.005). Hand labels are strongly recoverable from page aggregates -
but hand is collinear with Currier language and section (H1-3 on A pages,
H4-5 on B pages), so this is not an independent hand signal.

Line level (nearest neighbour among lines of other pages):

| NN set | Same-hand rate | Null mean | Null 95th pct | p |
|---|---:|---:|---:|---:|
| All lines | 0.488 | 0.329 | 0.365 | 0.002 |
| Same Currier language | **0.675** | 0.326 | 0.364 | 0.002 |

The pre-registered signal criterion (above the null 95th percentile and at
least 10 points above chance) is met within the same language (+34.9 points).

f72r (pre-chosen folio, 10 lines): foreign-hand nearest-neighbour rate
**0.60**. Other hand-4 pages (n = 24): mean 0.82, 95th percentile **1.0**,
range 0-1. f72r is not flagged as heterogeneous - it is below the mean.

**Power.** Since the 95th percentile of the comparison distribution is 1.0 and
the statistic is bounded by 1.0, no mixture of foreign-hand lines can exceed
the threshold: the minimal detectable injected fraction does not exist (power
0 for every q <= 1). With 10 usable lines the pre-registered folio test has no
power, whatever the true mixture.

## Verdict on Q20

- **Circle-presence association: CLOSED.** Independently of the Codex study,
  and with a different extraction, the AT table survives in 84.6 % of all sign
  reallocations - no better than an arbitrary table of the same sizes (median
  93.2 %) - and the exclusive version is impossible. The T_fle role is filled
  by `oteos`, a word present in 9/10 signs. The association carries essentially
  no information about sign meaning. Reopening would require what the source
  study itself names: an **external constraint on the function and placement**
  of the text (a documented correspondence that predicts positions or
  contexts, not mere presence), or a passage whose content is independently
  known.
- **Line-level hand verification: NOT CLOSED from text.** Text lines do carry
  hand-linked signal in this corpus (0.675 vs 0.326 within a language), but the
  specific question - attributing lines of one folio to different hands - is
  undecidable from the transcription alone: f72r has only 10 usable lines, the
  pre-registered threshold is unattainable (1.0), and hand labels are confounded
  with language and section. **What is missing:** line-resolved images with an
  independent palaeographic annotation (or a folio with >= 30 lines to give the
  text test any power). This is precisely the "separate graphical verification"
  the source asks for; it cannot be done with text statistics.

## Limitations

- T1's joint model differs from the Codex model (their handling of opaque
  fields and of the two editions gives 61.4 % where we get 84.6 %, and 96/120
  where we get 120/120). Both extractions agree on the conclusion; the exact
  fractions are model-dependent.
- The sign -> panel map and the AT role definitions are taken from the Codex
  study's manual inputs; they are not independently re-read here.
- T2's hand labels are the IVTFF `$H` values (Davis's attribution as an input
  tag), not an independent re-attribution. Line-level "hand" signal may reflect
  register and section rather than scribal identity.
- The f72r comparison distribution includes very short hand-4 pages, which is
  why it spans 0-1; a line-count-stratified comparison would be better powered
  but was not pre-registered.
- No image-based handwriting analysis was performed; no new reading of any
  sign is proposed.

## Next test

1. T1 is closed; only an external constraint (documented sign-function system
   with positional predictions) would justify reopening.
2. T2: repeat the line-level pipeline on a folio with at least 30 lines (e.g.
   a pharmaceutical folio), stratify the hand-4 comparison by line count, and
   request an independent palaeographic annotation of f72r's 10 lines as the
   graphical verification the source study asks for.

## Files

- `PRE-REGISTRATION.md` - thresholds and decision rules written before results.
- `REPORT.md` - this report.
- `src/ivtff.py` - shared IVTFF cleaning rules (copied from wave4/d4-scribes).
- `src/q20_circles.py` - T1 (circular corpus, SDR counting, controls).
- `src/q20_lines.py` - T2 (line features, NN tests, permutation nulls, f72r).
- `data/t1_circles.json`, `data/t2_lines.json` - raw results.
- `data/SOURCES.md` - fetched URLs, local transcriptions, sign -> panels map.
