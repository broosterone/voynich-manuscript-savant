# B4 - Label registers: token overlap and label repetition

Workstream B4 of the Voynich assault, wave 4. Date: 2026-12-16.
Folder: `wave4/b4-label-registers/`. Status: complete.
No word is assigned a meaning; every token is an unread form.

## Question

Labels (short text items next to illustrations) belong to different
registers: astronomical star names, nymph ("baigneuse") names in the
bath section, plant names in the herbal section, jar/root names in the
pharmaceutical section. Two pre-registered questions, run on ZL and on
IT separately:

- **Q1 (overlap).** Is token overlap across registers *lower* than
  expected if register assignment were random within each section?
- **Q2 (repetition).** Do repeated label texts occur *within* one
  register more often than expected under the same null?

## Data

- ZL: `ZL3b-n.txt` (Zandbergen-Landini, IVTFF Eva- 2.0, v3b), 226 pages.
- IT: `IT2a-n.txt` (Takahashi, IVTFF EvaT 2.0, v2a), 225 pages.
- Base: the wave3/b3-labels catalog and parser (read-only), same IVTFF
  cleaning and tokenisation ('.' ',' split words, '?' kept, first
  bracket reading, comments dropped).

**Documented extension of the b3 catalog.** The b3 locus regex accepts
only the prefixes `@ + * =`. The raw files also contain `&` and `~`
label loci, which b3 silently dropped:

| prefix | ZL loci | IT loci | where |
|---|---|---|---|
| `&` | 325 | 325 | astronomical only: 270 `&Lz` zodiac nymph labels, 44 `&L0`, 11 `&Ls` |
| `~` | 10 | 10 | balneological (inline) |

B4 parses all label loci: **ZL 892 loci / 1,029 tokens, IT 882 / 1,039**
(the strict b3 subset is reproduced exactly: 557 loci / 602 tokens in
ZL, 547 / 603 in IT). The strict subset is re-run as sensitivity S5.
Everything else is b3 convention.

Unit of analysis: one label token occurrence (page, locus, prefix,
qualifier, section, text).

## Method

Full design in `PRE-REGISTRATION.md`, written before any register
statistic was computed. Summary:

- **Primary registers** (the four named in the task): `star` =
  astronomical section with qualifier `s`; `baigneuse` =
  balneological with qualifier `n`; `herbal` = herbal section (all);
  `pharma` = pharmaceutical section (all). Each is split by **mode**:
  `alone` (prefix `@` or `&`, a standalone label) or `inline`
  (prefix `+ * = ~`, embedded in the text stream) -> 8 register cells.
  Labels outside these four registers (zodiac `z`, astronomical
  `a/0`, balneological `t/0`, text) are "other" and do not enter the
  primary test.
- **Secondary taxonomy** (S8, exploratory): full qualifier taxonomy
  star / zodiac / astro-other / baigneuse / baln-other / herbal /
  pharma-fig / pharma-cont, crossed with mode.
- **Section assignment:** conventional folio ranges (as in b3);
  sensitivity S6 uses the in-file page comments instead (applied to IT
  by page id, since IT carries almost no comments).
- **Q1 statistic:** multiset overlap `O = sum over cell pairs sum over
  types min(c_i, c_j)`. Primary variant `O_within` = same-section cell
  pairs only; `O_all` (all pairs) and type-set `O_T` are secondary.
- **Q2 statistic:** same-cell occurrence pairs of repeated types,
  `W = sum_t sum_r C(n_tr, 2)`; `W_pages` restricts to cross-page pairs.
- **Null:** within each section, permute the register-cell labels among
  that section's occurrences (cell sizes, section token multisets and
  page positions fixed). 10,000 permutations, seed 20261216, one-sided
  exact p.
- **Claim threshold:** p < 0.025 in both ZL and IT (Bonferroni over two
  transcriptions). One transcription only: suggestive.

## Results

### Register inventory (primary cells)

Token occurrences in the 8 primary cells (ZL / IT):

