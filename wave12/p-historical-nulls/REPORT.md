# P historical nulls - a hardened historical-corpus null suite

Workstream P, wave 12. Folder: wave12/p-historical-nulls. Date: 2026-12-16.
Protocol fixed in advance in PRE-REGISTRATION.md; deviations are listed in
section 2.3 and were all decided before any statistic of the suite was seen.

## Résumé (français)

**Question** : où le texte du Voynich se place-t-il dans la distribution de
textes européens historiques naturels pour six statistiques jugées
inhabituelles dans les vagues précédentes ? **Source** : lacune identifiée
dans la PR #8 du dépôt Codex (voynich-research) et dans le backlog de la
vague 9. **Données** : ZL3b-n.txt complet (34 863 mots EVA, 4 130 lignes) et
11 échantillons historiques de exactement 34 863 mots - latin (Augustin,
César, Salluste), italien (Dante, Arioste, Boccace), allemand (Tucher,
Grimmelshausen, Reuter), tchèque (Bible de Kralice, Comenius) - tirés de
Project Gutenberg et de Wikisource. **Méthode** : normalisation identique,
six statistiques aux définitions gelées (h2, entropie des mots, IM
intra-ligne corrigée par permutations, couplage des bords, taux d'hapax, NMI
position-suffixe), comparaison pré-enregistrée par rang centile.
**Résultats** : le Voynich est hors de l'intervalle historique pour h2
(2,207 bit contre 2,830-3,286, centile 0), l'IM intra-ligne (0,184 contre
0,018-0,141, centile 100) et le NMI de position en lignes réenveloppées
(0,040 contre 0,003-0,007, centile 100) ; il est dans la queue haute pour les
hapax (0,680 contre 0,475-0,680, centile 91) et l'entropie des mots
(centile 64) ; mais son couplage des bords est le plus bas de tous (0,249
contre 0,513-1,263, centile 0), contrairement à la prédiction.
**Limites** : 11 textes, granularité du centile 1/11, segmentation EVA non
alphabétique, structure de lignes non manuscrite (le NMI de position dépend
du modèle de lignes : centile 73 avec les lignes sources). **Prochain test** :
transcriptions manuscrites fidèles aux lignes du XIVe-XVIe siècle.

## 1. Question and gap

