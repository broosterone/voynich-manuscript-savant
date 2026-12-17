# REPORT - Q44: intercalary cycle or regular spacing in the red centres of f103r

Workstream Q44, project *Voynich assault*, 2026-12-17. Folder: `wave19/q44/`.
Companions: `PRE-REGISTRATION.md`, `src/analysis.py`, `data/f103r_stars.csv`, `data/results.json`,
`data/analysis_log.txt`, `data/centres.csv` (Codex), `data/f103r_yale_1006254.jpg` (Yale IIIF).

**Résumé (français).** *Question :* peut-on départager le cycle intercalaire et l'espacement régulier
pour les sept centres rouges de f103r, avec des données extérieures aux couleurs et des positions
prédites avant d'être choisies (Q44, docs/PISTES.md après l'étude 112) ? *Sources :* l'étude 111
`rouge-et-lune` (RAPPORT, INVENTAIRE, METHODS, centres.csv), l'étude 110 `degrés-et-astres`, notre vague
`wave1/b2-zodiac`. *Données :* les 19 étoiles marginales de f103r (ZL3b : 19 commentaires de forme ;
coordonnées lues par l'étude 111 sur le scan Yale 1006254, même empreinte sha256), le texte des 54 lignes,
et les 304 autres étoiles de 22 pages. *Méthode :* pré-enregistrement des essais de phase (ordre d'écriture,
espacement physique, forme, texte, report entre pages) puis calcul exact. *Résultats :* l'ensemble rouge
est exactement une rotation du jeu métonique, qui est aussi exactement l'ensemble le plus régulièrement
espacé : **les deux explications font la même prédiction de positions** (19 vecteurs sur 50 388). Aucune
donnée extérieure ne fixe la phase : ordre d'écriture 3/7 (p = 0,47), espacement en y rang 9/19 (p = 0,47),
points de l'étoile p = 0,15, longueur des paragraphes p = 0,34, mots p = 0,43 ; le report du cycle entre
pages est rejeté (144 erreurs contre 32 pour l'alternance). *Limite décisive :* avec une phase libre, un
seul feuillet ne peut jamais donner p < 1/19 = 0,053 ; Q44 n'est donc pas clôturable sans indicateur de
phase indépendant, qui n'existe pas dans les données connues. *Prochain essai :* pré-enregistré pour un
second feuillet à étoiles appariées ou une clé contemporaine.

## 1. Question

Q44, from `docs/PISTES.md` (after study 112) and `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`:

> Distinguish the intercalary-cycle and regular-spacing explanations of the red centres of f103r
> using data external to the colours, predicting positions before choosing them.

The Codex study 111 (`research/2026-12-14-rouge-et-lune/`) counted 19 margin stars on f103r, seven with
red centres at ranks 1, 4, 6, 9, 12, 14, 17 from the top, noted that the vector equals the Metonic
intercalation set {3,6,8,11,14,17,19} up to rotation, and found that the cycle does not continue on the
other star pages. It explicitly left the two explanations tied and asked for a second, external anchor.
This report attempts that closure.

## 2. Sources read

- Codex: `docs/PISTES.md` (Q44 entry), `research/2026-12-14-rouge-et-lune/` RAPPORT.md, INVENTAIRE.md,
  METHODS.md, PROTOCOLE.md, CONTROLE.md, `resultats/03-centres/centres.csv`,
  `resultats/01-sources/images.csv`; `research/2026-12-14-degres-et-astres/RAPPORT.md` (the three decan
  contradictions the entry cites).
- Ours: `wave1/b2-zodiac/REPORT.md` - it tests zodiac month labels and token recurrence on f70v2-f73v
  and does not bear on the red centres of f103r. The `partial` status recorded for Q44 in the map
  therefore overstated our coverage; this report supplies the missing test.
- Shared data: `ZL3b-n.txt`, `manifest.json`.

## 3. Data

The 19 f103r stars, in ZL document order (loci 1, 5, 8, 9, 13, 16, 18, 21, 24, 27, 30, 33, 35, 37, 40,
42, 44, 48, 52), were assembled in `data/f103r_stars.csv` with, per star: the Codex centre coordinates
(x, y) on the Yale IIIF scan, the visual colour, the ZL shape comment (points, dark/light wording), and
the text between this star and the next (lines, words, characters).

- Colour vector (top to bottom): `RCCRCRCCRCCRCRCCRCC`; red ranks {1,4,6,9,12,14,17}.
- ZL's own dark/light wording agrees with the red vector on all 19 stars (Dark or Darkish exactly for
  the seven reds), so the colour vector does not rest on a single reader.
- Point counts: 7, 8, 8, 6, 8, 8, 7, 7, 7, 7, 8, 7, 7, 7, 8, 7, 7, 8, 8.
- Star coordinates were spot-checked against dark-ink components of the scan: the seven red centres are
  at y = 271, 662, 1026, 1463, 1952, 2183, 2577, matching the Codex table within a few pixels.

No colour was re-read here; all tests are conditional on the Codex vector.

## 4. Method

`PRE-REGISTRATION.md` was written before any registered statistic. Summary:

- **E0** (mathematical): enumerate all C(19,7) = 50 388 vectors; compare the maximally even ones (quota
  condition on every circular interval), the rotations of the Metonic set and the rotations of the
  observed set.
- **T1**: calendar phase fixed by writing order (year 1 = top star); one-sided exact test over the 19
  rotations, alpha 0.05.
- **T2**: physical-spacing phase. T2a ranks the observed phase by RMS deviation from equal spacing in y
  among the 19 rotations; T2b checks whether the observed set is the y-optimal 7-subset of all 50 388;
  T2c repeats T2a in text-line space. Control C1 permutes the y values 10 000 times.
- **T3**: association between the number of star points and red status (Fisher exact, alpha 0.05).
- **T4**: association between paragraph length or word count and red status (Mann-Whitney exact,
  Bonferroni alpha 0.025).
- **T5**: cross-page continuation: total colour mismatches for one continuous Metonic phase, for a
  per-page reset, and for alternation, over the 304 stars of the 22 other pages.
- **T6**: descriptive likelihood of the red count k = 7 on n = 19 under three rules.

## 5. Results

### E0 - the two explanations are the same object

| Family | Count |
|---|---:|
| all 7-subsets of 19 | 50 388 |
| maximally even (quota) | **19** |
| rotations of the Metonic set | **19** |
| rotations of the observed set | **19** |

The three families are identical. The probability that a random 7-subset is maximally even is
19/50 388 = 3.8e-4. But both rival explanations *generate* maximally even sets by construction: the
Metonic intercalation is quasi-regular, and an even-spacing painter produces exactly this family. The
striking pattern therefore supports neither side; **positions can only be distinguished by the phase**,
the choice of which star is year 1.

### T1 - writing-order calendar phase

| Statistic | Value |
|---|---:|
| matches of observed with Metonic, year 1 at top | 3 / 7 |
| null distribution of matches over 19 rotations | 0,0,0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7 |
| one-sided p | 0.474 |
| positive control (observed := Metonic) | 7, p = 1/19 |

No support for the conventional phase. The observed value 3 is almost the expectation of a random
phase (7x7/19 = 2.58). Secondary and **post hoc**, reading upward gives 6/7 (p = 0.158); a free phase
always gives 7/7 and is not evidence.

### T2 - physical-spacing phase

| Test | Result |
|---|---|
| T2a RMS(observed) | 50.70, rank 9/19, p = 0.474 |
| T2a best rotation | {2,5,8,10,13,16,18}, RMS 18.16 |
| T2b y-optimal 7-subset of all 50 388 | {1,3,5,7,9,11,13} (pure alternation), RMS 12.88 |
| T2b observed | not the optimum; 1.0 percentile of RMS |
| T2c line-space | rank 13/19, p = 0.684 |
| C1 permuted geometry | mean rank 9.98 (uniform: 10), P(rank = 1) = 0.051 |

The observed phase is not the one that makes the marks evenly spaced along the margin. The 1 %
percentile of T2b is explained by the rank-evenness that both hypotheses already share (the y
coordinates increase roughly with rank); the fair conditional test is T2a, and it is null. The
calendar's phase is typical, the spacing phase is not chosen. Pure alternation, not the observed
set, is the most y-even 7-subset.

### T3 - star shape

Two-way table (points 7 vs 8, excluding the single 6-point star): [[5, 1], [5, 7]]; Fisher two-sided
p = 0.152. Mean points red 7.00 vs clear 7.58; permutation p = 0.056; Spearman(points, rank)
rho = 0.048, p = 0.846. No shape anchor (and no shape effect to explain either).

### T4 - text structure

| Feature | Red mean | Clear mean | U | exact p |
|---|---:|---:|---:|---:|
| lines per unit | 3.14 | 2.67 | 54.5 | 0.340 |
| words per unit | 31.7 | 25.8 | 52.0 | 0.432 |

No association at Bonferroni alpha 0.025. The text after a red star is slightly longer, but well
within chance with 7 red units.

### T5 - continuation on other pages

304 stars on 22 pages (excluding f103r), 19 phases, both directions:

| Model | Colour mismatches |
|---|---:|
| one continuous Metonic phase, best of 19 phases and two directions | 144 |
| phase reset at each page | 98 |
| strict alternation, free start per page | **32** |

The multi-page calendar is rejected by the pre-registered rule (both > 2 x alternation). 17 of the
22 other pages match alternation exactly. Only two pages have 19 stars: f103r (7 red) and f111v
(10 red, strict alternation).

### T6 - the red count

| Rule | P(k = 7 on n = 19) |
|---|---:|
| quire alternation (the dominant habit) | 0 |
| spacing with k free and uniform on 1..18 | 0.056 |
| Metonic cycle with one star per year | 1 |

The count 7 is the one quantitative point that the calendar explains and the alternation habit does
not. It is not a proof: the prior over k under a spacing rule is a choice, and the 19-star count
itself is imposed by the text (19 paragraph units), not by a designer.

## 6. What this establishes

1. **Equivalence theorem (E0).** On 19 positions with 7 marks, the Metonic intercalary set and the
   maximally-even spacing set are the same 19 vectors. "Intercalary cycle" and "regular spacing" are
   not two geometric predictions but two *mechanisms* for choosing one phase out of 19.
2. **A power ceiling.** Any test that leaves the phase free is a test over 19 equally likely
   rotations; its smallest possible p-value is 1/19 = 0.0526 > 0.05. No single-page positional test -
   ours or anyone's - can close Q44 at the 5 % level. This is arithmetic, not an empirical accident.
3. **Every available external anchor is null.** Writing order (p = 0.47), physical spacing (rank 9/19),
   line spacing (rank 13/19), star shape (p = 0.15), paragraph length (p = 0.34), word count
   (p = 0.43). The only successful anchor would have to fix the phase a priori, and none does.
4. **Cross-page continuation is rejected** (144/98 errors against 32 for alternation; 17/22 pages
   alternate exactly). A calendar shared by the quire's star rows does not exist.

## 7. What is missing, and why no further progress from text alone

The missing datum is an **independent phase indicator**: something that says which of the 19 stars
is year 1 without using the red marks themselves. Candidates and their status:

- a dated or numbered label on the row - none exists on f103r;
- a moon phase or planet tied to the row - none on this page;
- a second copy of the diagram with a different red subset sharing the phase - no page continues
  the cycle (T5);
- a documented computus convention - the golden number depends on the year, and over the vellum
  interval 1404-1438 every one of the 19 phases occurs, so no unique phase is predicted;
- pigment or stroke analysis - it could show whether the red was applied in a separate deliberate
  pass, but not which year is which.

The text cannot supply the anchor: it offers only structural features (lengths, repetitions), all
tested exactly here with no association, and no word has a verified meaning, so no semantic or
numerical content can be read from it. Until an external phase indicator appears, the two
explanations remain observationally equivalent on this page, and the choice reduces to prior
plausibility: a scribe deliberately drawing a 19-year calendar, or a decorative habit of red dots
(which elsewhere in the quire is simple alternation). The honest statement is that f103r is
consistent with both, and the red count 7 is the only quantitative point in favour of the calendar.

## 8. Limits

- The colour vector is from AI readers of the Yale JPEGs, with ZL's independent wording agreeing;
  no blind human reading and no pigment identification exist.
- Coordinates are Codex AI readings; local pixel checks agree within a few pixels, but the star
  extents are not usable as independent variables (the red disc itself changes both the dark-only
  and the total-ink extents).
- Phase tests assume a uniform phase under the calendar hypothesis. If a specific convention we do
  not know fixed it, the conclusions could change - that is precisely the missing datum.
- The 19-star count is text-driven (19 paragraph units); the coincidence with the 19-year cycle is
  not a design choice unless paragraph breaks were adjusted.
- 23 pages are inventoried; folios f109-f110 are missing and binding order is uncertain.
- The scan also shows a large red mass in the top-right text area of f103r, separate from the star row
  (roughly x 1800-2250, y 210-630; median RGB about 152/108/79). It was not identified, is colour data
  like the centres, and enters no test.

## 9. Next test (pre-registered form)

If a source gives a second, phase-bearing copy of the row (a different red subset on a page of the
same quire, or a dated computus table tied to the manuscript), test continuation with the T5
machinery before any interpretation. If multispectral imaging becomes available, test whether the
red centres were applied in one pass separate from the star ink; a negative result would weaken the
deliberate-calendar reading, a positive one would not fix the phase.

## 10. Files

- `PRE-REGISTRATION.md` - registered tests, thresholds, controls, power note.
- `src/analysis.py` - E0, T1-T6, C1; regenerates every number.
- `data/f103r_stars.csv` - 19 stars: rank, x, y, colour, ZL locus and shape, text features.
- `data/results.json`, `data/analysis_log.txt` - outputs.
- `data/centres.csv` - Codex centre table (23 pages).
- `data/f103r_yale_1006254.jpg` - Yale IIIF scan, sha256 `28a65644...b167beda`.
- `data/INVENTAIRE.md`, `data/RAPPORT_111.md`, `data/METHODS_111.md`, `data/PROTOCOLE_111.md`,
  `data/CONTROLE_111.md`, `data/RAPPORT_112_degrés.md` - Codex sources fetched for this workstream.
