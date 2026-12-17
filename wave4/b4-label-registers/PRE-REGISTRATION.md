# Pre-registration - B4 label registers: overlap and repetition

Workstream B4, wave 4. Written 2026-12-16 before any register overlap or
repeat statistic was computed. Author: Brooster One (SubQ Savant
subagent). No word is assigned a meaning; every token is an unread form.

## Question

Labels (short text items next to illustrations) come from several
registers: astronomical star names, nymph ("baigneuse") names in the
bath section, plant names in the herbal section, jar/root names in the
pharmaceutical section. Two questions, each pre-registered:

- **Q1 (overlap).** Is the token overlap across registers LOWER than
  expected if register assignment were random within each section?
- **Q2 (repetition).** Do repeated label texts occur WITHIN one register
  more often than expected if register assignment were random within
  each section?

Both are run separately for ZL and IT.

## Data

- ZL: `ZL3b-n.txt` (Zandbergen-Landini, IVTFF Eva- 2.0, v3b), 226 pages.
- IT: `IT2a-n.txt` (Takahashi, IVTFF EvaT 2.0, v2a), 225 pages.
- Base: the wave3/b3-labels catalog and its IVTFF parser
  (`wave3/b3-labels/src/ivtff.py`), read-only.
- **Documented extension.** The b3 locus regex accepts only the prefixes
  `@ + * =`. The raw files also use `&` (325 label loci in each
  transcription, all astronomical: 270 `&Lz` zodiac nymph labels,
  44 `&L0`, 11 `&Ls`) and `~` (10 balneological label loci in each).
  B4 parses ALL label loci (prefixes `@ + * = & ~`) and reports the
  strict b3 subset as a sensitivity (S5). Everything else follows b3:
  same IVTFF cleaning, same tokenisation on '.' and ',', '?' kept inside
  tokens, empty loci contribute no token, each word token of a label
  locus is one occurrence.

Unit of analysis: one label token occurrence (transcription, page,
locus, prefix, qualifier, section, text).

## Register definitions

### Primary registers (the four named in the task)

| register | definition |
|---|---|
| `star` | astronomical section AND qualifier `s` (label at a star) |
| `baigneuse` | balneological section AND qualifier `n` (label at a nymph) |
| `herbal` | herbal section (any qualifier) |
| `pharma` | pharmaceutical section (any qualifier) |

Labels in these four registers are further split by **mode**:

- `alone`: prefix `@` or `&` - the label starts its own locus (a
  standalone label next to a figure).
- `inline`: prefix `+ * = ~` - the label continues or terminates a
  running locus (embedded in the text stream).

Primary register cell = register x mode (8 cells). Labels outside the
four registers (zodiac `z`, astronomical `a/0`, balneological `t/0`,
text section) are reported as "other" and do not enter the primary test.

### Secondary registers (exploratory, full qualifier taxonomy)

Every label is classified by section and qualifier into
`star` (s), `zodiac` (z), `astro-other` (a/0), `baigneuse` (n),
`baln-other` (t/0), `herbal`, `pharma-fig` (f), `pharma-cont` (c),
`text`; again split by mode. Same statistics and null, no claim
attached (declared exploratory).

## Section assignment

Primary: conventional folio ranges used by b3 (herbal f1-f66,
astronomical f67-f73, balneological f75-f84, cosmological f85-f86,
pharmaceutical f87-f102, text f103-f116). Sensitivity S6 uses the
in-file section comments (b5-style map) instead, which moves f57v and
f69r to cosmological and f66r to text.

## Statistics

Occurrences of token type t in register cell r: c_r(t).

- **Q1 overlap (multiset):** `O = sum_{i<j} sum_t min(c_i(t), c_j(t))`
  over unordered pairs of register cells. Primary variant `O_within`:
  only pairs of cells from the SAME section (alone vs inline); secondary
  `O_all`: all cell pairs. Type-set variant `O_T = sum_{i<j} |T_i ∩ T_j|`
  as a further secondary.
- **Q2 repetition:** for every token type with occurrences,
  `W = sum_t sum_r C(n_{t,r}, 2)` = same-register occurrence pairs.
  Secondary `W_pages`: same, restricted to pairs on distinct pages.

Q1 is one-sided LOW, Q2 one-sided HIGH. For Q2 a "cluster" means more
same-register pairs than chance; for Q1 "lower overlap" means more
distinct vocabularies than chance.

## Null model

Within each section independently, permute the register-cell labels
among that section's label occurrences (so each cell keeps its size and
each section keeps its token multiset and page positions). This is
"shuffle register assignment within section". 10,000 permutations, seed
20261216. Exact one-sided p:
`p_low = (1 + #{perm <= obs}) / (1 + B)`,
`p_high = (1 + #{perm >= obs}) / (1 + B)`.

## Thresholds

- Per-transcription significance: alpha = 0.05.
- A positive CLAIM requires p < 0.025 in BOTH ZL and IT (Bonferroni over
  the two transcriptions; project replication rule). One transcription
  only: "suggestive, not a claim". Otherwise: negative.
- No post-hoc change of statistic, token set or threshold after seeing
  results.

## Pre-declared sensitivities (exploratory)

- S1: Q2 on cross-page pairs only (`W_pages`).
- S2: multi-character tokens only (drop single-character labels).
- S3: tokens without '?' only.
- S4: exclude key-like / diagram pages `f49v f57v f66r f69r` (their
  "labels" are character sequences and diagram segments, not
  illustration labels).
- S5: strict b3 subset (prefixes `@ + * =` only).
- S6: section assignment from in-file comments instead of folio ranges.
- S7: Q1 type-set variant `O_T` and Q1 all-pairs variant `O_all`.
- S8: secondary register taxonomy (full qualifier taxonomy above).

## Controls

Synthetic corpora with known answers are run through the identical
machinery (`src/self_test.py`), 20 seeds each:

1. **Independent**: tokens i.i.d. from one shared pool, register labels
   assigned at random with realistic cell sizes -> neither test should
   reject at 0.05 more often than ~5% of seeds (calibration).
2. **Register-specific vocabulary**: each register draws from its own
   disjoint pool -> Q1 must reject LOW.
3. **Within-register reuse**: repeated strings planted inside registers
   -> Q2 must reject HIGH.

## Decision rules

Report observed statistic, null mean, 2.5/97.5 percentiles and exact p
for every run. If observed is inside the null bulk, report a plain
negative. Negative results are deliverables.

## Composition notes (descriptive, before results)

The "herbal" register is dominated by non-illustration label-like text:
of 87 ZL herbal label loci, 26 are on f49v (key-like sequence), 5 on
f57v (ring labels) and 50 on f66r (list of words and single characters);
only 5 loci are plant labels proper. The "pharma" register has 234 ZL
loci, almost all standalone (@); only 5 are inline. These imbalances are
reported with the results and are the reason for sensitivity S4.
