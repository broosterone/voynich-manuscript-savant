# REPORT - Q58: content without order, and text without message

Workstream Q58, wave 20, Voynich assault, 2026-12-17. Folder: `wave20/q58/`.
Pre-registration: `PRE-REGISTRATION.md` (written before any target statistic was run).
**No decipherment is claimed.** No word of Beinecke MS 408 is assigned a meaning.

## Résumé (français)

**Question.** Q58 : restent hors de portée du texte seul des quantités ou des mots sans
aucun ordre, et un texte sans message ; un progrès demanderait un passage dont le contenu
est connu par ailleurs.
**Méthode.** La question est ramenée à deux propriétés d'identifiabilité, démontrées puis
auditées par deux expériences pré-enregistrées : audit du mélange des mots sur dix corpus
avec la batterie C4 de dix statistiques, et échelle de Markov (générateurs sans message).
**Résultats.** Pour tout texte et toute batterie finie, un générateur sans message reproduit
exactement toutes les statistiques sans ordre (sac de mots) et peut reproduire n'importe
quelle statistique isolée (générateur ajusté). L'audit le confirme : les sept statistiques
sans ordre sont invariantes au mélange des mots (écart maximal 3,6e-15 ; F6 8e-4), les trois
statistiques d'ordre s'effondrent (F4 de ZL 0,184 -> -0,002). Un bigramme de mots sans
message reproduit F4 (0,179 contre 0,184) mais pas la structure de position (0,0004 contre
0,0147).
**Conclusion.** Q58 ne se ferme pas positivement : elle se ferme comme limite
d'identifiabilité. L'information manquante est un passage de contenu connu par ailleurs
(ou une preuve de provenance fixant la classe de générateur).

## Question and sources

Q58 from `OPEN_QUESTIONS_MAP.md` (source `docs/PISTES.md`, "Pistes des 8 et 9 décembre"):

> "Still out of reach: quantities or words with no order, or a text with no message;
> progress would need a passage whose content is known otherwise."

Codex sources read (local snapshot `wave9/q1-open-questions/data/repo/`): `docs/PISTES.md`,
`docs/BILAN.md`, and the studies `2026-12-08-message-ou-generateur`,
`2026-12-15-transposition`, `2026-12-16-repertoire`, `2026-12-18-listes-et-nombres`,
`2026-12-13-autres-decoupages`, `2026-12-14-nuls-et-abreviations`,
`2026-12-14-codes-et-passages`, `2026-12-12-unites-de-lecture/grille`.

Our waves read: `wave5/c7-ciphers`, `wave6/f0-matrix` (listed by the map), plus
`wave3/c4-battery`, `wave3/c5-schwartz`, `wave8/h1-line-filling`, `wave2/e1-bounds`,
`wave5/b9-paragraph-chain`, `wave7/g1-position-dependence`, `wave7/e4-decisive`.

The Codex repository already reduces its own list/table/enumeration tests to one
surviving variant: "quantities written without any order cannot be distinguished from a
text without a message" (`2026-12-18-listes-et-nombres`). The message-or-generator study
ends with the same pair of explanations - a lost repertoire, or a fabricated text - and
concludes that no solver can succeed from the text alone.

## Part A - Q58 as an identifiability question

### Definitions

- A **generator** G is a probability distribution over finite texts. It is
  **message-free** when it is specified without any plaintext or message variable: a
  stochastic source, not the decryption of something.
- The **lookup generator** of T is G with G(T) = 1.
- The **bag generator** of T is the exchangeable generator drawing words i.i.d. from T's
  empirical word distribution.
- A statistic is **order-free** (word level) if it depends only on the word multiset and
  on within-word structure.

### Proposition 1 - no refutation without a complexity bound

For every finite text T, the lookup generator is message-free and matches T on every
statistic. Hence the hypothesis "T was produced by a message-free generator" is
consistent with every possible observation. Only a class of generators restricted
a priori - by description length, by mechanism, or by provenance - can be refuted.

### Proposition 2 - unordered content is observationally inside "no message"

Let T be a text whose content is an unordered multiset M. The bag generator of T is
message-free and order-free, and it reproduces every order-free statistic of T exactly
(it has the same multiset by construction). Therefore no order-free statistic can
separate "content without order" from "no message": any evidence would have to come
from order, and an unordered content has none. The two content classes named by Q58
are not two problems but one, seen from two sides.

### Proposition 3 - matching a statistic is model-class dependent

