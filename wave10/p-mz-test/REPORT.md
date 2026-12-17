# P MZ test - Montemurro-Zanette semantic information on the Voynich text and controls

Workstream P, wave 10, 2026-12-16. Folder: wave10/p-mz-test/.
Project: Voynich assault (Beinecke MS 408). No decipherment is claimed.
Pre-registered protocol: [PRE-REGISTRATION.md](PRE-REGISTRATION.md) (written before any I_MZ was computed).

## Résumé (français)

Nous réimplémentons l'information sémantique de Montemurro-Zanette
`I_MZ(w) = H_rand(w) - H_obs(w)` - le déficit d'entropie de la distribution d'un mot
sur des segments de texte par rapport à un placement aléatoire (loi
hypergéométrique exacte) - et nous la testons avec un protocole pré-enregistré
sur 10 000 jetons par corpus : Voynich (ZL3b, IT2a), latin de César, italien de
Manzoni, latin de Macer, texte chiffré Naibbe de la vague 1, et permutations
aléatoires. Tous les corpus s'écartent du texte mélangé (p = 0,005) : le Voynich
(ZL +0,257 bit, IT +0,290) se place au-dessus du latin (+0,140) et de l'italien
(+0,109), eux-mêmes au-dessus de Macer (+0,054), tandis que Naibbe est
négatif (-0,032, anti-agrégé). Une vérification exploratoire par section
(herbal, recipes) laisse la valeur du Voynich inchangée (~0,24-0,25), ce qui
écarte l'hétérogénéité de sections comme seule explication. Limite majeure : un
modèle de sujets synthétique sans aucune langue atteint 0,208, donc `I_MZ`
mesure l'agrégation lexicale, pas la langue ni le sens.

## 1. Question

Does I_MZ - the entropy deficit of a word's distribution over text segments
relative to a random-placement null - distinguish the Voynich text from real
prose (Latin, Italian), from a homophonic ciphertext (Naibbe) and from shuffled
text?

## 2. Source of the question

PR #7 of alxbouchard/voynich-research, "Add independent offline distributional
grammar & generator audit" (marceloadryao:contrib/distributional-grammar-audit,
2026-12-14, open, not merged). Its RAPPORT.md reports I_MZ = 0.313 (Voynich B
ZL3b), 0.319 (IT2a), 0.362 (Hand 2), 0.063 (Macer Latin), 0.095 (meaningless
generator) and -0.003 (Naibbe slots), and interprets the Voynich gap as
"semantic clustering". The PR gives no pre-registered decision rule and no
permutation null, uses an unweighted type mean, and compares corpora of
different lengths with different segmentations. Its MZ code is
`run_montemurro_zanette` in `research/2026-12-14-distributional-grammar-audit/src/grammar_models.py`
(fetched copy in [data/reference/](data/reference/)).

There is no pre-existing Montemurro-related code in the main repository: a
path search of the main branch tree, a grep of README.md, DECOUVERTES.md,
docs/PISTES.md and docs/REPRODUCTION_37_51.md, and a commit search for
"montemurro" (0 hits) all found nothing. The MZ implementation exists only in
PR #7.

## 3. Data

First N = 10,000 tokens of each corpus in reading order (the smallest corpus,
Naibbe, has 11,554), lowercase, alphabetic tokens only. Details in
[PRE-REGISTRATION.md](PRE-REGISTRATION.md) §2.

