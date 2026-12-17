# D3 page order - REPORT

Workstream D3 (page order), wave 4 of the Voynich assault, 2026-12-16.
Folder: `wave4/d3-page-order/`. Pre-registration: `PRE-REGISTRATION.md` (written before any
order-dependent statistic was computed). No word is assigned a meaning anywhere in this work.

## Question

1. What does Layfield & Davis 2026, "Singulion Structure and the Voynich Manuscript"
   (Digital Medievalist 19, DOI 10.4000/16k0a), claim about the page order of the Voynich MS,
   and what reordering does it actually provide?
2. Which measurements from waves 1-3 depend on the current folio order, and which do not?
3. Does the paper's reordering change an order-dependent measurement, and how large can a
   page-order effect be at all (permutation bound)?

## 1. The paper

Full text: `src/singulion.pdf` / `src/singulion.txt` (open access, CC BY 4.0).

**Claim.** The Voynich manuscript was not meant to be bound as nested quires but as a stack of
single bifolia ("singulions"), each read as four consecutive pages (first leaf recto/verso, then
second leaf recto/verso, e.g. 10r 10v 15r 15v). The argument combines codicology (illustrations
crossing the gutter between non-consecutive conjoint pages; all four pages of a bifolium written
by one scribe) with Latent Semantic Analysis (LSA): in known nested manuscripts, page similarity
is high for confoliate (r/v of the same leaf) and facing pages and low for conjoint (inner pages
of a bifolium) pages; in the Voynich it is confoliate ~ conjoint > facing (Table 10: overall
confoliate 0.383, facing 0.298, conjoint 0.433; confoliate/facing p = 0.005, Table 11).

**Reordering actually given.** Only for two quires, by exhaustive search over bifolium
permutations on the LSA facing score (Table 14):

- Quire 13 (balneological, ff. 75-84), best of 120: 77|82, 78|81, 75|84, 76|83, 79|80
  (facing score 0.517 vs 0.461 current, +12.1%).
- Quire 20 (marginal stars, ff. 103-116), best of 720: 105|114, 104|115, 106|113, 107|112,
  108|111, 103|116 (0.526 vs 0.438, +20%).

No global order is proposed; the other quires stay as bound. The sequences are hypotheses
(the authors qualify RQ2 as "may be"), motivated by LSA score plus visual cues (enlarged
initial glyphs on f76r and f105r, blank f116v at the end).

## 2. Data

- ZL3b-n.txt (shared read-only), P0 prose loci: 227 pages, 3,885 lines, 33,935 tokens after
  the C4/E3 token filter (`^[a-z]{1,20}$`). 203 pages carry P0 text; 24 do not (astronomical
  diagrams, fRos, f116v).
- Paper Table 5 bifolium list (50 fully extant bifolia identifiable in the printed table; the
  prose says 52 - a minor internal count discrepancy that does not affect anything below).
- IT2a-n.txt used only for the exploratory replication in section 5.

## 3. Audit of waves 1-3: which measurements depend on page order

Classification: **ORDER-DEPENDENT** = uses the sequence across page boundaries or page
adjacency; **GROUPING-DEPENDENT** = uses page identity or section membership but not sequence;
**ORDER-INDEPENDENT** = within-line / within-word / global multiset statistics.

