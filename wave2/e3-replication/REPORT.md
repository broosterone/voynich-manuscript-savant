# E3 replication: three findings attributed to alxbouchard/voynich-research

**Workstream E3, wave 2 - 2026-12-16.** No decipherment is attempted here; every token is
an unread form. Verdicts: **replicated / not replicated / inconclusive**.

## Question

Can three statistical findings attributed to the public repository
[alxbouchard/voynich-research](https://github.com/alxbouchard/voynich-research) be reproduced
independently on the shared ZL and IT transcriptions, using statistics that differ from the
original implementation and decision rules fixed before looking at the results?

1. **Line-final `-dy` excess**: words ending in `dy` are over-represented as the last word of
   a manuscript line.
2. **Within-line neighbour mutual information vs across line breaks**: consecutive words inside
   a line are more dependent than the last word of a line and the first word of the next.
3. **Currier A/B distinction**: a simple `-edy` vs `-aiin` suffix discriminant separates pages
   labelled Currier A from pages labelled Currier B.

## Data

Shared read-only transcriptions in `tmp/voynich-2026-12-16/` (hashes of the exact bytes used):

| file | edition | sha256 | pages | P0 lines | P0 tokens |
|---|---|---|---:|---:|---:|
| ZL3b-n.txt | Zandbergen-Landini, EVA- (primary) | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` | 227 | 3,885 | 33,976 |
| IT2a-n.txt | Takahashi, EVA-T (replication) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` | 225 | 3,884 | 33,455 |

Only P0 (ordinary prose) loci are used. Currier labels come from the ZL header comments
(`# Currier's language A/B`): 197 of 227 pages are labelled (114 A, 83 B). IT carries no
Currier comments, so ZL page labels are used when IT is stratified by Currier group.

Repository snapshot: **commit `a52dd76ea192acd29c1719ca8a18f6c56c792861`, 2026-12-16T10:52:57Z**,
fetched through raw.githubusercontent.com. Its text was searched for the three findings; the
reports actually cited here are kept under `data/repo-cited/`.

## Method

**Pre-registration.** `PRE-REGISTRATION.md` was written before any statistic was computed
(sha256 `3444f945606a243528a77afa7e801e33732c4ce72b5c0386fc91e54892e5d865`), then extended by
Addendum A for secondary checks (sha256 `be9c697819e308966b9a67269e314b1295c16fa45ff1db599a9603076f194fcf`).
Parsing: IVTFF 2.0 rules, `.` and `,` and `<->`/`<~>` are word separators, first option of
`[a:b]`, lowercased tokens.

**Test 1 (line-final `-dy`).** 2x2 table over all tokens of P0 lines with >= 2 tokens:
line-final vs non-final x ends in `dy` vs not. Statistic: odds ratio (OR) with two-sided
Fisher exact p. Control A: 10,000 permutations that reassign which token of each line is
"final" (one per line). Control B: the same OR for 15 fixed suffixes. Secondary: the same
table separately for Currier A and B pages. Gate: replicated if ZL OR >= 1.3 with
p < 1e-6 and IT OR >= 1.2 with p < 0.01; not replicated if ZL OR <= 1.0 or p >= 0.01.

**Test 2 (neighbour MI).** Tokens with corpus frequency >= 20 kept, others pooled as RARE.
Pair sets: adjacent tokens within a line; the last token of a line paired with the first token
of the next P0 line when the paragraph continues. Statistic: plug-in mutual information
(MI, bits) and D = MI_within - MI_across. Null: 10,000 permutations shuffling tokens within
each page while keeping line lengths. Gate: replicated if D_obs > 99th percentile of the null
in both ZL and IT with p_perm <= 0.01.

**Test 3 (Currier discriminant).** Per page score s = (n_edy - n_aiin)/(n_edy + n_aiin + 1);
predicted B if s > 0. Evaluated against ZL labels by accuracy and AUC; two-sided permutation
p from 10,000 label shuffles. Gate: replicated if accuracy >= 0.75, AUC >= 0.85 and p < 0.001.
Control: the same pipeline with the fraction of `qo-` initial tokens.

## Results

### Finding 1 - line-final `-dy`: NOT REPLICATED (as stated)

| corpus | final `dy` | final other | non-final `dy` | non-final other | OR | Fisher p |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 609 | 3,273 | 5,467 | 24,624 | **0.838** | 1.3e-4 |
| IT | 608 | 3,273 | 5,469 | 24,102 | **0.819** | 1.4e-5 |

The effect is significant but in the **opposite direction**: `-dy` words are *depleted* at
line ends. The within-line permutation null has median OR 0.939 (ZL; q99.9 = 1.068) and 0.933
(IT; q99.9 = 1.064); the observed values sit at the 0.4th and 0.05th percentile - more depleted
than a random within-line position. Merging `=` loci into the previous line (IVTFF Table 8)
leaves the conclusion unchanged (ZL OR 0.841, p = 1.9e-4; IT OR 0.823, p = 2.6e-5).

The method is not blind to line-final effects: the fixed suffix control gives, in ZL,
`-am` **OR 23.5** (p ~ 1e-299), `-al` 1.14, `-dain` 1.08, `-y` 0.92, `-aiin` 0.88,
`-dy` 0.84, `-or` 0.44, `-ol` 0.43, `-edy` 0.42, `-ey` 0.32. `-am` is the only massive
line-final excess, matching the repository's own `m`-form observation (see comparison below).

**Secondary, pre-registered stratification - a real excess exists, but only in Currier A:**

| corpus / pages | OR | Fisher p |
|---|---:|---:|
| ZL, Currier A pages (1,522 lines) | **2.186** | 4.3e-16 |
| ZL, Currier B pages (2,325 lines) | **0.695** | 3.1e-11 |
| IT, Currier A pages (ZL labels, 1,522 lines) | **2.142** | 2.4e-15 |
| IT, Currier B pages (ZL labels, 2,324 lines) | **0.680** | 1.5e-12 |

So "line-final `-dy` excess" is true on A pages and false on B pages; the pooled claim is
rejected. This is a page-level association with the Currier group, not a causal account.

**Junction affinity (exploratory, no gate).** When a line ends in a `dy` word, the next line
starts with a `dy` word more often than expected: ZL 99 vs 72.8 expected (OR 1.56, p = 6.0e-4),
IT 97 vs 73.3 (OR 1.49, p = 1.7e-3). Among suffix-2 matches at junctions the leading suffixes
are `in` (112) and `dy` (89) in ZL. So `dy` participates in a *pairing* excess at line
junctions even though its marginal frequency at line ends is low.

### Finding 2 - within-line neighbour MI vs across line breaks: REPLICATED

Token MI (vocabulary 259 types + RARE in ZL, 264 in IT):

| corpus | MI within (bits) | MI across (bits) | D | null D median | null D q99 | p_perm |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 0.872 | 0.863 | **+0.0093** | -0.885 | -0.814 | 1e-4 |
| IT | 0.879 | 0.893 | **-0.0138** | -0.873 | -0.804 | 1e-4 |

Caveat: the plug-in MI estimator is heavily biased upward at these sample sizes, which is why
the null D is strongly negative and why the raw within-vs-across difference is small (and even
negative in IT). What is robust in both transcriptions is that the observed MI at line breaks
is far below what random within-page pairing produces (0th percentile of its null in both).

The pre-registered character-level control (last character of word i vs first character of
word i+1) avoids most of that bias: ZL MI within 0.198 vs across 0.0615 bits, D = 0.1366
(null q99 = -0.0266, p = 1e-4); IT 0.1815 vs 0.0494, D = 0.1321 (p = 1e-4).

Re-running the original implementation's own diagnostic (boundary sandhi MI with matched-N
debiasing, from the audit code of the marceloadryao fork) gives, for Currier B pages:
ZL intra excess 0.2416 bits vs cross 0.0080 (drop ratio **0.033**), IT 0.2245 vs 0.0122
(drop ratio **0.054**). Cross-line dependence is 3-5 % of within-line dependence.

