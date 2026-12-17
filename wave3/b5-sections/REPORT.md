# B5 - Section vocabulary profiles

Workstream B5 of the Voynich assault, wave 3. Date: 2026-12-16.
No word is assigned a meaning; every token is an unread form.

## Question

Which words are over- or under-represented in each of the six conventional sections of
the Voynich MS (herbal, astronomical, cosmological, biological/balneological,
pharmaceutical, recipes), and are the same words section-specific in a second
transcription (IT)?

## Data

Shared read-only files in `tmp/voynich-2026-12-16/`:

- ZL: `ZL3b-n.txt` (Zandbergen-Landini, EVA-, 227 pages present).
- IT: `IT2a-n.txt` (Takahashi, EVA-T, 225 pages; no `f116v`, no `fRos`).

Tokens were produced with the IVTFF 2.0 parser from wave1/b1-corpus (`.` `,` `<->`
`<~>` are word spaces, first bracket option, ligatures expanded, comments dropped),
lowercased, and kept only if they match `^[a-z]+$`. Dropped: ZL 403/39,026 tokens
(1.0%, mostly `?`, `@NNN` high-ascii references and apostrophes); IT 160/37,919
(0.4%). Kept: ZL 38,623, IT 37,759.

Section assignment (primary map S1) comes from the per-page section labels in the ZL
file comments, which follow the illustration classification used on voynich.nu, with
the collapse rules and overrides fixed in `PRE-REGISTRATION.md`. The eight
conventional text-only pages (`f1r f58r f58v f66r f76r f85r1 f86v6 f86v5`) plus
`f116v` are excluded from the six-section analysis (3,091 ZL / 3,027 IT tokens).
218 ZL pages and 217 IT pages enter the analysis.

## Method

Full pre-registration in `PRE-REGISTRATION.md` (written before any per-section word
frequency was computed). Summary:

- For each section s and word w: informative Dirichlet prior log-odds (Monroe et al.
  2008), `alpha_w = a0 (c_w + 0.5)/(N + 0.5 V)` with `a0 = 1000`;
  `delta = log((y+alpha)/(n_s-y+a0-alpha)) - log((c-y+alpha)/(N-n_s-(c-y)+a0-alpha))`;
  `z = delta / sqrt(1/(y+alpha) + 1/(c-y+alpha))`, where y = count in s, c = corpus
  count, n_s = tokens in s, N = corpus tokens, V = types.
- Tested pairs: `c_w >= 25` and `y_sw >= 5` (834 in ZL, 705 in IT).
- Permutation null: section labels shuffled across pages (page token vectors and
  section page sizes fixed), 1,000 permutations, seed 20261216;
  `p = (1 + #{|z_perm| >= |z_obs|})/(1 + B)`, two-sided.
- Significant: `p < 0.01` AND `|z| >= 3` AND Benjamini-Hochberg `q < 0.05` within the
  section. The smallest attainable p is 0.000999.
- IT replication of a ZL-significant word: exact string match, same section, same
  sign of delta, and IT `q < 0.05` (with IT `p < 0.01`). Spearman correlation of
delta across all words tested in both transcriptions, per section.

## Results

### Section inventory

Table 1. Pages and tokens per section (S1 map). Types = distinct kept tokens.

| section | pages (S1) | ZL pages | ZL tokens | ZL types | IT pages | IT tokens | IT types |
|---|---|---|---|---|---|---|---|
| herbal | f1v-f56v, f57r, f65r-f65v, f66v, f87r-v, f90r1-f90v1, f93r-f96v | 129 | 11,467 | 3,315 | 129 | 11,365 | 3,354 |
| astronomical | f67r1-f68v2 (no f67v2, f68v3), f68v1, f70v2, f70v1, f71r-f73v | 20 | 2,158 | 1,218 | 20 | 2,136 | 1,268 |
| cosmological | f57v, f67v2, f68v3, f69r-f70r2, f85r2, f86v4, f86v3, fRos | 11 | 2,193 | 1,078 | 10 | 1,673 | 878 |
| biological | f75r-f84v except f76r | 19 | 6,351 | 1,445 | 19 | 6,356 | 1,452 |
| pharmaceutical | f88r-f89v1, f99r-f102v1 | 16 | 2,543 | 1,114 | 16 | 2,529 | 1,113 |
| recipes | f103r-f116r | 23 | 10,820 | 3,043 | 23 | 10,673 | 3,093 |

