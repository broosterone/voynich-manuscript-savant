# PRE-REGISTRATION - Q45 independent reading

Workstream Q45, project *Voynich assault*, 2026-12-17. Folder: `wave19/q45/`.
Written before the route inventory was counted and before the coverage script was run.

**Prior exposure (honest note).** I had already read the Q45 entry of `docs/PISTES.md`, study 101
(`RAPPORT.md`, `BILAN_FINAL.md`), the studies 102-108 balance, `wave1/b1-corpus`,
`wave7/g2-suffix-grammar`, `wave6/f0-matrix`, `wave7/e4-decisive` and `wave2/c2-solver` when fixing the
rules below. The route list is therefore informed by what exists; the counting rules, status scale and
decision rule are fixed here, before the inventory CSV is assembled and before any coverage number is
computed. No word of Beinecke MS 408 is assigned a meaning.

## Question

Q45 (`alxbouchard/voynich-research`, `docs/PISTES.md`, section "Reprise après l'étude 101"):

> After S101: the objective of an independent reading remains open.

The repo's own surrounding text: studies 102-108 bound families of tables and literal copies of a single
source; "l'objectif d'une lecture indépendante reste ouvert." The question closed here is whether that
objective can be met with the data at hand, and if not, exactly what is missing.

## Definition fixed before counting: independent reading (I*)

A procedure yields an **independent reading (I*)** iff all five hold:

- **(a) Rule fixed in advance.** It states a rule or key R on a data set D0 before examining the target
  passage P.
- **(b) Held-out passage.** P is disjoint from D0 and was not used to choose, tune or select R (including
  by choosing among variants after seeing P).
- **(c) Content prediction.** R predicts specific, verifiable content of P - interpreted units
  (letters, words, concepts), not only aggregate statistics of P - in a form checkable by someone who
  does not already know R.
- **(d) Success.** The prediction holds on P.
- **(e) Abstention.** The procedure declines to output a reading on adversarial witnesses that share the
  statistics of real passages but carry no content.

A *reading* is a mapping from Voynich forms to interpreted units. No word of MS 408 has a verified
meaning, so (c) is the load-bearing clause: a rule that only predicts distributions is not a reading.

## Route classes and status scale

Every route known to us that could in principle lead to I* is one row of `src/routes.csv`, with a status:

| Code | Meaning |
|---|---|
| VAL | validated: a reader/route passes known-key controls and produces I* |
| STP | stopped at controls: fails on witnesses whose key is known |
| BND | bounded or excluded by a proof/exhaustive check for the stated class |
| NAR | narrows statistics only: cannot by itself produce I* (no interpreted units) |
| MIS | missing external data (not obtainable from the text) |
| UNT | untested |

## Counting rules

- **R1.** One row per route; several sub-tests of the same route count once.
- **R2.** A route is **AVAILABLE** only if it is VAL. NAR routes are listed but never count as available.
- **R3.** A status is assigned only from a cited report; a route with no evidence is UNT, not STP.
- **R4.** Ambiguity is counted against the conclusion: when a route sits between two statuses, the one
  more favourable to the route (i.e. against our closure) is recorded.
- **R5.** A route whose decisive input lies outside the text of MS 408 (archives, physical analysis) is
  not "available from text".

## Decision rule (fixed before counting)

- Q45 closes **POSITIVELY** if at least one route is VAL.
- Q45 closes **NEGATIVELY as blocked** if no route is VAL, no I*-capable route is AVAILABLE, and no
  UNT route could be run with data at hand.
- Otherwise Q45 remains **OPEN**, and the UNT routes are named.

This is a statement about the known route record, not a statistical test; no p-value is used.

## Coverage exhibit (descriptive, cannot decide Q45)

On `wave3/c4-battery/data/corpora_full.json` (the cleaned token lines already used by G2; read-only), for
each corpus in {ZL, IT, LATIN, ITALIAN} and each of two splits:

- **S-A interleaved:** line i (0-based) goes to train if i is even, to test if odd.
- **S-B contiguous:** first floor(n/2) lines train, the rest test.

Metrics on each train/test split:

1. **Token coverage** = share of test token occurrences whose type occurs in train.
2. **Type coverage** = share of distinct test types that occur in train.
3. **Bigram coverage** = share of within-line adjacent test pairs seen in train.
4. **Character 4-gram coverage** = share of test character positions (line text, tokens joined by one
   space) whose preceding 4-character context occurs in the train stream.

Plus, on each full corpus, a **repeatability profile**: share of types with frequency 1, and share of
token occurrences in types with frequency >= 2, >= 5, >= 10.

ITALIAN is also run size-matched (first lines until the token count reaches ZL's) because it is 7x
larger. Sanity control of the metric code: the same metrics on a synthetic test stream whose types are
renamed to unseen labels must return 0 coverage. No threshold is attached to these numbers: they
document the extrapolation burden, they do not decide Q45.

## Prospective test (pre-registered, NOT run here)

**Y2 - candidate-reading protocol.** If a reading is ever proposed: (1) freeze R on D0 and publish it;
(2) predict a named passage P before examining it; (3) score (d); (4) run the abstention check on decoys
that share P's statistics but are built by a no-message procedure. Controls: **positive** = a known-key
Latin or Italian passage encoded with an anonymous alphabet, which must be recovered with the rule
frozen on one part and scored on another (the S101 design); **negative** = shuffled text, on which the
procedure must abstain. Decision: recovered on the positive control, predicted content on P and
abstention on decoys -> Q45 positive; any failure -> Q45 unchanged, and the failure is recorded as
evidence against that reader.

## Limits

The inventory bounds the routes known to this project and to the Codex repo as of 2026-12-17, not all
possible methods. A future method could be VAL. Absence of a validated reader is not proof that no
reading exists; it is proof that none is currently obtainable.
