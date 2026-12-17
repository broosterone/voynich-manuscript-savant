# PRE-REGISTRATION - A3 Marginalia philology

Date: 2026-12-16. Written before any dictionary lookup in this workstream.
Scope: the three strings assigned to A3: (a) f66r marginal note, (b) zodiac month
names f70v2-f73v, (c) f116v four-line note.

## Question
For each string: what is the exact transcription, which languages are plausible
candidates on the form alone, and what do dictionary checks imply about the
writer's vernacular and origin?

## Data / evidence
- ZL3b-n.txt (Zandbergen-Landini EVA transcription, comments included).
- Published readings: voynich.nu folio descriptions (q08, q10, q11, q12, q20;
  writing.html; origin.html), Palmer (inamidst.com, 2004), the month-names
  analysis at voynichanalysis.wordpress.com (2012), Wikipedia summary.
- No direct image reading is claimed in this run (image tool loaded but no
  vision channel for me); transcriptions are from the published readings above.

## Method (fixed now)
1. Transcribe exactly, marking uncertain letters with [x] or (x?).
2. List candidate languages from the *form alone* (orthography, morphology,
   known function words), BEFORE opening any dictionary. Every string gets at
   least 3 candidates when possible, including a "pseudo-text / no-language"
   null hypothesis.
3. Dictionary checks: Wiktionary/Wiktionary REST first, plus at least one
   historical dictionary per main candidate language where reachable
   (Middle High German / Grimm for German; DMF or TLF for French; DCVB for
   Catalan; DOM for Occitan). Only *attested* headwords count; no derivation
   by ad hoc letter substitution.
4. Controls: (i) positive control - the standard Latin month names must be
   found; (ii) negative control - a nonsense word (e.g. 'zwickelbromm') must
   not be found; (iii) cross-language control - a form that belongs to one
   language (e.g. 'Augst') is checked in the other candidate languages too.
5. For the month set, score each language: number of the 12 forms explained by
   a regular variant of that language's month name (not ad hoc sound changes).

## Decision rules (thresholds)
- SUPPORTED: the language explains >= 2/3 of legible forms with attested
  variants and regular correspondences, and no rival language does as well.
- POSSIBLE: attested variant but requires an irregular/majority-ad hoc
  reading, or only < 2/3 of forms explained.
- REJECTED: no attested headword after checking, or only ad hoc derivations.
- UNDETERMINED: string too uncertain (>= 2 letters in doubt) to test.
A verdict of "writer's vernacular" requires a SUPPORTED language in at least
2 of the 3 strings, with no conflict between them.

## Honesty rules
Report negative results as found. Do not repair a failed reading by inventing
letters. Distinguish the hand(s): the month names and f66r/f116v notes are
stated by published sources to be in later/different hands from the main text.
