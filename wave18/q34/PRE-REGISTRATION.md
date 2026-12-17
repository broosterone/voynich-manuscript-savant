# Q34 - Independently verifiable grouping rules for inflections - PRE-REGISTRATION

Workstream Q34, wave 18, Voynich assault, 2026-12-17.
Folder: wave18/q34. Written before any target statistic of this workstream was computed.

## Source of the question

Q34 (open questions map, from S129 / docs/PISTES.md "Apres l'etude 129"):

> S129: a reading that supposes inflections must provide an independently verifiable
> grouping rule before the words are interpreted.

S129 ("Une plante, deux qualites") tested a necessary condition: on at least half of 95
botanical faces (IT strict, hand 1, class A), the first twelve prose groups should contain
both quality axes, each coded by two distinct words out of two possible ones (2+2 codes).
The maximum over all post-hoc 2+2 word lists was 20/95, far below the pre-registered
threshold of 48. S129's own scope admits that a quality hidden in a termination, a
combined notation or several inflections escapes the test. Q34 asks what a grouping rule
for such variants would have to look like to be verifiable independently of the reading.

## Operational question

If a reading is allowed to group word forms into morphological classes with a fixed,
text-internal rule G before interpreting them, does the S129 formula test become passable,
and is the grouping distinguishable from an arbitrary grouping of the same granularity?

Two parts:
- A (empirical, on S129's own openings): extend S129's exhaustive 2+2 search from words to
  classes of a pre-registered grouping rule G, with and without free repair of unreadable
  places, against matched random groupings.
- B (criteria): state what "independently verifiable" must mean, and check each candidate
  rule against it, including specificity against controls.

## Data

- S129 openings: research/2026-12-15-formule-des-simples/resultats/openings.csv from
  alxbouchard/voynich-research (read-only copy in src/codex_openings_full.csv). Four samples
  IT-strict, ZL-strict, ZL-join, ZL-split; per source 127 faces, of which the main sample is
  hand 1, class A: 95 faces (45 fit + 50 check). Each row gives the twelve opening slots as
  words with '?' for unreadable places (missing = number of '?'), plus the loci and page.
- S129 published results (ceilings.csv, audit.json, support.csv, frequency.csv, tables.csv)
  are used only for validation and comparison of my implementation.
- Controls for specificity come from the matched random partitions described below (no
  external corpus is needed for part A). For part B the existing wave results are cited
  (see "Relevant prior waves").

## Grouping rules G (fixed before counting; primary K = 13)

Each rule maps every word type to a class label. For every rule the 12 most frequent
classes by token count in the analysed face set are kept and all other tokens are pooled
into OTHER (K = 13), as in our G2 suffix grammar. Classes are defined on the surface form
only. No class uses frequency of co-occurrence with another class.

1. suf1: last character (whole word if length 1).
2. suf2: last two characters (whole word if shorter). Primary rule.
3. suf3: last three characters (whole word if shorter).
4. stem2: word minus its last two characters (whole word if length <= 3).
5. pref2: first two characters (whole word if shorter).
6. edit1: connected components of the edit-distance-1 graph on word types (a pair is
   linked when one insertion, deletion or substitution turns one into the other);
   components of size >= 2 form classes, all other words are OTHER.
7. suf2-short: last two characters of words with at most 8 characters, whole word
   otherwise (tests whether long words drive a suffix rule).

Sensitivity (not primary): K = 20 (19 top classes + OTHER) for suf2, stem2, edit1;
K = 13 with all classes (no OTHER) is impossible by construction; suf2 computed on
the fit and check halves separately.

## Statistics

For a face f let W(f) be the readable opening words and m(f) the number of '?' places.

- hit(C, f) = 1 if some word of W(f) belongs to class C.
- An axis list is an unordered pair {C1, C2} of distinct classes; its hit mask is
  hitA(f) = hit(C1,f) or hit(C2,f).
- A face is covered by the two disjoint axis lists A, B in the wild version if
  hitA(f) + hitB(f) + min(m(f), 2 - hitA(f) - hitB(f) ... ) >= 2, i.e. each unreadable
  place can repair at most one axis and at most two places are used:
  covered = (hitA and hitB) or (hitA and m>=1 and not hitB) or (hitB and m>=1 and not hitA)
            or (m>=2 and not hitA and not hitB).
  Strict version: covered = hitA and hitB.
- M22 = maximum covered faces over all ordered pairs of disjoint axis lists.
  Equivalently two unordered pairs, axes unlabeled (the maximum is the same).
- M11 and M33 are the same with one class per axis and three classes per axis.
- M1 = maximum faces hit by a single class.

## Null model and specificity

For each rule and sample, the null is a random partition of the same word types into 13
blocks whose sizes are a random permutation of the observed block sizes (200 draws, seed
20261217). M22, M11, M33 are recomputed for every draw with the same wild settings.
p = (1 + number of draws with M >= observed) / 201.
A rule is "specific" if p <= 0.01.

## Predictive protocol (held-out)

On the 45 fit faces choose the axis lists maximizing M22 (ties broken by the first pair in
lexicographic class order). Without refitting, measure the coverage on the 50 check faces.
Null: 999 constant-rank redistributions of the words across the 95 faces (each of the
twelve slots is permuted independently; '?' places stay '?'), the whole selection and check
procedure repeated. p_check = (1 + #{null check coverage >= observed}) / 1000.
The same is done for the strict and wild versions and for the best rule only, to keep the
multiplicity bounded.

## Decision rules

- H-escape empty: for every pre-registered rule and every sample, M22(wild) < 48. Then no
  class-based grouping of these kinds can rescue the S129 hypothesis, and Q34's grouping
  requirement cannot be met by a text-internal rule of this family.
- H-non-specific: some rule reaches M22 >= 48 but p > 0.01 or check p > 0.01. Then the
  coverage is explained by the granularity of the grouping (or is not predictive) and the
  rule is not independently verifiable.
- H-specific: some rule reaches M22 >= 48 with p <= 0.01 and check p <= 0.01. Then a
  class-based grouping is a genuine candidate and must be tested for stability across
  IT/ZL-join/ZL-split/ZL-strict before any interpretation.
- Whatever the outcome, no result below can establish a meaning: S129's protocol states
  that semantic equivalence requires external proof.

## Controls and validation

- Implementation validation: my coverage function applied to the published witness lists
  (IT-strict/main: chol, daiin, chor, shol; positions in support.csv) must reproduce the
  per-face covered column of support.csv exactly and a total of 20 for wild = 0.
- Degenerate partition check: a partition with every class a singleton must not exceed the
  published word-level maximum (20). (Computed with the witness, not re-optimized.)
- Sanity: the all-in-one-class partition gives M22 = 95 in the wild version.
- A rule that is a refinement of another cannot have a larger M22 (checked on one pair).

## Relevant prior waves (part B)

- wave7/g2-suffix-grammar: suffix transition matrices natural-like but not specific.
- wave10/q57-multi-spelling: edit-1 near-variants share context more than matched pairs
  (Delta 0.050 ZL, 0.055 IT) more than Latin/Italian, at the level of a homophone control.
- wave5/b8-neighbors: suffix-class bigram beats word bigram (class capture 2.66 / 3.25).

## Multiplicity and reporting

All pre-registered rules and samples are reported, including negatives. Post-hoc additions
are labelled as such. The threshold 48 is S129's (half of 95), not retuned here.