### Which words are section-specific

Table 2. Pre-registered significance summary. `frac p<0.01` is the share of tested
pairs with permutation p < 0.01 (expected 1% under the null). over/under = sign of
delta among significant words.

| section | tested ZL | significant ZL | over | under | frac p<0.01 ZL | tested IT | significant IT |
|---|---|---|---|---|---|---|---|
| herbal | 188 | 66 | 41 | 25 | 0.378 | 180 | 58 |
| astronomical | 58 | 6 | 6 | 0 | 0.138 | 56 | 6 |
| cosmological | 66 | 3 | 3 | 0 | 0.121 | 52 | 0 |
| biological | 144 | 50 | 43 | 7 | 0.382 | 144 | 53 |
| pharmaceutical | 81 | 16 | 16 | 0 | 0.235 | 79 | 14 |
| recipes | 197 | 64 | 42 | 22 | 0.345 | 194 | 57 |
| all | 834 | 205 | 148 distinct | | | 705 | 188 |

Every section has far more tested pairs at p < 0.01 than the 1% expected under the
page-shuffle null (12%-38% observed), and BH keeps the expected false-discovery
proportion among declared words at or below 5%. All six sections therefore show
section-linked vocabulary; the effect is weakest in the small cosmological section.

Table 3. Top six ZL-significant words per section by delta, with the IT outcome for
the same string in the same section (count_section/count_total, delta, IT q).

| section | word | ZL count/total | ZL delta | IT delta | IT q | replicated in IT |
|---|---|---|---|---|---|---|
| herbal | cthor | 40/43 | 3.01 | 2.78 | 0.004 | yes |
| herbal | cthy | 92/99 | 3.00 | 2.83 | 0.004 | yes |
| herbal | kchy | 32/35 | 2.83 | 3.45 | 0.004 | yes |
| herbal | otchol | 25/28 | 2.63 | 2.54 | 0.004 | yes |
| herbal | tchy | 24/27 | 2.60 | | | not tested |
| herbal | ckhy | 29/34 | 2.33 | 2.39 | 0.004 | yes |
| astronomical | oteos | 14/25 | 2.62 | 2.79 | 0.0112 | yes |
| astronomical | oteody | 15/38 | 1.99 | 2.06 | 0.0112 | yes |
| astronomical | otey | 14/54 | 1.40 | 1.27 | 0.0112 | yes |
| astronomical | okeody | 8/33 | 1.32 | 1.30 | 0.0186 | yes |
| astronomical | oteey | 28/141 | 1.09 | 1.03 | 0.0112 | yes |
| astronomical | air | 13/76 | 0.92 | 0.54 | 0.324 | no (q>=0.05) |
| cosmological | otody | 12/26 | 2.23 | | | not tested |
| cosmological | aiir | 9/28 | 1.67 | | | not tested |
| cosmological | ar | 51/339 | 0.78 | 0.78 | 0.0519 | no (q>=0.05) |
| biological | olkain | 26/34 | 2.52 | 2.58 | 0.00389 | yes |
| biological | qol | 104/138 | 2.48 | 2.48 | 0.00389 | yes |
| biological | olchedy | 22/35 | 1.91 | 2.09 | 0.00389 | yes |
| biological | sheckhy | 20/33 | 1.82 | 1.89 | 0.00389 | yes |
| biological | qokedy | 158/265 | 1.80 | 1.79 | 0.00389 | yes |
| biological | lol | 21/35 | 1.80 | 1.48 | 0.00389 | yes |
| pharmaceutical | qokeody | 16/29 | 2.46 | 2.25 | 0.00717 | yes |
| pharmaceutical | qokeol | 25/48 | 2.35 | 2.25 | 0.00717 | yes |
| pharmaceutical | okeol | 31/64 | 2.21 | 2.13 | 0.00717 | yes |
| pharmaceutical | ckhey | 11/25 | 2.03 | 2.05 | 0.00717 | yes |
| pharmaceutical | okol | 21/76 | 1.36 | 1.37 | 0.00717 | yes |
| pharmaceutical | okor | 9/33 | 1.34 | 1.32 | 0.00717 | yes |
| recipes | lkaiin | 39/44 | 2.66 | 2.84 | 0.00808 | yes |
| recipes | lkeedy | 30/34 | 2.62 | 2.50 | 0.0179 | yes |
| recipes | lkar | 22/25 | 2.60 | | | not tested |
| recipes | lkain | 28/32 | 2.57 | 2.58 | 0.0179 | yes |
| recipes | lkeey | 34/39 | 2.54 | 2.58 | 0.0114 | yes |
| recipes | qopchedy | 21/27 | 1.95 | 1.98 | 0.00808 | yes |