| wave | workstream | key measurements | class |
|---|---|---|---|
| 1 | A1 anchors | provenance timeline, archival leads | ORDER-INDEPENDENT |
| 1 | B1 corpus | ZL/IT alignment on (page, line), per-page disagreement, page profiles | ORDER-INDEPENDENT (page identity, no adjacency) |
| 1 | B2 zodiac | month labels per diagram, token recurrence across diagrams, clock consistency within diagram | GROUPING-DEPENDENT |
| 1 | C1 Naibbe | control cipher corpus | not MS-order (control) |
| 1 | D1 imaging | scan inventory | ORDER-INDEPENDENT |
| 1 | E2 literature | inventory | ORDER-INDEPENDENT |
| 2 | B6 line grammar | suffix x position, first word, controls | ORDER-INDEPENDENT (within-line) |
| 2 | C2 solver | calibration on Naibbe control | not MS-order (control) |
| 2 | E1 bounds | edge coupling, within-line dependency, MDE/power | ORDER-INDEPENDENT (within-word/within-line) |
| 2 | E3 replication | T1 line-final -dy | ORDER-INDEPENDENT (within-line) |
| 2 | E3 replication | T2 neighbour MI, within line vs **across line break** | **ORDER-DEPENDENT** (across pairs use line and page adjacency) |
| 2 | E3 replication | T3 Currier A/B discriminant | GROUPING-DEPENDENT |
| 3 | A2 Kircher | correspondence finding aid | ORDER-INDEPENDENT |
| 3 | A3 marginalia | readings, month-name scores | ORDER-INDEPENDENT (page-specific) |
| 3 | B3 labels | label catalog, repeats vs page-shuffle null | GROUPING-DEPENDENT |
| 3 | B5 sections | section vocabulary profiles, page-shuffle null | GROUPING-DEPENDENT |
| 3 | C4 battery | F1-F4, F6-F10 (entropies, Zipf, within-line MI, edge, position, hapax, length) | ORDER-INDEPENDENT |
| 3 | C4 battery | **F5 MI across break** | **ORDER-DEPENDENT** |
| 3 | C5 Schwartz | generator reproduction of residual anomalies | ORDER-INDEPENDENT |

So across waves 1-3 exactly two computed measurements are page-order-dependent: the
across-break component of E3 Test 2 and C4 feature F5 - both are boundary-glyph couplings at
line/page junctions, and both are the same family as S1 below. Section assignment and page
profiles (B2, B3, B5, E3-T3) depend on grouping, not on sequence: a physical reordering would
move whole pages with their labels and change none of those statistics. Within-line findings
(B6, E1, C4 F1-F4/F6-F10, E3-T1) are invariant by construction.

## 4. Recomputing an order-dependent measurement under the paper's reordering

**Statistics.** S1 = C4-F5 exactly (greedy EVA glyph boundary coding, last glyph of line i to
first glyph of line i+1, all P0 line junctions, Delta = MI - mean of 999 b-side permutations).
S2 = the same coding restricted to page junctions (the 202 boundaries between consecutive
non-empty pages). Baseline S1: Delta = +0.0161 bits (MI 0.0604, null 0.0443, n = 3,884).
Baseline S2: Delta = -0.0229 bits (MI 0.2261, null 0.2490, n = 202) - not distinguishable from
its null (null SD 0.0321).

**Effect of the paper's reordering** (`data/results_main.json`):

| variant | S1 Delta | S1 change vs baseline | S2 Delta | S2 change vs baseline |
|---|---|---|---|---|
| baseline | +0.01610 | - | -0.02289 | - |
| Q13 reordered | +0.01609 | -0.00002 (0.01 SD) | -0.00302 | +0.01987 (0.61 SD) |
| Q20 reordered | +0.01587 | -0.00023 (0.18 SD) | -0.01511 | +0.00778 (0.24 SD) |
| both | +0.01569 | -0.00041 (0.32 SD) | +0.00399 | +0.02688 (0.83 SD) |

**Permutation bound** (10,000 random page permutations, page text intact):

| statistic | mean | SD | q01 | q99 | min | max | baseline percentile |
|---|---|---|---|---|---|---|---|
| S1 MI | 0.0597 | 0.0013 | 0.0569 | 0.0628 | 0.0550 | 0.0648 | 71.9 |
| S2 MI | 0.2477 | 0.0324 | 0.1791 | 0.3316 | 0.1435 | 0.4235 | 26.2 |

The paper's reorderings sit at percentiles 74.2 / 64.6 / 66.8 (S1) and 49.4 / 34.0 / 57.0 (S2),
i.e. indistinguishable from arbitrary page orders. By the pre-registered rule (< 1 bound SD)
both measurements count as robust, but S2 is simply too noisy to carry information: its full
permutation range is ~0.14-0.42 while the paper's reordering moves it by 0.03. The within-page
junction multiset (3,682 pairs) is provably unchanged by any page permutation; only the 202 page
junctions can move, which is why S1 barely reacts (its null mean varies with SD 0.0003 across
permutations; S2's with SD 0.0031).

**Exhaustive within-quire search** (all 120 Q13 and 720 Q20 singulion permutations,
`data/results_exhaustive.json`):

| quire | S2 rank of paper sequence | S2 percentile | S2 q95 | S1 rank | S1 percentile |
|---|---|---|---|---|---|
| Q13 (120) | 9 | 92.5 | 0.0480 | 2 | 98.3 |
| Q20 (720) | 174 | 75.8 | 0.0328 | 189 | 73.8 |

Pre-registered support criterion (S2 above q95, q97.5 for the combined claim): Q13 is not
supported on S2 (92.5 < 95), Q20 is not supported (75.8), so the combined claim fails. Q13's
sequence is 2nd of 120 on S1, but S1's variation across permutations is tiny (SD 0.0012), so
that rank is descriptive, not a replication of the paper's LSA criterion (which is a page-text
cosine, not a boundary-glyph MI).