| corpus | source | tokens | types |
|---|---|---:|---:|
| ZL | wave1/b1-corpus/data/tokens_zl.jsonl (ZL3b-n.txt) | 10,000 | 2,893 |
| IT | wave1/b1-corpus/data/tokens_it.jsonl (IT2a-n.txt) | 10,000 | 2,964 |
| LATIN | wave2/e1-bounds/data/latin_pg218.txt (Caesar, BG I-IV) | 10,000 | 3,401 |
| ITALIAN | data/italian_manzoni_pg45334.txt (I promessi sposi, PG #45334) | 10,000 | 2,513 |
| MACER | data/macer_latin_corpus.json (Macer Floridus) | 10,000 | 3,108 |
| NAIBBE | wave1/c1-naibbe/data/naibbe_ciphertext.txt | 10,000 | 3,019 |

The ZL and IT files are the read-only shared transcriptions; Latin and Italian
are public-domain Gutenberg texts; Macer is taken from the PR's repository;
Naibbe is the wave-1 ciphertext (homophonic verbose cipher over Caesar Latin).

## 4. Method

**Estimator** (own implementation, [src/imz.py](src/imz.py)). For segments
j = 1..P with lengths L_j, N = sum L_j, and a word w with frequency f:

- H_obs(w) = -sum_j (n_j/f) log2(n_j/f), n_j = count of w in segment j.
- H_rand(w) = E[H] under uniform placement without replacement
  (n_j ~ multivariate hypergeometric), computed exactly by linearity of
  expectation over the per-segment hypergeometric marginals:
  E[H] = -sum_j sum_k P(n_j=k) (k/f) log2(k/f).
- I_MZ(w) = H_rand(w) - H_obs(w). Under token shuffling E[I_MZ(w)] = 0 exactly.

**Primary settings** (fixed in the pre-registration): N = 10,000, segments of
200 consecutive tokens (P = 50), min_freq = 10, primary aggregate = frequency-
weighted mean I_w = sum f_w I_MZ(w) / sum f_w (bits per token).

**Null and tests**: 200 uniform token permutations per corpus (a token shuffle
is exactly the I_MZ null), one-sided p = (1 + #{null >= observed})/201.
95% CI: 1000-resample segment bootstrap (word set fixed, counts/H_obs/H_rand
recomputed per resample).

**Validation gate**: exact H_rand vs Monte Carlo; a synthetic topic text must
give I_w > 0.05 bits with p < 0.01; i.i.d. Zipf text must not be significant.

## 5. Results

### 5.1 Validation (gate passed)

- Exact vs Monte-Carlo H_rand (20,000 draws): f = 10: 3.1485 vs 3.1471
  (diff 0.0015 bit); f = 50: 4.8307 vs 4.8319 (diff 0.0012).
- Synthetic topic text (10 topics, 500-word vocabulary, no language):
  I_w = +0.208, p = 0.005.
- i.i.d. Zipf text: I_w = +0.011, p = 0.045 (not significant at 0.01; the
  deviation is within the permutation noise, sd = 0.0065).

### 5.2 Primary comparison

N = 10,000 tokens, 200-token segments, min_freq = 10. "Null" is the shuffled
distribution (200 permutations): mean ± sd. p is one-sided for I > null.

| corpus | types f>=10 | I_w (bits) | type mean | median | p90 | null mean ± sd | p | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL | 172 | **+0.257** | +0.237 | +0.224 | 0.561 | +0.000 ± 0.010 | 0.005 | [+0.196, +0.288] |
| IT | 166 | **+0.290** | +0.277 | +0.236 | 0.628 | -0.000 ± 0.008 | 0.005 | [+0.218, +0.322] |
| LATIN | 158 | **+0.140** | +0.175 | +0.140 | 0.497 | -0.000 ± 0.011 | 0.005 | [+0.098, +0.154] |
| ITALIAN | 143 | **+0.109** | +0.180 | +0.123 | 0.539 | -0.001 ± 0.007 | 0.005 | [+0.072, +0.122] |
| MACER | 180 | **+0.054** | +0.058 | +0.028 | 0.270 | +0.000 ± 0.010 | 0.005 | [+0.015, +0.068] |
| NAIBBE | 116 | **-0.032** | -0.035 | -0.027 | 0.140 | -0.000 ± 0.011 | 1.000 | [-0.062, -0.023] |

Ordering: ZL, IT > LATIN > ITALIAN > MACER > shuffled ~ 0 > NAIBBE.
NAIBBE is significantly *anti-clustered* (z = -2.95, two-sided p ~ 0.003):
its word tokens are spread more evenly than random.

### 5.3 Pre-registered predictions

| id | prediction | outcome | numbers |
|---|---|---|---|
| H1 | LATIN and ITALIAN: I_w > 0.05, p < 0.01 | **confirmed** | 0.140, 0.109 |
| H2 | NAIBBE not distinguishable: I_w <= 0.05 or p >= 0.01 | **confirmed** | -0.032, p = 1.0 |
| H3 | ZL and IT: I_w > 0.05, p < 0.01 | **confirmed** | 0.257, 0.290 |
| H4 | abs(I_w(ZL) - I_w(IT)) <= 0.05 | **confirmed** | 0.033 |
| H5 | "language-like" if ZL CI overlaps LATIN or ITALIAN CI | **not met** | ZL [0.196, 0.288] vs [0.098, 0.154] / [0.072, 0.122] |
| H5 | "above prose" if ZL lower bound > both prose upper bounds | **met** | 0.196 > 0.154 and 0.122 |
| H5 | "separate from cipher" if ZL CI excludes NAIBBE CI | **met** | [-0.062, -0.023] |
| H6 | I(Voynich) >= I(LATIN), I(ITALIAN); > I(NAIBBE) | **confirmed** | 0.257 >= 0.140, 0.109; > -0.032 |

So I_MZ places the Voynich *above* both prose controls (not inside their
range), far from the cipher and from shuffled text.

### 5.4 Sensitivity (all secondary, same protocol)

Weighted mean I_w:

| setting | ZL | IT | LATIN | ITALIAN | MACER | NAIBBE |
|---|---:|---:|---:|---:|---:|---:|
| primary (mf 10, seg 200) | 0.257 | 0.290 | 0.140 | 0.109 | 0.054 | -0.032 |
| min_freq 5 | 0.238 | 0.261 | 0.141 | 0.113 | 0.056 | -0.025 |
| min_freq 20 | 0.279 | 0.303 | 0.124 | 0.090 | 0.054 | -0.032 |
| segments 100 | 0.256 | 0.262 | 0.112 | 0.107 | 0.042 | -0.028 |
| segments 500 | 0.204 | 0.185 | 0.162 | 0.121 | 0.056 | -0.010 |
| page-matched (110 segments) | 0.265 | 0.279 | 0.097 | 0.105 | 0.063 | -0.019 |

The ordering is stable in every setting: ZL/IT above LATIN and ITALIAN, MACER
lower, NAIBBE last.

### 5.5 Page-matched segmentation

Using the real ZL page boundaries within the first 10,000 tokens (110 pages,
lengths 1-207) for ZL/IT and a random partition with the same length multiset
for the other corpora: ZL +0.265, IT +0.279, LATIN +0.097, ITALIAN +0.105,
MACER +0.063, NAIBBE -0.019. Same conclusions as the primary analysis.

### 5.6 Replication check against PR #7 (descriptive)

Full ZL (38,623 tokens, 227 pages), min_freq = 15, unweighted type mean:
+0.348 (PR: 0.313 for Voynich B, 0.299 for A). Full IT: +0.354 (PR: 0.319).
Weighted means: +0.477 (ZL), +0.492 (IT). Our values are 0.03-0.04 bits higher,
consistent with different token filters and our mixing of Currier A and B; the
implementation agrees at the order-of-magnitude level. We do not reproduce the
PR's exact numbers, and its Voynich-vs-generator conclusion is not tested here.

### 5.7 Exploratory within-section check (not pre-registered)

Is the Voynich excess only section heterogeneity? Recomputing inside one
section (section map from wave3/b5-sections, first 10,000 tokens, primary
settings): ZL herbal +0.253, ZL recipes +0.241, IT herbal +0.293, IT recipes
+0.247 - essentially unchanged from the whole-text values (0.257 / 0.290).
Page-level or within-section structure, not the mixing of sections, drives the
Voynich value. [data/explore_within_section.json](data/explore_within_section.json)

### 5.8 Top content words (primary, ZL)

qokedy (f = 39, I = 1.21), okar (30, 1.11), qokchdy (12, 1.09), kar (19, 0.95),
chedy (54, 0.88), chom (11, 0.85). Latin: hostes (18, 1.04), milia (28, 0.92),
nostri (11, 0.85), aut (36, 0.83), castra (26, 0.76). Full lists in
[data/results.json](data/results.json).

## 6. Limitations

- **I_MZ is not a language detector.** The synthetic topic model - pure
  topic-clustered random draws, no language, no syntax - reaches +0.208,
  close to the Voynich. High I_MZ shows strong word-to-segment clustering,
  which can come from topical structure, section/page-specific vocabularies,
  or repeated formulas. It says nothing about meaning.
- The prose controls are single continuous narratives (Caesar BG I; Manzoni
  chapter 1) while the Voynich slice spans many pages. The exploratory
  within-section check argues against section mixing as the explanation, but
  it was post hoc.
- The weighted mean is dominated by frequent words and depends on min_freq;
  the unweighted mean shows a smaller Voynich-prose gap (0.237 / 0.277 vs
  0.175 / 0.180).
- Bootstrap CIs resample segments, not independent texts, and each corpus is a
  single text, not a sample from a population; CI-overlap rules are heuristic.
- The 10,000-token truncation is a fixed but arbitrary window; other windows
  could shift the values.
- Voynich tokens are EVA strings as transcribed; near-duplicate word forms are
  not merged, and ZL/IT differ in detail.
- I_MZ magnitudes are not "semantic bits" in any validated sense; only
  relative comparisons under the same protocol are meaningful.

## 7. Next test

Calibrate I_MZ against generators that reproduce the Voynich's page-level
vocabulary turnover: a topic generator whose number of topics, per-topic
vocabulary and segment-size distribution are fitted to the Voynich's page
statistics. If such a language-free generator reaches I_MZ ~ 0.25, the metric
does not distinguish the Voynich from a topical pseudo-text and the "semantic"
reading of the gap collapses. If it cannot, the within-page clustering
becomes a genuine constraint for any generator to explain. A second check is
Currier A vs B separately against prose of the same size.

## 8. Reproduction

```bash
cd wave10/p-mz-test
python3 src/run_experiments.py          # validation, primary, sensitivity, replication
python3 src/explore_within_section.py   # exploratory within-section check
```

Outputs: [data/results.json](data/results.json), [data/results_primary.csv](data/results_primary.csv),
[data/explore_within_section.json](data/explore_within_section.json), [data/run.log](data/run.log).
Seeds: 20261216. Python 3 + numpy + scipy. Runtime ~40 s.