Earlier waves compared the Voynich with Latin and Italian prose only
(wave2/e1: Caesar's Gallic Wars, Dante). PR #8 of the parallel Codex project
and the wave-9 backlog asked for a hardened historical-corpus null suite:
many historical European texts, matched in size, across more languages.
This workstream delivers it for Latin, Italian, German and Czech and places
the Voynich by percentile on six statistics: h2, word entropy, within-line
MI, edge coupling, hapax rate and position NMI.

The question is descriptive, not a decipherment: does the Voynich look like
a natural historical text on each statistic, or not?

## 2. Data

### 2.1 Voynich

- Primary: ZL3b-n.txt, all text lines (P metadata), EVA tokens matching
  [a-z]+ after removing apostrophes: **34,863 words in 4,130 lines**
  (mean 8.44 words/line). This is the size N used everywhere.
- Transcription sensitivity: IT2a-n.txt, **34,411 words** (same filter).
- GC2a-n.txt contains only 9,589 words (partial transcription) and cannot
  be size-matched; it is not used here.

### 2.2 Historical texts

Eleven samples, each truncated to its first N = 34,863 normalised words.

| id | language | work | author | date | source |
|---|---|---|---|---|---|
| latin_augustine | Latin | Confessiones | Augustine of Hippo | 397-400 | PG 33849 |
| latin_caesar | Latin | De Bello Gallico I-VIII | Julius Caesar | 58-49 BCE | PG 218 + 18837 |
| latin_sallust | Latin | Bellum Catilinarium et Jugurthinum | Sallust | 41 BCE | PG 7402 |
| italian_dante | Italian | La Divina Commedia | Dante Alighieri | c. 1308-1321 | PG 1000 |
| italian_ariosto | Italian | Orlando Furioso | Ludovico Ariosto | 1516/1532 | PG 3747 |
| italian_boccaccio | Italian | Il Comento alla Divina Commedia, vol. 1 | Giovanni Boccaccio | c. 1373 | PG 21424 |
| german_tucher | German | Baumeisterbuch der Stadt Nürnberg | Endres Tucher | 1464-1470 | PG 48689 |
| german_simplicissimus | German | Der abenteuerliche Simplicissimus | Grimmelshausen | 1668 | PG 55171 |
| german_schelmuffsky | German | Schelmuffskys Reisebeschreibung | Christian Reuter | 1696 | PG 22355 |
| czech_bible | Czech | Bible kralická (Genesis-Leviticus) | Kralice translators | 1579-1613 | cs.wikisource |
| czech_labyrint | Czech | Labyrint světa a ráj srdce | Jan Amos Komenský | 1631 | cs.wikisource |

Edition front matter is skipped by an explicit start marker (e.g. the first
"LIBER PRIMUS" of the Confessiones, "Canto I" of the Commedia). All texts
are continuous prose or narrative verse, one work per author, no
dictionaries or parallel translations.

### 2.3 Deviations from the pre-registration (all before results)

1. **Latin Descartes -> Sallust.** PG 23306 (Meditationes) yields only
   17,373 words after its start marker, below N. Sallust (PG 7402) is the
   next qualifying Latin work.
2. **Czech Dalimil dropped.** The Wikisource page "Dalimil" is a modern
   novel about the chronicler, not the medieval chronicle (its text is
   19th-20th-century prose). It was discarded on inspection.
3. **No third Czech text.** The alternative Wikisource works are containers
   whose text sits in nested subpages (the travelogue index has two
   subpages totalling 2 tokens); fetching them would need many more
   requests against a heavily rate-limited API (HTTP 429). Czech therefore
   contributes 2 samples, not 3.

The suite consequently has 11 historical samples: 3 Latin, 3 Italian,
3 German, 2 Czech.

## 3. Methods

### 3.1 Normalisation

Historical text: NFD, combining marks stripped, lowercase, non-letters to
spaces, folding of ß->ss, æ->ae, œ->oe, ø->o, đ/ð->d, þ->th, ł->l, ı->i,
ŋ->n. Words are over a-z. Voynich: IVTFF text lines, apostrophes removed,
[a-z]+ kept. Glyphs are EVA units for the Voynich (greedy longest match over
cth ckh cph cfh ch sh) and single letters for historical texts.

### 3.2 Line models

- **Primary**: every sample is rewrapped to the Voynich line-length sequence
  (the 4,130 ZL lengths, cycled). Line-length distribution and token count
  are then identical for all samples.
- **Secondary sensitivity**: the source's own line breaks.

h2, word entropy, edge coupling and hapax rate are line-independent (the
two variants give identical values); only within-line MI and position NMI
depend on the line model.

### 3.3 The six statistics (frozen definitions)

1. **h2** = H(g_{i+1} | g_i) over within-word adjacent glyph pairs, plug-in,
   bits.
2. **Word entropy** H(word) plug-in with Miller-Madow correction
   H + (V-1)/(2N ln 2).
3. **Within-line MI** Delta = MI(last glyph of w_i, first glyph of w_{i+1})
   for adjacent words in a line minus the mean over 199 within-line
   permutations (seed 20261216); p = (1 + #{null >= obs})/200.
4. **Edge coupling** Delta = length-bucket CMI(first glyph, last glyph) for
   words with >= 3 glyphs (buckets min(len, 8)) minus the within-bucket
   permutation mean (199 permutations).
5. **Hapax rate** = types with count 1 / V. Token share reported separately.
6. **Position NMI** = NMI(position class, suffix class) on lines with >= 5
   words; classes first/second/middle/penult/last. Primary suffix = final
   bigram (language-neutral); secondary = the EVA suffix list of waves 3-8.

### 3.4 Comparison rule

Percentile rank = (#{historical <= Voynich} + 0.5 #{equal}) / n. Labels:
**outside** = beyond the historical minimum or maximum; **tail** = among the
lowest or highest two; **inside** = otherwise. No p-value is claimed from
n = 11 texts. The permutation p-values of the MI statistics are all at the
floor 0.005 (199 permutations) for every text, so they only establish that
the effect is non-zero, not its size.

## 4. Results

### 4.1 Voynich versus the historical distribution (primary, rewrapped)

| statistic | Voynich | historical min | median | max | percentile | label | pre-registered direction | outcome |
|---|---|---|---|---|---|---|---|---|
| h2 (bits) | **2.2068** | 2.8298 | 3.0099 | 3.2862 | **0.0** | outside | below | confirmed |
| H_word_mm (bits) | **10.3606** | 9.0329 | 9.9874 | 11.1718 | **63.6** | inside | upper half | confirmed (not outside) |
| within-line MI Delta | **0.1838** | 0.0177 | 0.0479 | 0.1413 | **100.0** | outside | above | confirmed |
| edge coupling Delta | **0.2491** | 0.5132 | 0.6587 | 1.2628 | **0.0** | outside | above | **reversed** |
| hapax rate | **0.6801** | 0.4751 | 0.5792 | 0.6803 | **90.9** | tail | above | partial |
| position NMI (bigram) | **0.0396** | 0.0031 | 0.0053 | 0.0066 | **100.0** | outside | above median | confirmed |
| position NMI (EVA suffix) | **0.0147** | 0.0006 | 0.0011 | 0.0013 | **100.0** | outside | above median | confirmed |

IT (34,411 words) gives the same picture: h2 2.2152, H_word_mm 10.4284,
within-line MI 0.1695, edge 0.2414, hapax 0.6777, position NMI 0.0411
(bigram).

### 4.2 Per statistic

**h2 (conditional glyph entropy).** Voynich 2.207 bits, below every
historical text (range 2.830 Tucher - 3.286 Sallust; Latin 3.149-3.286,
Italian 2.982-3.010, German 2.830-2.920, Czech 3.225): 0.62 bits below the lowest
historical text. This confirms the low-entropy picture of earlier waves.

**Word entropy.** 10.361 bits, percentile 64: ordinary. Latin is higher
(10.87-11.17), Italian and Czech around 9.8-10.8, German lower
(9.03-10.20). The Voynich's rich vocabulary is not exceptional once
vocabulary size is compared at the same token count.

**Within-line MI.** 0.184 bits, above all 11 texts (max 0.141, Dante;
Italian 0.053-0.141, Latin 0.024-0.048, German 0.024-0.073, Czech
0.018-0.046). The earlier Latin-only contrast (0.180 vs 0.032) is
reproduced, and the full suite shows the Voynich is 30% above the closest
natural text (Dante) and 3.8-7.7x the Latin values.

**Edge coupling (the decisive negative).** Voynich 0.249 bits, below all
11 texts (min 0.513 Boccaccio; Italian 0.513-0.535, Latin 0.567-0.746,
Czech 0.659-0.908, German 0.889-1.263). The pre-registered prediction was
the opposite. This extends wave2/e1's "edge coupling is generic" result:
not only is the Voynich's edge coupling not anomalous, it is the weakest of
the whole set, roughly half the lowest natural-language value. The Voynich
does have non-zero edge coupling (permutation p = 0.005), but its magnitude
is unremarkable for a natural text and small for the EVA inventory.

**Hapax rate.** 0.680 type-based, percentile 91: high but not outside
(Augustine 0.6803 is marginally higher, difference 0.0002; Labyrint 0.667).
The token share of hapax words is 0.137, mid-range (Augustine 0.185,
Labyrint 0.171, Caesar 0.143, Sallust 0.140 vs Tucher 0.058). So the
Voynich's high type-hapax rate comes with an ordinary hapax token share:
many rare types but not unusually many rare tokens.

**Position NMI.** Under the primary rewrap model, 0.0396 against
0.0031-0.0066 - outside, 6x the maximum. This is, however, the statistic
most exposed to the line model: with the source line breaks the Voynich is
at percentile 72.7 for the bigram version (Dante 0.0567 and the Czech Bible
0.0625 are higher) and 90.9 for the EVA-suffix version. The Voynich is
above the historical median under both models, but "outside the range"
holds only under the rewrapped model. Verse texts (Dante, Ariosto) and
verse-like Bible lines have meaningful short lines, like the manuscript;
Gutenberg prose lines do not.

### 4.3 Per-language medians (primary)

| statistic | Latin | Italian | German | Czech | Voynich |
|---|---|---|---|---|---|
| h2 | 3.156 | 2.987 | 2.866 | 3.225 | 2.207 |
| H_word_mm | 10.996 | 9.850 | 9.363 | 10.386 | 10.361 |
| within-line MI | 0.031 | 0.110 | 0.066 | 0.032 | 0.184 |
| edge Delta | 0.632 | 0.523 | 1.155 | 0.783 | 0.249 |
| hapax rate | 0.591 | 0.576 | 0.532 | 0.605 | 0.680 |
| position NMI (bigram) | 0.0043 | 0.0036 | 0.0055 | 0.0063 | 0.0396 |

## 5. Discussion

- **Robust against the new null**: h2 (lowest of 12) and within-line MI
  (highest of 12) keep their earlier direction with a wide margin, across
  four languages and 11 texts. These two are the suite's hardened positives.
- **Refuted as an anomaly**: edge coupling. The Voynich is at the bottom,
  not the top, of the historical distribution. Any account that treats
  strong edge-glyph coupling as a Voynich peculiarity should be dropped;
  the opposite observation (weak edge coupling) is the one needing an
  explanation.
- **Ordinary**: word entropy, hapax rate (type-based high but shared with
  Augustine; token share ordinary).
- **Line-model dependent**: position NMI. It is clearly high under matched
  line lengths and only moderately high with source lines. It should not be
  quoted as "6x natural language" without the line caveat.
- No statement about meaning, language or cipher follows from this suite.

## 6. Limitations

1. n = 11 texts (2 Czech): percentile granularity 1/11; language-level
   statements rest on 2-3 texts.
2. EVA glyphs are not letters; the Voynich h2 uses a multi-character
   segmentation while historical h2 uses single letters. This affects h2
   and edge coupling most.
3. Modern editions, modernised orthography and accent stripping change
   word identity (especially Czech and German); the same filter is applied
   to all texts, including the Voynich.
4. Rewrapped lines are not manuscript lines; position NMI is the statistic
   most sensitive to this (section 4.2).
5. Genre heterogeneity (commentary, chronicle, verse, Bible) widens the
   historical distribution, making "outside" conservative and "inside"
   permissive.
6. The permutation p-values are at the 0.005 floor and say nothing about
   effect size; the percentiles are descriptive.

## 7. Next tests

1. Line-faithful transcriptions of 14th-16th century Latin/Italian/German
   manuscripts (not modern editions) to remove the line-model caveat.
2. Match each historical text to the Voynich's Currier A/B and section
   proportions.
3. Extend the suite with cipher and generator texts scored by the same six
   statistics, to see whether any known generation process lands at the
   Voynich's (low h2, high within-line MI, low edge coupling) corner.
4. Add a third Czech text once the Wikisource API rate limit allows a
   batched, recursive fetch.

## 8. Files and reproducibility

- PRE-REGISTRATION.md - protocol and predictions, written before results.
- src/ - wstext.py, fetch_wikisource_cs.py, corpus.py, metrics.py,
  run_suite.py, summarize.py, inventory_catalog.py.
- data/raw/ - Gutenberg texts (pg<ID>.txt) and cleaned Wikisource texts.
- results/metrics.json, results/metrics.csv - all per-corpus values.
- results/percentiles.json - percentile placements.

Run: python3 src/run_suite.py && python3 src/summarize.py (after the
raw texts are in data/raw).
