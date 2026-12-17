# PRE-REGISTRATION - B9 paragraph chaining

Workstream B9 of the Voynich assault, 2026-12-16. Folder: `wave5/b9-paragraph-chain/`.
Written before any pair-level dependence statistic was computed. Before writing I
only inspected the paragraph records' structure: field schema, counts of
paragraphs and pages, per-page paragraph counts, and how many consecutive
paragraph pairs on a page are line-adjacent (533 pairs on 207 pages in ZL, 38 of
them with an intervening non-P line; 566 pairs on 206 pages in IT). No word
co-occurrence, transition, or mutual-information value had been computed.

Question: does a paragraph's initial word depend on the previous paragraph's
final word (paragraph chaining, proposed as the next test in B7)? And is any such
dependence large compared with ordinary within-paragraph dependence?

## Data (fixed)

- Voynich: `wave4/b7-paragraphs/data/paragraphs_zl.jsonl`
  (md5 f4dcf6fffa5609bf8593a1ceb1099dad) and `paragraphs_it.jsonl`
  (md5 3c9b59e1d4bf91b0feec7b049d392aa3), produced by B7's `build_dataset.py`
  from ZL3b-n.txt / IT2a-n.txt with the IVTFF 6.9 paragraph definition. ZL is
  primary, IT the replication.
- Latin controls, the same Gutenberg texts B7 used, in the same folder:
  Caesar *De Bello Gallico* I-IV (md5 decf29b36e813dd1dd592ff2a02df3bf) and
  V-VIII (md5 822bbe7d6d6dc223d198dca0297e78f9), pooled; Augustine
  *Confessiones* (md5 fcb248f46a820691ff12207ed04ed040). Parsed exactly as in
  B7's `latin_control.py`: text between the Gutenberg markers, blocks of
  non-empty lines, blocks with fewer than 20 clean words dropped.
- Generator control: the TIMM corpus (Timm/Schinner self-citation generator
  text) from `wave3/c4-battery/data/corpora_full.json`
  (md5 820a8576efe6e3783af33467a43a1563), a list of token lines.

These files are read-only inputs; everything B9 writes stays in this folder.

## Paragraph order and chain pairs (fixed)

A page's paragraphs are ordered by their starting line (`start` field). A
**chain pair** is two consecutive paragraphs (p, q) on the same page, in that
order: u = last clean word of p, v = first clean word of q. Pages with one
paragraph contribute nothing. Chain pairs do not cross page boundaries.

Pair sets (per corpus):

| name | pair (u, v) |
|---|---|
| CHAIN | consecutive paragraphs on a page (primary) |
| CHAIN_ADJ | CHAIN restricted to q.start = p.end + 1 (line-adjacent) |
| FF | first word of p, first word of q |
| LL | last word of p, last word of q |
| WI | first word of p, last word of p (within paragraph) |
| LINE | last word of line l, first word of line l+1, within a paragraph |
| ADJ | every adjacent word pair inside a paragraph |

Counts in ZL: CHAIN 533, CHAIN_ADJ 495, FF 533, LL 533, WI 740, LINE 3,377,
ADJ 34,027. In IT: CHAIN 566, CHAIN_ADJ 529, FF 566, LL 566, WI 772, LINE about
3,346, ADJ about 33,639.

Latin: the whole work is one sequence (no pages): CHAIN = consecutive
paragraphs. Caesar pooled has 459 paragraphs (458 pairs), Augustine 1,105
(1,104 pairs). A secondary matched analysis ("pseudo-pages", reported only)
cuts the Latin paragraph sequence into blocks whose sizes are the ZL per-page
paragraph counts (taken in the manuscript order of the pages, cycled), so
CHAIN/LINE/ADJ are computed inside blocks exactly as for the Voynich.
TIMM: the flat TIMM token stream is cut into the ZL page/paragraph skeleton -
each ZL paragraph takes the next n_words tokens of the TIMM stream - so the
generator has exactly the voynich page and paragraph sizes.

## Statistics (fixed)

For a pair list ((u_i, v_i)), i = 1..N, all words lowercased:

- F(w) = first letter, L(w) = last letter.
- MI(X;Y) = plug-in mutual information in bits, from observed counts.
- NMI = MI / min(H(X), H(Y)), H = plug-in entropy (0 if min(H) = 0).
- **M_letter** = MI(L(u); F(v)). Primary statistic.
- **M_first** = MI(F(u); F(v)).
- **OR_G** = odds ratio of the 2x2 table gallows x gallows, gallows = first
  letter in {p, t, k, f} (Haldane 0.5 in all cells if any cell is 0).
- **M_type** = MI(u; v) at word-type level.
- **EQ** = fraction of pairs with u = v.
- **R2** = number of ordered pair types with count >= 2.
- **dLL** = cross-validated predictive gain of a backoff bigram over the
  marginal, in bits per pair. Fold = i mod 10 (10 folds). On the training folds:
  p0(v) from training v counts, add 0.5 over the training v vocabulary plus one
  unseen bucket; p(v|u) = (n(u,v) + 4*p0(v)) / (n(u) + 4). Score =
  mean log2 p(v|u) - mean log2 p0(v) on the held-out fold. Positive = the
  predecessor helps predict the successor.