For every statistic s and every T there exists a message-free generator matching s
(resample from s's sufficient statistics). But this is not automatic for a natural
model class: a conditional n-gram model fitted to T keeps p(y | x) while its stationary
measure replaces the data marginal of x, so statistics weighted by that marginal can
move even when the conditionals are exact. Experiment B's B1 is a numerical instance
(h2 2.342 against 2.207).

### Corollary

Text alone can refute particular restricted families, never the classes "no message" or
"no order". Separating information must be external to the text: the content of a
passage known otherwise, or provenance fixing the generator class.

## Part B - Experiment A: order-free invariance audit

Ten corpora (ZL, IT, LATIN, HOM, NOM, VIG, TRANS, NAIBBE, TIMM, RUGG) x three regimes
(original R0, within-line word shuffle R1, global word shuffle R2), ten C4 features,
199 permutations, seed 20261216. Code `src/audit.py` + `src/metrics.py` (adapted from
C4); data `data/audit_results.json`; checks `src/analyze.py` -> `data/checks.json`.

### Implementation check P0 - passes

ZL: h2 **2.2068**, F4 **0.1838**, F7 **0.01469** (windows [2.18, 2.23], [0.16, 0.20],
[0.008, 0.016]); IT: h2 **2.2152**, F4 **0.1695** (windows [2.18, 2.24], [0.14, 0.19]).
The values agree with E1 (0.1800), G1 (0.1857), H1 (0.1862) and B6/C4 (h2 ~2.21-2.23,
position NMI 0.0117-0.0142).

### P1 invariance - passes in 140/140 feature checks (10 corpora x 2 regimes x 7 features)

Largest absolute change between R0 and R1/R2 over the ten corpora:

| feature | max abs change R1 | max abs change R2 | tolerance | verdict |
|---|---:|---:|---:|---|
| F1 h2 | 1.8e-15 | 2.7e-15 | 1e-6 | pass |
| F2 H word | 3.6e-15 | 3.6e-15 | 1e-6 | pass |
| F3 Zipf | 0 | 0 | 1e-6 | pass |
| F6 edge | 8.0e-04 | 7.5e-04 | 2e-3 | pass |
| F8 hapax | 0 | 0 | 1e-6 | pass |
| F9 h1 | 8.9e-16 | 1.8e-15 | 1e-6 | pass |
| F10 mean length | 0 | 0 | 1e-6 | pass |

The six deterministic features are invariant to machine precision; F6, which is
permutation-corrected, drifts only by Monte Carlo noise in its null mean.

### P2 collapse - partial

| quantity | max over 10 corpora x R1/R2 | bound | verdict |
|---|---:|---:|---|
| abs F4 | 0.0094 | 0.02 | pass 30/30 |
| abs F5 | 0.0193 | 0.02 | pass 30/30 |
| F7 | 0.0041 | 0.0025 | **fail 3/30** |

The three F7 failures are HOM R1 (0.00375), NOM R1 (0.00399) and NOM R2 (0.00406). They
are a normalisation artefact, not order information: H(S) is 0.02-0.03 bits for these
Latin-alphabet corpora (one suffix class dominates), the raw MI is 0.0008 bits, at the
finite-sample bias floor. C4 already flagged Latin/Italian F7 as barely comparable for
the same reason. F4 and F5 collapse everywhere, from as much as 0.19 and 0.13 at R0.

### P3 decomposition - core claim passes

With the eight independent corpora as the control range, both ZL and IT lie outside it
at R0 on F3 Zipf, F4, F7 and F10 mean length. Under R2, F4 and F7 fall inside, F3 and
F10 stay outside (they are invariant). Exactly the order-based features among the
outside set are destroyed by the message-free bag twin; the order-free ones survive.
Note that with this larger control set, F2 and F6 are inside the range at R0 (C4's
smaller set had them outside), which changes the list but not the decomposition.

### P3' multiset profile - passes

On the seven order-free features at R2, z-scored across the ten corpora, the nearest
independent corpus to ZL is **NAIBBE** (distance 1.50), then LATIN (2.75) and TIMM (3.30).
As in C4's full-space nearest-profile table, the message-bearing verbose cipher is the
closest neighbour - and, as there, this is not evidence of a message, since the bag
twin of ZL matches ZL exactly by construction.

## Part C - Experiment B: the Markov ladder

Message-free n-gram generators fitted on ZL, generated on ZL's own line and word-length
structure, 5 replicates, seed 20261217 + r: B0 unigram letters, B1 bigram letters,
B2 unigram words, B3 bigram words. Code `src/ladder.py`; data `data/ladder_results.json`.

| quantity | median | range | reference (ZL) | prediction | verdict |
|---|---:|---|---:|---|---|
| B0 h1 | 3.8848 | 3.8805-3.8862 | 3.8826 | within +/- 0.02 | **pass** |
| B1 h2 | 2.3424 | 2.3404-2.3438 | 2.2068 | within +/- 0.05 | **fail** |
| B2 F4 (control) | -0.0022 | -0.0033--0.0016 | 0.1841 | abs <= 0.01 | pass |
| B3 F4 | 0.1786 | 0.1723-0.1839 | 0.1841 | in [0.15, 0.22] | **pass** |
| B3 F7 | 0.0004 | 0.0004-0.0005 | 0.0147 | <= 0.003 | pass |

**The substantive result is B3.** A message-free word-bigram generator reproduces the
flagship within-line anomaly F4 (0.179 against 0.184) while producing essentially no
position structure (F7 0.0004 against 0.0147). The unigram word control sits at zero.
So F4 alone is not evidence for a message: it is matched by a two-word memory with no
message at all. The joint profile is another matter - the same generator fails F7 by a
factor of 35.

**The B1 failure is instructive.** My pre-registered assumption that an order-1 letter
chain matches h2 was wrong: h2 is weighted by the context marginal, and a conditional
chain moves that marginal to its stationary distribution. Post-hoc runs (labelled as
such, not part of the verdict) with word-boundary resets and with a continuous chain
both give h2 ~ 2.33-2.34. Matching h2 requires matching the joint pair distribution,
not only the conditionals - a concrete illustration of Proposition 3.

## Answer to Q58

**Can Q58 be closed from the data? Not positively; yes as a limits statement.**

1. **What is missing.** One thing only: a passage whose content is known otherwise -
   a parallel text, crib, gloss or dated codebook - or provenance evidence that fixes
   the generator class (a second copy, a documented method, a dated manual). No
   statistic of the manuscript can supply it.
2. **What we established instead.**
   - Formal: unordered content and no-message content are observationally nested
     (Prop. 2); no-message is not refutable without a complexity bound (Prop. 1);
     matching a statistic depends on the model class (Prop. 3).
   - Experimental: across 10 corpora, every order-free feature is invariant under word
     shuffling (max 3.6e-15; F6 8e-4) while F4/F5 collapse (P1, P2 partial); the
     Voynich's outside-range features split exactly into order-based ones that die
     under shuffling and order-free ones that survive (P3); the surviving multiset
     profile is closest to NAIBBE (P3').
   - Generator ladder: a message-free word-bigram matches F4 (0.179 vs 0.184) but not
     F7 (0.0004 vs 0.0147); unigram words sit at zero on F4.
   - Project record: C7 found no cipher/generator family (7 tested) reproducing the
     anomaly profile and proved that a word-preserving cipher cannot create more
     dependency than its plaintext has; F0 found no hypothesis family established or
     refuted, with the nearest profile undecided; C4's nearest-profile verdict is
     undecided; H1 showed that line-packing mechanics explain 0.8-10% of the line-final
     register and none of S_dep or position NMI; B9 found no paragraph chaining.
3. **Why no further progress is possible from text alone.** For every finite battery
   of statistics and every text, some message-free generator reproduces the battery
   (Prop. 1); for unordered content, the bag generator reproduces every admissible
   statistic exactly (Prop. 2). Any remaining discrimination is a comparison of
   generator complexity - a prior, not a function of the text. Adding pages,
   thresholds or features cannot break the tie; only external content or provenance
   can.
4. **Status.** Q58 moves from *partial* to **addressed as a limits question**: the
   equivalence of its two items is proved and demonstrated, the empirical record is
   consistent, and the missing information is named. It is not resolved in the positive
   sense, and the report does not claim that the manuscript is meaningless - only that
   text statistics cannot decide between a lost repertoire and a fabricated text.

## Limitations

- The audit verifies identities that are forced by construction (P1); its empirical
  content is the collapse table (P2), the decomposition (P3) and the multiset profile
  (P3').
- F7's NMI normalisation is unstable when H(S) collapses (HOM, NOM); three P2 cases fail
  for that reason.
- The C7 corpora differ in size and alphabet from ZL/IT; cross-corpus feature values
  (especially h2 and F7) are not perfectly comparable. Invariance claims are within
  corpus and unaffected.
- The ladder is not exhaustive: B3 has ~7,000 x 7,000 transitions, a large parameter
  cost. That a generator matches a statistic says nothing about its plausibility - that
  is exactly the point.
- The formal part is about classes of generators; "message-free" is a property of a
  mechanism, and the propositions only use the fact that the named generators have no
  plaintext variable.

## Next test

None for these two classes: they are closed as unidentifiable from text. The remaining
text-side programme is the family-relative one already running (C7/F0): test more
restricted generator families, each with its own pre-registered profile. Anything that
could actually separate codebook from fabrication must come from outside the text.

## Files

- `PRE-REGISTRATION.md` - protocol, predictions, thresholds, decision rules.
- `REPORT.md` - this report.
- `src/ivtff.py` - IVTFF parser (copied from wave3/c4-battery).
- `src/metrics.py` - ten C4 features and corpus loaders (adapted from wave3/c4-battery).
- `src/audit.py`, `src/analyze.py`, `src/ladder.py` - the two experiments and the checks.
- `data/audit_results.json`, `data/checks.json`, `data/ladder_results.json`,
  `data/audit.log`, `data/ladder.log`.