## 5. Page similarity (descriptive, pre-registered as G)

TF-IDF cosine of page word vectors (no stop-word removal), over the 50 extant bifolia of Table 5
(`data/results_tfidf.json`), ZL:

| class | n pairs | mean cosine |
|---|---|---|
| confoliate | 85 | 0.187 |
| conjoint | 40 | 0.195 |
| facing (current order) | 81 | 0.137 |

Conjoint - facing = +0.058, label-permutation p = 0.030 (two-sided). Qualitatively this matches
the paper's Voynich pattern (conjoint ~ confoliate > facing), and an exploratory IT replication
gives +0.058, p = 0.025.

**Control (exploratory, post hoc):** conjoint pages share a bifolium and therefore a scribe
(Davis: one hand per bifolium), while facing pages may cross a scribal boundary. Stratifying
pairs by shared Currier A/B label, the gap collapses: same-Currier conjoint (n = 39) 0.187 vs
facing (n = 59) 0.172, difference +0.015, p = 0.60; the cross-Currier facing pairs (n = 22) have
mean 0.043. So the conjoint > facing pattern in the simple analysis is largely explained by
shared scribal/language homogeneity, not by reading order.

## Limitations

- Our boundary-glyph MI is not the paper's LSA cosine. S1/S2 capture local textual continuity at
  junctions, not global topical similarity; a sequence can be "wrong" for LSA and invisible to
  MI (and vice versa).
- S2 uses only 202 page junctions; its permutation noise (SD 0.032) is larger than any effect
  the paper's reordering could produce. Absence of a detectable effect is not evidence against
  the singulion hypothesis.
- The MI-gap at page boundaries is negative in the current order (not significant): page breaks
  tend to fall where glyph coupling is weaker, which is itself consistent with pages being
  meaningful units - but this is equally true under any page permutation (all exhaustive
  permutation means are negative).
- The paper's LSA evidence is not independently reproduced here; the TF-IDF check is a coarse
  stand-in, and its only robust pattern is confounded with Currier language.
- The paper's count of "52 extant bifolia" does not match the 50 pairs recoverable from its
  Table 5 as printed.

## Next test

- Fetch the earlier Layfield & Davis 2026 paper (Digital Humanities Quarterly 20(1)) and repeat
  the TF-IDF check with LSA exactly as they define it (their stop-word heuristic, 40-word
  documents, k = 75), with a Latin nested-quire control (Aberdeen Bestiary structure is in
  their Table 3) to see whether the conjoint/facing difference survives Currier stratification
  in their own estimator.
- If a singulion reading is adopted, rerun the section-vocabulary (B5) and label (B3) analyses
  on paragraph text joined in singulion order to test whether paragraph continuation across
  pages improves the language-model fit - a sharper order-dependent test than boundary MI.

## Files

- `PRE-REGISTRATION.md` - thresholds and analyses fixed before computation
- `src/ivtff.py` - P0 parser; `src/lib.py` - S1/S2 statistics; `src/analyze.py` - baseline,
  variants, permutation bound; `src/exhaustive.py` - 120/720 within-quire searches;
  `src/tfidf.py`, `src/tfidf_control.py` - page similarity and Currier control;
  `src/diagnostics.py` - invariance and null-mean diagnostics
- `src/singulion.pdf`, `src/singulion.txt` - the paper
- `data/results_main.json`, `data/results_exhaustive.json`, `data/results_tfidf.json`,
  `data/results_tfidf_control.json`, `data/diagnostics.txt`, `data/paper_reordering.csv`