The profile is dominated by a few word families, consistent with a stylistic or
register split (the known Currier A/B difference) rather than with identifiable
topics; this design cannot separate the two: `cth-`/`tch-` forms in
herbal, `ote-` forms in astronomical, `qo-` forms in biological, `qo...e-`/`oke-` in
pharmaceutical, `lk-` forms in recipes. Under-representation is also informative:
herbal is depleted of `qokain`, `qokeedy`, `qokal`; biological is depleted of
`chol`, `ar`, `chy`, `al`, `s`; recipes is depleted of `dy`, `dol`, `shy`, `chor`.

Multi-section words (ZL): 'daiin' and 's' are significant in four sections each,
always with opposite signs in different sections (e.g. 's': +0.98 herbal, -0.76 biological,
+0.57 pharmaceutical, -1.40 recipes). 'Section-specific' is therefore directional,
not a property of a word.

### IT replication

Table 4. Fate of the 205 ZL-significant words in IT (exact string, same section).

| section | ZL significant | found in IT | tested in IT | same sign | replicated (IT q<0.05) |
|---|---|---|---|---|---|
| herbal | 66 | 66 | 61 | 61 | 56 |
| astronomical | 6 | 6 | 6 | 6 | 5 |
| cosmological | 3 | 3 | 1 | 1 | 0 |
| biological | 50 | 50 | 50 | 50 | 50 |
| pharmaceutical | 16 | 16 | 16 | 16 | 14 |
| recipes | 64 | 64 | 60 | 60 | 58 |

No sign reversal occurs among the words testable in both files. The five
non-replicated herbal words, the one astronomical word, the two pharmaceutical
words and the two recipes words stay below the FDR threshold in IT; the cosmological words are mostly below
the IT testability threshold (the section has 520 fewer IT tokens, almost all from
`fRos`, which exists only in ZL).

Spearman correlation of delta over all words tested in both transcriptions:
herbal 0.984 (n=178), astronomical 0.923 (n=51), cosmological 0.879 (n=50),
biological 0.989 (n=138), pharmaceutical 0.973 (n=73), recipes 0.980 (n=186).
The two transcriptions agree on the section profile to a very high degree.

IT-only significant words are few and short: herbal `y(75/137)`, `sheol`, `otain`,
`raiin`; astronomical `aly(7/26)` (ZL has `ary` 6/25, not significant); biological `olkedy(19/25)`,
`olchey`, `sor`; recipes `rain(19/25)`, `aiiin`, `okeedy`, `dor`. They are
transcription- or threshold-sensitive variants of the same picture, not new topics.

### Controls and sensitivity

