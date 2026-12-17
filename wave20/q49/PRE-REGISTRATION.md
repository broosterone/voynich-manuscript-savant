# Q49 - Pre-registration: the reopening gate for stopped leads

Workstream Q49, wave 20, 2026-12-17. Folder: wave20/q49/.
Written after reading the Q49 sources, before any count, power number or gate verdict was computed.
No word of Beinecke MS 408 is assigned a meaning.

## Question

OPEN_QUESTIONS_MAP Q49: *"Reopening framework after 12 Dec: a new proof, a distinct prediction,
and a method that recovers positive controls are required before reviving a stopped lead."*
Source: docs/PISTES.md (Bilan precedent) -> research/2026-12-12-unites-de-lecture/BILAN_FINAL.md.
Later formulation, same policy: research/2026-12-15-deux-couronnes/DECISIONS.md (the three decision
questions), referenced by the current PISTES.md "Condition de reprise".

## Sources read before this file

Fetched 2026-12-17 from alxbouchard/voynich-research main, saved in src/ with sha256 in the Files
section of REPORT.md: PISTES.md, BILAN_FINAL.md, DECISIONS.md, LIMITE_JONCTION.md, MULTIPLES.md,
VOISINAGE.md, LECTURES_RAPPORT.md, LECTURES_ESSAI.md. Ours: wave7/e4-decisive/REPORT.md and
DECISIVE_TESTS.md; wave19/q46 and wave19/q47 (restart audits, context only).

## Definitions fixed now

For a proposal to reopen a stopped lead, with target hypothesis H and best competitor H':

**R1 - new proof.** The proposal names a fact F such that
(a) F is documented and checkable independently of H;
(b) F was not used when the lead was stopped;
(c) F is not a function of the same data D that stopped the lead: no new window, threshold,
    permutation, convention or subset of D qualifies (the repo's own rule: "Une autre fenetre ou
    un autre seuil sur les memes pages ne suffit pas");
(d) F bears on H, not only on a computation.
Admitted types: external witness (document, parallel copy, gloss, historical source), new
physical measurement, data held out from the formulation, or a mathematical proof.

**R2 - distinct prediction.** Before computing, the proposal states
(a) H and at least the best competitor H';
(b) a statistic s, an event O, a decision rule and an abstention zone;
(c) predicted outcomes for both, differing by at least delta_min = the design's minimum
    detectable effect, computed from the data size and the test's variance before the test;
(d) if both hypotheses explain the observed result, the comparison does not decide.

**R3 - method recovers positive controls.** The proposal shows
(a) a known-answer positive control of the same effect class, independent of the manuscript
    pages used to build the method;
(b) power on that control at alpha = 0.05 whose lower 95 % confidence bound is >= 0.8;
(c) at least one negative control (sham or decoy) that the method rejects;
(d) if the positive control fails, the method abstains and no null result is interpreted.

**Gate.** REOPEN iff R1 and R2 and R3; STAY STOPPED if any is NOT MET; UNDECIDABLE if any cannot
be evaluated. A condition is MET only with the evidence named above.

## Pre-registered analyses and thresholds

**A1 - the two formulations are one gate.** Map every clause of BILAN_FINAL.md's stop text
("preuve nouvelle, prediction distincte, methode qui retrouve les controles positifs") and of
DECISIONS.md's three questions onto R1-R3. Criterion: the mapping is admissible if each of
R1, R2, R3 is named by at least one clause of each document, and every clause of each document
is covered. No numerical threshold.

**A2 - the three conditions are independent.** Build exactly one toy witness per pattern
"two MET, one NOT MET", with exact binomial probabilities, and check the gate returns the
pre-registered pattern:
 - W1 (R1, R2 met; R3 not): correct design, implementation with a sign flip; power on the
   positive control equals alpha (<= 0.05), predicted power 0.9.
 - W2 (R1, R3 met; R2 not): new measurement, calibrated instrument, but H and H' predict the
   identical distribution.
 - W3 (R2, R3 met; R1 not): post-hoc event chosen on the same data after seeing it; the
   detector is calibrated.
Pre-registered expectation: each witness is accepted as a counter-example iff the exact
computation gives MET, MET, NOT MET (in the stated order) and the gate outputs STAY STOPPED.

**A3 - junction-test power (Espaces lead).** Published calibration points
(LIMITE_JONCTION.md): 16 of 500 series recognised when 1 interruption in 10 is a true cut;
441 of 500 when 1 in 2. Thresholds: R3 is MET iff the lower 95 % Clopper-Pearson bound of
power is >= 0.8, NOT MET iff the upper 95 % bound is < 0.8, else UNDECIDABLE. Pre-registered
claim: at 10 % cuts R3 is NOT MET; at 50 % cuts it is MET. Additional bound, no model assumed:
the minimum detectable cut rate lies strictly between 10 % and 50 %, so the test cannot see an
occasional-cut hypothesis below 10 %.

**A4 - the gate ledger.** Code the three leads of the Bilan precedent (Dessins et inscriptions,
Espaces, Lecture) plus two control cases:
 - positive control (must REOPEN): the post-S101 reopen driven by historical witnesses
   ("Reprise apres l'etude 101" in PISTES.md);
 - negative control (must STAY STOPPED): a re-analysis-only proposal on the same pages, taken
   from the ring-order stop ("Apres les etudes 158 a 160": a local 75 % order preference that a
   same-connection swap preserves).
Coding rules fixed now: a condition gets MET only with a quoted passage or a named file; NOT MET
with the quote that shows the missing piece; UNDECIDABLE otherwise. Pre-registered expectation
(from the source reading, not a blind prediction): Dessins -> R1 NOT MET (no third okchdy
occurrence); Espaces -> R3 NOT MET (power) and R2 NOT MET (post-hoc stops); Lecture -> R1 NOT
MET (scan cannot decide f106r.45) while R3 is MET (two masked readers at 20/22 controls).

**A5 - exploratory audit.** Among the bold decision paragraphs of PISTES.md, count those that
name a requirement of external information or new data (R1), a control or sensitivity
requirement (R3), a discriminating prediction (R2), or no condition. Keyword pass plus manual
verification; reported as exploratory, no confirmatory threshold.

## Controls

- Positive control of the gate: the S101 reopen must pass all three conditions in A4.
- Negative control of the gate: the ring-order re-analysis must fail.
- Control of the power arithmetic: Clopper-Pearson bounds must bracket the point estimates and
  reproduce 0.8 at the 80 % power point used in E4.
- No control is the Voynich text itself: a gate is a property of proposals, not of the pages.

## Stopping rule

If a lead's condition is UNDECIDABLE, name the exact missing document or measurement instead of
guessing. No threshold is changed after the results.