### Finding 3 - Currier A/B suffix discriminant: REPLICATED

197 labelled pages (114 A, 83 B), ZL:

| evaluation | pages | accuracy | AUC | permutation p |
|---|---:|---:|---:|---:|
| main (all labelled pages) | 197 | **0.843** | **0.992** | 1e-4 |
| pages with >= 20 suffix tokens | 84 | 0.750 | 1.000 | 1e-4 |
| IT tokens, ZL labels | 195 | 0.846 | 0.991 | 1e-4 |
| control: `qo-` initial fraction | 197 | 0.416 | 0.733 | 1e-4 |

Page means: Currier A has 0.20 `-edy` and 11.2 `-aiin` tokens per page; Currier B has 46.3
`-edy` and 27.0 `-aiin`. The discriminant is essentially an `-edy` detector: `-edy` is nearly
absent in A and very common in B. The `qo-` control also reaches significance but with a much
lower AUC, so the A/B split is not merely "any frequency feature separates pages".

## Comparison with repository numbers

| repository statement (source) | repository | this work |
|---|---:|---:|
| Suf2 junction suffix match ratio, Currier B, ZL (fins-de-ligne RAPPORT) | 1.2082 | **1.171** |
| Suf2 junction suffix match ratio, Currier B, IT (same) | 1.1646 | **1.206** |
| long `dam` forms at line ends vs strictly interior (dam-en-fin-de-ligne RAPPORT): 49/2,847 vs 19/18,899 | OR ~17 | `-am` OR **23.5** (ZL) |
| neighbour resemblance excess, A / B (message-ou-generateur RAPPORT) | +0.012 / -0.001 bits | D +0.009 (ZL all pages); char-level within 0.198 vs across 0.061 |
| MI measure reliability (2027-01-02-signes-interchangeables PROTOCOLE) | flagged unreliable on short texts | agrees: estimator bias is large; I rely on nulls and char-level control |