| cell | ZL tokens (types) | IT tokens (types) |
|---|---|---|
| star, alone | 79 (78) | 75 (74) |
| star, inline | 7 (7) | 7 (7) |
| baigneuse, alone | 31 (30) | 32 (32) |
| baigneuse, inline | 34 (33) | 36 (35) |
| herbal, alone | 23 (23) | 15 (15) |
| herbal, inline | 64 (30) | 72 (30) |
| pharma, alone | 242 (229) | 246 (227) |
| pharma, inline | 5 (5) | 6 (6) |
| **total** | **485 (401)** | **489 (398)** |

485/489 occurrences over 35/32 pages; 54/60 are single-character tokens;
10/16 contain '?'. The imbalance is part of the result: the
pharmaceutical register is almost entirely standalone (242 vs 5), the
herbal register is mostly inline, and the herbal "inline" cell is
dominated by non-illustration text (f66r list: 50 loci; f49v key-like
sequence: 26; f57v ring: 5). Only 6 ZL loci in the herbal section come
from ordinary plant pages (5 standalone, 1 inline on f11v).

### Q1 - token overlap across registers

| statistic | ZL obs vs null mean [2.5, 97.5] | p(low) | IT obs vs null | p(low) |
|---|---|---|---|---|
| **O_within (primary)** | **4 vs 13.62 [9, 18]** | **0.0001** | **7 vs 12.51 [8, 17]** | **0.0092** |
| O_all | 39 vs 50.67 [45, 56] | 0.0002 | 31 vs 36.11 [31, 41] | 0.037 |
| O_T | 39 vs 47.19 [42, 52] | 0.0011 | 31 vs 33.69 [29, 38] | 0.168 |

The primary statistic passes the pre-registered rule in both
transcriptions: overlap between the alone and inline registers of the
same section is far lower than chance. The overlap that is observed is
tiny and entirely in two sections: ZL balneological 2 shared types
(`otedy`, `otoly`), ZL herbal 2 (`f`, `y`), ZL astronomical and
pharmaceutical 0. IT: balneological 4 (`dal`, `okar`, `otedy`, `otoly`),
herbal 2 (`f`, `y`), pharmaceutical 1 (`dy`), astronomical 0. The
type-set version `O_T` is not significant in IT.

### Q2 - repeated labels within vs across registers

| statistic | ZL obs vs null mean [2.5, 97.5] | p(high) | IT obs vs null | p(high) |
|---|---|---|---|---|
| **W (primary)** | **111 vs 81.67 [70, 97]** | **0.0001** | **147 vs 122.19 [107, 139]** | **0.0015** |
| W_pages | 55 vs 45.42 [37, 54] | 0.0247 | 75 vs 67.35 [57, 77] | 0.080 |

Of ZL's 190 occurrence pairs of repeated types, 111 are same-cell and
79 cross-cell (47 repeated types, 30 spanning more than one cell); IT:
208 pairs, 147 same-cell, 61 cross-cell (48 types, 25 spanning). The
primary statistic passes the rule in both transcriptions, but the
cross-page version does not: it is suggestive in ZL only (p = 0.0247)
and not significant in IT (p = 0.080). The W excess comes from
same-page pairs: ZL same-page 56 observed vs 36.25 expected, IT 72 vs
54.85. It is also driven by very short frequent tokens: ZL `y` (11
occurrences, 4 cells, 28 same-cell pairs of 55) and `o` (9 occurrences,
2 cells, 28 of 36).

### Sensitivities (pre-declared unless marked)

Observed vs null mean, one-sided p (Q1 O_within / Q2 W):

