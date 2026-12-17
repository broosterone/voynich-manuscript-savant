# PRE-REGISTRATION - Q22: a dose repeated several times in one preparation

Date: 2026-12-16. Study Q22, wave12/q22-repeated-dose of the Voynich assault.
Author: Brooster One (subagent Q22), model subq/subq-savant-1.4.

## Question and source

Q22 comes from the open-question register of alxbouchard/voynich-research
(docs/PISTES.md, entry "Après l'étude 141", 2026-12-15, repo state open):

> "La clôture des notices ne donne pas de nom ou de formule traduite. Une dose
> répétée plusieurs fois dans une seule préparation offrirait une prédiction
> moins dépendante de l'emplacement du dernier mot."

Translation: the closure of recipe entries yielded no translated name or
formula; a dose repeated several times inside one preparation would give a
prediction less dependent on the position of the last word.

Context fetched from the source repository (read-only):
- research/2026-12-15-fin-des-recettes/RAPPORT.md, PROTOCOLE.md, METHODS.md
  (study 141: no repeated final pairs among 261 starred paragraphs; the zero is
  banal; calibration of the final-marker detector failed).
- research/2026-12-15-poudres-et-mesures/RAPPORT.md (study 142: the template
  "one group repeated eight times with three adjacent repeated quantities" was
  rejected for IT, and the looser no-space variant was shown ambiguous by a
  first+last-letter control; the qoka family was examined and no weight was read).

These data are not untouched: studies 141-142 already examined the starred
pharmaceutical paragraphs. This study asks a different question (internal
context closure of repeated units, not the final word or the 8-dose template).

## Data and units

Shared read-only transcriptions (never modified):
- ZL3b-n.txt (EVA, Zandbergen-Landini 3b) - PRIMARY.
- IT2a-n.txt (EVA-T, Takahashi) - REPLICATION.
- GC2a-n.txt (v101, Currier) - SECONDARY (different token alphabet).

Section: pharmaceutical, folios f103r-f116v (standard section boundaries of
Beinecke MS 408). Preparation = one IVTFF paragraph delimited by the explicit
markers <%> (open) and <$> (close). This yields 285 ZL, 289 IT and 321 GC
preparations; the ZL and IT counts match the inventory of study 141 exactly.

Reading rules (strict, fixed before measurement):
- Inline comments <!...;> are removed.
- A token is READABLE if it contains none of ? [ ] { } ( ) ! ' " and does not
  start with @ or &. Uncertain tokens are barriers: adjacency is only counted
  between consecutive readable tokens of the same run (a maximal sequence of
  readable tokens). A paragraph is a list of runs.
- Commas (uncertain spaces) are treated as normal separators in the PRIMARY
  reading (commas joined) and as barriers in a robustness variant (commas split).
- Tokens are used verbatim otherwise; no normalisation across editions.

## Hypothesis H1 (dose frame)

If a word w is a dose unit, the token immediately before each occurrence is a
quantity (a small closed class: 1, 2, 3, ...) and the token immediately after is
an ingredient name (an open class). Therefore, pooling the occurrences of w in
the pharmaceutical section, the LEFT context of w should be more stereotyped
than its RIGHT context. This prediction uses no final position.

Directional prediction: T = mean_w [ div_R(w) - div_L(w) ] > 0, where
- occurrences of w = readable occurrences with BOTH neighbours readable in the
  same run;
- m_w = number of such occurrences;
- div_L(w) = (number of distinct left-neighbour types) / m_w;
- div_R(w) = (number of distinct right-neighbour types) / m_w.

Inclusion: m_w >= 3 and w has at least one paragraph instance with >= 3
occurrences (the "repeated several times" condition).

## Endpoint family (fixed)

Three pre-registered endpoints, same statistic T, different context
granularity:
- E1: neighbour = whole token.
- E2: neighbour = its final character.
- E3: neighbour = its final bigram (last two characters; if the token has one
  character, the character itself).