My independent Suf2 reimplementation lands within 0.04 of the repository's published ratios
in both transcriptions, and the direction of the m-form line-end excess matches. The
repository itself states that the Suf2 excess persists descriptively but yields no reliable
line-ordering rule.

## Limitations

- ZL and IT are two readings of **one** manuscript, not independent samples; they share the same Currier page labels.
- Plug-in MI is biased; the permutation null is what carries the inference, and the nulls differ between the original (global shuffle of second elements) and this work (within-page shuffle). The Suf2 ratio depends strongly on that choice: 0.75 under a full token shuffle, 1.09 under a within-page shuffle of final tokens only, 1.17-1.21 under the original's global shuffle of second elements.
- Currier labels are page-level, taken from ZL comments only; 30 unlabelled pages are excluded and the first comment on a page wins.
- No external known-answer corpus (Latin prose, Timm-Schinner generator) was run in this workstream; the internal controls are `-am` (line-final) and `qo-` (page classification).
- The repository is a 161-study notebook. Exact original implementations were located only for the Suf2/sandhi-MI diagnostics (via the marceloadryao fork's code). Findings 1 and 3 were matched to the closest repository material rather than to a single canonical script.
- P0-only restriction, uncertain spaces treated as separators, and first bracket options are conventions that a different normalisation could change.

## Next test

1. Add known-answer corpora (Timm-Schinner generator and Latin prose) and calibrate the MI drop ratio and the A/B discriminant thresholds on them.
2. Test the Currier-A-specific line-final `-dy` excess on the GC transcription and on paragraph-final vs mid-paragraph lines to see whether it is a section/layout effect.
3. Re-run Suf2 with the original loader and pair construction exactly, to close the remaining 0.03-0.04 gap on the published ratios.

## Files

`PRE-REGISTRATION.md` (hashed before computation), `src/ivtff.py` (reused B1 parser),
`src/parse.py`, `src/analysis.py` (three primary tests), `src/addendum.py` (secondary checks),
`src/original_audit.py` (reimplementation of the original Suf2/sandhi-MI diagnostics),
`src/junction_profile.py`; results in `data/results.json`, `data/addendum_results.json`,
`data/original_audit_results.json`, `data/junction_profile.json`.
Reproduce: `cd src && python3 analysis.py && python3 addendum.py && python3 original_audit.py && python3 junction_profile.py`.
