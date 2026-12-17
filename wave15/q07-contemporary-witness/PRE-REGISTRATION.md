# PRE-REGISTRATION - Q07 contemporary witness

Workstream Q07, project *Voynich assault*, 2026-12-16. Folder: wave15/q07-contemporary-witness/.
Written before the witness inventory was assembled. **Prior exposure (honest note):** I had
already read wave1/a1-anchors (ANCHORS.md, REPORT.md), wave4/a4-people/REPORT.md and
wave3/a3-marginalia/REPORT.md when I fixed the rules below. The date cut is anchored to the
published radiocarbon interval, not to any observed outcome, but this is not a fully blind run.

## Question

Q07 (alxbouchard/voynich-research, docs/PISTES.md, after studies 156-157): to pass from the
*single reader in the correspondence* to an *original intention*, a contemporary testimony
attached to this volume is missing. Is such a witness obtainable?

## Definition fixed before counting

An element E is a **contemporary intention witness (W\*)** iff all four hold:

- **(a) Attachment/identification.** E is physically on or in MS 408, or in its immediate
  dossier (accompanying documents kept with the volume), OR E is an external document linked
  to MS 408 by the identification criterion below.
- **(b) Date.** E's own date - not the date of the event it reports, unless it explicitly
  quotes a contemporary statement - falls in T0 or T1.
- **(c) Content.** E contains a **proposition** (not a name, number, symbol, label or vocable)
  about the making, purpose, author, patron, intended user/reader or origin of the volume.
- **(d) Independence.** The proposition is first-hand, or E quotes a contemporary source
  verbatim.

**Identification criterion for external documents** (adopted from
research/2026-12-15-deux-couronnes/LIVRE_ET_INTERPRETE.md, fixed before reading what any
candidate would allow us to infer): before attributing a new archive to the Voynich, require
either a credible shelf mark/possession chain, or distinctive verifiable details of the volume
(e.g. an exact sequence of drawings and signs). A general mention such as "a secret book with
herbs" does not qualify.

## Date classes

| Class | Range | Rationale |
|---|---|---|
| T0 | up to 1450 | strictly contemporary: vellum 1404-1438 (radiocarbon) plus one generation |
| T1 | 1451-1500 | near-contemporary |
| T2 | 1501-1600 | 16th century |
| T3 | 1601-1700 | 17th century |
| T4 | after 1700 | later |
| TU | undated | recorded with an earliest plausible date in a separate column |

## Content classes

K0 production mark; K1 name/number/ownership mark; K2 symbol or sign sequence; K3 vocable or
magical note (no proposition); K4 label; K5 description/claim about the book (proposition);
K6 correspondence about the book (proposition).

## Counting rules

- **R1.** One row per physical element; the f66r note and its f66v duplicate in ZL count once.
- **R2.** Key-like sign sequences are one row per folio.
- **R3.** Erased inscriptions readable only under UV/MSI are on-volume rows; content is
  recorded as published (Tepenec signature) or "not read in this run".
- **R4.** For uncertain dates we report two counts: **strict** (only securely dated T0/T1) and
  **generous** (earliest plausible date is T0/T1). The generous count is the one that could
  overturn the negative, so ambiguity is counted against our own conclusion.
- **R5.** Correspondence kept in Rome (APUG) is *not* "attached"; it is counted as
  "correspondence about the volume". MS 408A is part of the volume's dossier.

## Descriptive counts in this run (D1, D2)

- **D1.** Elements by date class and content class; number of W\* witnesses under strict and
  generous dating.
- **D2.** Horizon: earliest securely dated document concerning MS 408 minus the radiocarbon
  bounds (1404, 1438).

**Threshold (fixed before counting):** if no securely dated attached element of T0/T1
contains an intention proposition (i.e. zero W\* witnesses, strict or generous), the answer
"not obtainable from the known record" is adopted for Q07. This is a statement about the
complete known record, not a statistical test, so no p-value is used.

## Prospective tests (pre-registered, NOT run in this workstream)

### W2 - document candidate (future archive find)

Procedure, in this order: (1) apply the identification criterion; (2) grade D (contemporary
record), A (later testimony/strong inference) or S (speculation); (3) apply W\*.

Decision rules:

- If W\* is satisfied -> Q07 closes **positively**: a contemporary witness exists.
- If identified but T2-T4 or no intention proposition -> Q07 is unchanged; the item is added
  to the inventory.
- If not identified -> reject it; do not read what it would imply.

Controls: **positive control** = the Marci letter (MS 408A), which must pass attachment but
fail contemporaneity (T3), so it must be classified as second-hand testimony. **Negative
control** = the f116v note, which must pass attachment and possibly T0 but fail content.
**Decoy** = Arthur Dee's quoted "booke containing nothing butt Hieroglyphicks": even if a
16th-century statement, its link to MS 408 is speculative, so it must fail identification.

### W3 - physical examination (future imaging run)

Targets: (1) f1r erased areas under and around the Tepenec inscription; (2) the "remains of
early paper pastedowns" recorded by the Beinecke catalogue; (3) any flyleaf or binding
fragment; (4) erased marks elsewhere recorded by ZL as extraneous writing.

Pre-registered outcome table:

- Undertext contains a datable inscription with an intention proposition that matches this
  volume -> Q07 positive.
- Undertext contains only names, numbers or ownership marks -> no change.
- Nothing recoverable -> documented negative for that surface.

Controls: the imaging pipeline must first recover the known Tepenec signature under UV
(positive control); a blank parchment area of the same quire is the negative control. The
pipeline must not be tuned on the target area after seeing it.

## Limits

Absence of a witness is not proof that none ever existed; it bounds the known record. The
f116v dating is palaeographic and second-hand (voynich.nu q20, via A3), not verified here.