Primary family = {E1, E2, E3} on ZL, exact-token units, instance threshold k>=3.
Family-wise alpha = 0.05 via Bonferroni: each endpoint at alpha = 0.0167,
one-sided (T > 0).

## Null model and p-values

Within-run permutation: in every preparation, the tokens of each run are
permuted among the positions of that same run (run lengths, token multiset and
therefore word frequencies are preserved; local associations are destroyed).
2,000 permutations, fixed seed 220141. For each permutation the whole pipeline
(unit eligibility, L/R, T) is recomputed. p = (1 + #{T_null >= T_obs}) / (B + 1).

Negative control: the null distribution itself; report its mean and central 95%
interval, which must contain 0.

## Secondary endpoints (reported, labelled uncorrected)

- S1: E1-E3 with instance threshold k>=5 (higher repeat counts).
- S2: stem units = token with trailing run of i/l removed (the nested
  qoka/qokai/qokaii shape reported by study 142); E1 only.
- S3: replication in IT of E1-E3 with the same inclusion rules; a claim is
  replicated only if the sign agrees and the one-sided p < 0.05 uncorrected.
- S4: GC E1-E3 (v101 alphabet; descriptive only).
- S5: section contrast: E1-E3 on herbal (f1-66), balneological (f75-84) and
  zodiac (f87-102), same rules, two-sided descriptive p.
- S6: positional profile of repeated instances: observed versus uniform
  expectation for the first and last occurrence of a repeated unit being the
  first/last token of the preparation.

## Positive controls and power requirement

Implant arms on the real ZL pharma preparations (100 trials per arm, seed
220142). In each trial, 20 unit types are chosen at random among the eligible
ones; at their occurrences the left neighbour is replaced by a quantity token
drawn cyclically from a set of q tokens (new tokens Q1..Qq):
- Arm A (strong): all occurrences, q = 3.
- Arm B (weak): 30% of occurrences, q = 3.
- Arm C (diluted): all occurrences, q = 6.
- Arm D (null implant): left neighbour replaced by a random token of the same
  paragraph (multiset preserved).

Power requirement: arm A must be detected (Bonferroni p < 0.0167 on E1) in at
least 80 of 100 trials. If not, the design is declared underpowered for that
effect size and H1 cannot be rejected on this data. Arm D must be detected in at
most 5 of 100 trials (nominal).

## Decision rules

- H1 SUPPORTED only if E1 (whole-token context) passes Bonferroni on ZL AND
  replicates in IT (same sign, one-sided p < 0.05).
- H1 REJECTED (for the pre-registered effect size and design) if the power
  requirement is met and no endpoint passes.
- Otherwise INCONCLUSIVE / UNDERPOWERED, documented with numbers.
- Negative results are the deliverable; no endpoint or subset will be added
  after seeing the results. Deviations, if any, must be listed in REPORT.md with
  their reason.

## Limitations (known up front)

- "Preparation" is a transcription paragraph, not a verified recipe.
- The dose hypothesis is one of many uses of repetition (function words,
  formulae, names also repeat).
- The permutation null is exchangeable text, not a language model; a real
  grammar can produce context closure for non-dose reasons.
- The three editions observe the same manuscript; IT is not an independent copy.
- Absence of an effect bounds only the pre-registered dose-frame family.

## Design-exploration log (what was seen before this file)

Only aggregate counts without word identities were computed: paragraph counts
per section (285 ZL / 289 IT pharma), token readability (97.4% ZL, 99.7% IT,
98.4% GC in pharma), instance counts (226 ZL pharma instances with a word
repeated >= 3 times), mean distinct left/right neighbour counts for those
instances (3.82 vs 3.80), and distribution-shape counts (how many instances have
a single left or right neighbour: 8 vs 9). No endpoint p-value, no T statistic
on the real data and no word identity was examined.