| variant | ZL | IT |
|---|---|---|
| S2 multi-character tokens only | 2 vs 3.15, p=.31 / 21 vs 19.6, p=.30 | 5 vs 3.76, p=.89 / 27 vs 28.2, p=.82 |
| S3 tokens without '?' | 4 vs 13.4, p=.0001 / 111 vs 81.9, p=.0004 | 7 vs 11.6, p=.024 / 119 vs 100.2, p=.008 |
| S4 without diagram/key-like pages f49v f57v f66r f69r | 2 vs 2.63, p=.47 / 20 vs 19.2, p=.45 | 5 vs 3.26, p=.96 / 26 vs 27.7, p=.89 |
| S5 strict b3 subset | 4 vs 13.66, p=.0001 / 111 vs 81.5, p=.0004 | 6 vs 12.03, p=.003 / 147 vs 121.6, p=.0016 |
| S6 comment-based sections | 2 vs 6.81, p=.004 / 36 vs 25.4, p=.001 | 5 vs 6.72, p=.23 / 54 vs 46.1, p=.022 |
| S8 full qualifier taxonomy | 24 vs 55.3, p=.0001 / 279 vs 211.3, p=.0001 | 20 vs 53.3, p=.0001 / 326 vs 251.3, p=.0001 |
| POST-HOC page-level null (mode shuffled within page) | 4 vs 7.38, p=.049 / 111 vs 103.4, p=.15 | 7 vs 6.94, p=.64 / 147 vs 144.0, p=.35 |

Reading: the two primary claims survive only S3 (tokens without '?')
and S5 (strict b3). They **vanish** when single-character tokens are
removed (S2), when the key-like/diagram pages are removed (S4), and
under the stricter page-level null (post-hoc). S8 stays strong, but it
is the taxonomy that is most sensitive to format effects (it separates
zodiac/short labels from names). The effect is therefore carried by
single-character labels and by mode being clustered by page, not by a
vocabulary difference between illustration-label registers.

### Controls (known-answer, `src/self_test.py`)

Synthetic corpora with the same cell sizes, 20 seeds, B = 999:

- independent tokens: Q1 rejection rate 0.00, Q2 0.05 (expected ~0.05)
  -> calibrated, no false positives;
- register-specific vocabularies planted: Q1 rejects LOW in 20/20;
- within-register repeats planted: Q2 rejects HIGH in 20/20.

So the machinery has power in both directions; the negative
sensitivities above are not a power artifact alone.

## Limitations

- Small data: 485/489 occurrences in 8 cells, most types singletons.
  The primary p-values sit at or near the permutation floor in ZL.
- The b3 catalog is incomplete by construction: 335 label loci per
  transcription were missing (`&`, `~`), including all zodiac nymph
  labels; B4 adds them, but IT omits some label loci that ZL has
  (e.g. f2r) and lacks f116v.
- Register assignment is editorial: it relies on the transcribers'
  qualifier codes and on conventional folio ranges (f57v, f69r and
  f66r are diagram/key-like pages inside the herbal/astronomical ranges).
- The primary null treats occurrences as exchangeable within a section
  and ignores page clustering; the post-hoc page null shows how much of
  the effect is page structure. Same-page pairs dominate W.
- 'Alone' vs 'inline' is a prefix-based proxy for physical placement,
  not a semantic distinction.
- No semantic claim: shared or non-shared strings say nothing about
  meaning.

## Next test

Given the negative picture for real illustration labels, the next test
should be the label-image predictive test (B4 sibling in PLAN): using
the extended catalog, ask whether labels next to depicted objects of
the same kind (twin stars, repeated nymph poses, same jar shapes)
agree more than labels within the same page generally do - a
within-page paired design, on both ZL and IT, with the same
permutation machinery and a null that keeps page and locus structure.
A second useful step: extend the catalog to the `&Lz` zodiac series
and test label repetition across the 12 zodiac diagrams against the
star-chart labels.

## Files

- `PRE-REGISTRATION.md` - design and thresholds, written before results
- `src/ivtff_ext.py` - extended IVTFF parser (from b3, prefix set
  `@ + * = & ~`)
- `src/build_registers.py` - occurrence table, composition, b3 subset check
- `src/register_tests.py` - pre-registered permutation tests
- `src/self_test.py` - known-answer controls
- `data/label_occurrences.csv` - every label token occurrence (2,068 rows)
- `data/composition.json`, `parse_summary.json`
- `data/register_type_counts_{ZL,IT}.csv`
- `data/overlap_matrix_{ZL,IT}.csv`
- `data/within_section_overlap_{ZL,IT}.csv`
- `data/repeat_profile_{ZL,IT}.csv`
- `data/test_results.csv`, `test_results.json`
- `data/self_test_output.txt`
