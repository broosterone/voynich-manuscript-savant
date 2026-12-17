# Pre-registration - D4: scribe attribution from text features

Date: 2026-12-16. Written **before** any clustering was run on the data.
Workstream: D4 scribes, Voynich assault. Folder: wave4/d4-scribes/.

## Question

Lisa Fagin Davis identified 5 hands paleographically. Using only page-level
text features - no hand labels - do the pages cluster into about 5 groups, into
2 groups (the Currier A/B split), or into some other structure?

## Data

- Primary: `ZL3b-n.txt` (EVA transliteration, ZL 3b). Only paragraph loci
  (locus kind `P`: `@P`, `+P`, `=P`, `*P`) are used; label (`L`) and radial
  (`R`) loci are excluded.
- Inclusion: page has >= 50 cleaned word tokens AND Currier language `$L` in
  {A, B} for the primary Currier comparison. Expected n ~ 189 pages.
- Robustness set: all pages with >= 50 tokens regardless of `$L`.
- Replication transcription: `IT2a-n.txt` (EVA-T), same rules.
- `GC2a-n.txt` (v101) is not used: it uses a different alphabet and there is no
  pre-registered crosswalk to EVA.
- Hand metadata in the file headers is **not used anywhere**: not as a feature,
  not as a clustering input, not as an evaluation target. Clustering is blind
to it. The only external label used for evaluation is the Currier A/B label.

## Text cleaning (implemented in src/ivtff.py)

Inline comments `<!...>` removed; `<%>`/`<$>` paragraph markers removed;
`[a:b]` alternatives reduced to the first reading `a`; `{...}` uncertain
readings keep their inner characters; `@nnn;` code markers removed;
`<->` and `,` treated as word separators; apostrophes removed; tokens
containing `?` dropped; only tokens matching `^[a-z]+$` kept.

## Page features

Per page, from its cleaned tokens (n = token count):

1. **Suffix classes**: the 20 most frequent 2-character word-final sequences
   and the 20 most frequent 3-character word-final sequences computed once
   over the pooled corpus of included pages. Per-page value = count of tokens
   ending in that suffix / n. (40 dims)
2. **h2**: plug-in conditional entropy H(c_i | c_{i-1}) of characters inside
   tokens, from the page's character-bigram counts.
3. **TTR**: types / tokens.
4. **Herdan C**: ln(types) / ln(tokens).
5. **Word length**: mean and standard deviation of token length in EVA
   characters, fraction of tokens of length <= 3, fraction of length >= 8.

Feature sets:
- FS1 = suffix classes only (40 dims).
- FS2 = FS1 + h2 + TTR + Herdan C + mean length + sd length + short fraction
  + long fraction (46 dims).
- Preprocessing: each feature z-scored across pages. No other transform for
  k-means / diagonal GMM. For the full-covariance GMM robustness check only,
  z-scored FS2 is reduced to 10 principal components.

## Clustering

- **k-means**, k = 2..10, Euclidean, 200 restarts, fixed seed 0. Primary k
  selection: maximum mean silhouette. Calinski-Harabasz reported as secondary.
- **Gaussian mixture (GMM)**, k = 1..10, diagonal covariance, 20 restarts,
  fixed seed 0. Primary k selection: minimum BIC.
- Forced k = 2 and k = 5 solutions are also reported for both methods.
- Agreement with Currier A/B: adjusted Rand index (ARI) and normalised mutual
  information (NMI); best-match accuracy (Hungarian matching) as a secondary
  descriptive number.
- Implementation: pure numpy/scipy (sklearn is not installed); the EM and
  k-means code lives in src/cluster.py and uses only documented formulas.

## Controls

1. **Permutation null for ARI**: 1000 random permutations of the Currier labels.
   p = (1 + #{null ARI >= observed}) / 1001.
2. **Token-resampling null**: 100 synthetic corpora. Each synthetic page has the
   same token count as a real page but its tokens are drawn with replacement
   from the pooled token distribution (no page-specific structure). The whole
   pipeline (features, k-means, GMM) is rerun. Report the null distribution of
   the BIC-best k, the silhouette-best k, maximum silhouette and BIC gain over
   k = 1. The observed value must exceed the 95th percentile to count as
   structure beyond sampling noise.
3. **Split-half stability**: odd and even text lines of each page are split into
   two independent feature sets; both halves are clustered with the full-data
   BIC-best k (GMM); ARI between the two half assignments measures reliability.
   Threshold: ARI >= 0.50 = reliable.
4. **Cross-transcription replication**: pages present in both ZL and IT are
   matched by page ID; ARI between the ZL and IT cluster assignments at k = 2
   and at the BIC-best k, and Currier agreement in each transcription.

## Decision rules

- **2-structure supported** if the BIC-best k is 2 or 3 AND ARI(k=2 vs Currier)
  >= 0.30 with permutation p <= 0.01.
- **5-structure supported** if the BIC-best k is 4, 5 or 6 AND split-half ARI
  at that k is >= 0.50 AND ARI(k=5 vs Currier) < 0.30 (i.e. the five groups are
  not merely a refinement of Currier).
- Otherwise the result is **other structure** (report which k) or **no reliable
  structure**. A negative result is a deliverable.
- All k values are reported; thresholds are not changed after seeing results.
