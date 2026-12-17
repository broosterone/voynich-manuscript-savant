# PRE-REGISTRATION - D7 f116v retry (wave8)

Workstream D7, Voynich assault, 2026-12-16. Folder: wave8/d7-f116v-retry/.
Retry of the incomplete wave7/d7-f116v run, with a narrower scope.

## Honest prior exposure

The wave7 attempt ran earlier today and its PRE-REGISTRATION.md and curated
data were read at the start of this retry. The four ZL lines and the two web
sources were therefore NOT blind when this retry was scoped. What is fixed
here is the decision rule for the verdict, written before the final verdict
was drafted.

## Question

What is written on f116v, which characters belong to the Voynich script and
which to the Latin script, and which published readings of the Latin-script
words are supported? No meaning is assigned.

## Data fixed for this retry

1. ZL3b-n.txt (shared corpus), <f116v> block: three comment lines describing
   the extraneous writing of L0-L2, plus the single text line
   <f116v.1,@Lx> for L3.
2. voynich.nu f116v interlinear page (S1), the only additional source
   fetched, plus at most one more: Voynich Ninja thread 710 (S2).
3. At most two Wiktionary lookups, recorded in data/dictionary-notes.md.

No manuscript image is consulted: this run has no vision channel.

## Line numbering

Stolfi's L0-L3 (L0 = top-margin line, L1-L3 = the three lines in the frame).
Some publications number the same lines 1-4.

## Script-marking rule (fixed)

A token is marked V (Voynich script) if it is written in the standard
Voynichese alphabet (EVA-encodable) inside the @Lx text line. Every other
token is L (Latin script / "Michitonese"), and a bare "+" is a separator.
Markup (*, <...>, +, <!...>, #) is not manuscript text and is marked as
uncertainty or illegible flags, never as a script character.

## Readings inclusion rule (fixed)

Include a reading if it is a line-level (or named-segment) transcription
attributed to a named author or to the Ninja wiki page, printed on S1 or S2.
Exclude free decipherments that give meanings without a letter-level reading
(e.g. the Pietro d'Abano pun, the Michael Voynich pun, anagram theories).

## Convergence rule (fixed)

An alternative at one position is "convergent" iff at least two reading rows
from different attributed origins support it after normalisation (case,
u/v and i/j folded only through the source's own spelling, punctuation
removed, * and ? kept as wildcards). S2 is a collective wiki that may copy
S1: convergence is therefore an UPPER bound on independence, never proof of
independent agreement.

## Verdict rule (fixed)

- A line reading is "supported as a whole" only if one complete reading has
  >= 2 independent attributions AND no anchor of that line is contradicted.
- Otherwise a line is "partially supported" if >= 1 anchor is convergent.
- Otherwise it is "unsupported".
- Lexical attestation is reported separately; it never upgrades a reading to
  supported.

## Controls (fixed)

- Positive: "oror" and "sheey" must match the S1 L3 reading.
- Negative: "zwickelbromm" must match no reading.
- Every claimed anchor support is machine-verified; a failed claim is
  reported, never silently dropped.

## Limits

Descriptive audit; no statistical test and no p-values. Absence from the
two checked dictionaries is not evidence that a word did not exist in
15th-century Latin or German.