## Null models (fixed)

Second elements are redistributed while first elements and the block structure
stay fixed. B = 1000 permutations, numpy PCG64, seed 20261216; one independent
stream per (corpus, pair set), seeded 20261216 plus the index of the pair set in
the alphabetical order of the names above (ADJ 20261216, CHAIN 20261217, ...).

- **Null W (primary, within page)**: CHAIN, FF, LL - uniformly permute the page's
  paragraph order and rebuild the pairs from the permuted order. WI - pair each
  paragraph's initial with the final of a uniform permutation of the page's
  paragraphs. LINE, ADJ - permute the second elements among the page's pairs of
  that set.
- **Null S (section level, secondary)**: for each section, shuffle all its
  paragraphs uniformly, deal them into the observed page slots (each page keeps
  its number of paragraphs), rebuild CHAIN. Applied to M_letter only.
- Latin: Null W with the whole work as one block (paragraph order shuffle);
  the pseudo-page analysis uses the pseudo-page blocks. TIMM: Null W as in ZL.

One-sided p = (1 + #{null >= observed}) / (1 + B) for M_letter, M_first,
M_type, EQ, R2, dLL (greater); OR_G is two-sided,
2*min(p_greater, p_less) capped at 1.

## Confirmatory family and decision rules (fixed)

Family F1 (ZL only): the five tests M_letter, M_first, OR_G, M_type, dLL on
CHAIN. Holm correction at family alpha 0.05.

"Paragraph chaining exists" requires all of:
1. M_letter on CHAIN in ZL has p <= 0.01, is significant after Holm within F1,
   and its excess NMI (NMI observed minus null mean) is >= 0.02;
2. in IT, M_letter on CHAIN has p <= 0.05 and excess NMI >= 0.01 (replication).

If (1) holds but (2) does not, the claim is reported as "ZL only". If the effect
is negative in both transcriptions, the deliverable is the negative result with
the detection threshold: the null 95th percentile expressed as excess NMI, i.e.
any dependence stronger than that would have been detected at the 5% level.

Effect thresholds are justified as follows: at N = 533 and the observed letter
marginals, NMI = 0.02 corresponds to 0.02 * min(H) bits; min(H) is about 2 bits
for the initial-word first letter (B7: 82% gallows) and about 3 bits for the
final-word last letter, so the threshold is roughly 0.04-0.06 bits of MI - a small
but not negligible dependence for a boundary slot.

Comparisons (descriptive, not claims): excess NMI of CHAIN vs WI, LINE and ADJ.
For the three larger sets, 200 subsamples of N = 533 pairs are drawn without
replacement, each with B = 100 permutations, and the mean excess NMI is reported
(this matches the sample size of the primary test). A "comparable to
within-paragraph line-boundary dependence" statement is made if the CHAIN
excess NMI is >= 50% of the LINE excess at matched N, and "much weaker" if it is
below 20%.

Power check (secondary): synthetic chain pairs with a copy mechanism - with
probability q the successor copies the predecessor, otherwise it is drawn from
the observed CHAIN successor marginal; q in {0.05, 0.1, 0.2}; 100 replicates,
B = 100; detection = p <= 0.05 for M_letter. This gives the power of the primary
test against a known dependence.

## Reporting (fixed)

- ZL first, then exactly the same analysis on IT.
- Every statistic with N, observed value, null mean, null 95th/99th percentile,
  excess, NMI excess and p. Negative results with the same detail as positive ones.
- Descriptive section breakdown (M_letter excess NMI per section, sections with
  N >= 20 pairs), Currier A/B breakdown, Latin and TIMM controls.
- All numbers in `data/` (JSON/CSV), code in `src/`, report in `REPORT.md`.

## Limitations (known in advance)

- Paragraph boundaries are transcriber decisions and ZL/IT disagree on 32
  paragraphs.
- 533 chain pairs is a small sample for word-type level statistics; the letter
  level is the powered level, and the power check quantifies this.
- Pages with many short paragraphs (astronomical circular pages, f67r2, f49v)
  have uncertain reading order; CHAIN_ADJ is the sensitivity analysis.
- A paragraph sequence on a page is not the same discourse unit as a Latin
  prose paragraph; the Latin control is a reference, not a matched corpus.
- No conclusion about meaning is drawn anywhere.


## Amendment 1 (2026-12-16, before any pair-level dependence statistic was computed)

CHAIN_ADJ is a subset of CHAIN whose pair positions are fixed by the observed line
adjacency; applying a paragraph-order shuffle to it would change which pairs are
line-adjacent. It therefore uses the exchange null: within each page, the second
elements are permuted among the CHAIN_ADJ pairs (the same exchange null as LINE
and ADJ). The paragraph-order shuffle applies to CHAIN, FF and LL as stated above.