- Null calibration: by construction the page-shuffle null gives 1% of tested pairs
  at p < 0.01; observed 12%-38% per section (Table 2).
- Prior strength: the top-10 word set per section is identical for a0 = 100, 1,000
  and 10,000, in both transcriptions (10/10 overlap in all 12 section-transcription
  combinations).
- Section map S2 (contiguous ranges: f1-f66 herbal, f67-f73 astronomical, f75-f84
  biological, f85-f86 cosmological, f87-f102 pharmaceutical, f103-f116 recipes):
  significant-set Jaccard vs S1 is 0.55-0.90 for astronomical, biological,
  pharmaceutical, recipes and herbal in both files; cosmological is unstable
  (0.07 ZL, 0 IT) because S2 puts different pages in it. Top-10 overlap is 7-10/10
  everywhere except IT cosmological (3/10).
- fRos (ZL only, 526 tokens): excluding it leaves 3 ZL-cosmological significant
  words (2 shared with the primary result ('aiir', 'ar'); 'yteey' enters). fRos is
  therefore not the sole source of the ZL cosmological signal.
- Currier language composition of the sections (ZL comments): herbal A95/B32,
  astronomical all unclassified (20), cosmological B4/unclassified 7, biological
  B19, pharmaceutical A16, recipes B23. Section is strongly confounded with
language/hand, as expected from the known A/B split.

## Limitations

- Sections are conventional and their boundaries are debated. Several pages sit
  between sections (`f57v`, `f58`, `f87`, `f90`, `f93`-`f96`, `f99`-`f102`); the S2
  sensitivity shows that only the small cosmological section is map-dependent.
- Section is confounded with Currier language and scribal hand. 'Section-specific'
  words may therefore express A/B style or scribal habits, not subject matter. This
  design cannot separate them (next test 1).
- The astronomical and cosmological pages are dominated by short star and nymph
  labels, so their profiles describe a label register. Single-letter tokens such as
  `d`, `l`, `o`, `r` appear among IT cosmological candidates for that reason.
- ZL and IT use different EVA alphabets. Exact string matching is conservative:
  convention pairs (s/r, a/o, ee/ch) count as different words, and low-count words
  fall below the IT testability threshold (e.g. 'otody', 'aiir').
- ZL and IT page sets differ (`fRos`, `f116v` only in ZL), so the cosmological
  sections differ by 520 tokens.
- Multiplicity control is within section only; the same word can be declared in
  several sections with opposite signs.
- Significance is relative to a random page grouping. It shows that section
  membership predicts vocabulary beyond page-level clustering; it does not show
  that sections are topical, nor distinguish language, cipher or generated text.
- Text-only pages (3,091 ZL / 3,027 IT tokens) are excluded from the six-section
  analysis.

## Next test

1. Within-language control: repeat the profile comparison between sections that
   share a Currier language (biological vs recipes, both B; pharmaceutical vs
   herbal-A pages) to see whether section adds anything beyond language.
2. Add GC (v101) and a glyph-equivalence table, then rerun with mapped alphabets to
   separate transcription convention from manuscript signal.
3. Fit a page-level model with section, language and hand as joint covariates and
   compare their contributions.

## Outputs

`PRE-REGISTRATION.md`, `REPORT.md`; `src/ivtff.py`, `src/sections.py`,
`src/build_counts.py`, `src/analyze.py`, `src/sensitivity.py`; `data/section_map.csv`,
`data/counts_zl.json`, `data/counts_it.json`, `data/section_sizes.csv`,
`data/profiles_ZL_S1.csv`, `data/profiles_IT_S1.csv`, `data/top_words_ZL_S1.csv`,
`data/top_words_IT_S1.csv`, `data/it_replication.csv`, `data/sensitivity.json`,
`data/summary.json`.

Reproduce from this folder:
`python3 src/build_counts.py && python3 src/analyze.py && python3 src/sensitivity.py`
(numpy and scipy required).
