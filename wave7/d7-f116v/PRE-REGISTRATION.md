# PRE-REGISTRATION - D7 f116v

Workstream D7, Voynich assault, 2026-12-16. Written before the D7 dictionary
checks were run. Folder: wave7/d7-f116v/.

Prior exposure (honest note): workstream A3 (wave3/a3-marginalia) already did a
survey-level check of a subset of these words (portas, multo, vix, maria,
michiton, oladabas, marix, mocix, ahra, poxleber). D7 is therefore NOT fully
blind to those forms. D7's protocol below is fixed in advance nevertheless, and
the per-word raw dictionary responses are saved so that every verdict can be
re-derived independently.

## Question

What exactly is written on f116v, how much of it is Latin script versus
Voynich script, which published readings exist for the Latin-script words, and
which of those readings are supported by dictionary evidence? No word is
assigned a meaning as a translation; the only question is whether a reading is
a lexically attested word form.

## Data

1. ZL3b-n.txt: the only one of the three shared transcriptions that covers
   f116v (<f116v> block, comments, <f116v.1,@Lx> line). IT2a-n.txt ends at
   f116r and v101-n.txt has no f116 entry, so there is no IT/GC replication.
2. Stolfi's interlinear transliteration from voynich.nu q20 (f116v_tr.txt,
   edited 1998-12-19) plus the 2002 mailing-list revision of the same file.
3. Published readings collected from: Newbold 1921, Brumbaugh 1978 (both as
   quoted by voynich.nu), Salomon 1930s and Panofsky 1954 (as quoted),
   Jacques Guy, Rene Zandbergen, Jorge Stolfi (1998/2002), Sean B. Palmer 2004,
   the Voynich Ninja f116v wiki project 2016, J.K. Petersen (Voynich Portal,
   2013), Nick Pelling (Cipher Mysteries 2016, 2023), Athenaea (2017-2020),
   Huth (voynich.ninja), and the voynich.free.fr reading (only via its search
   snippet, because the site was unreachable on 2026-12-16).
4. Manuscript images: NOT read. This run has no vision channel, so every
   transcription is second-hand. The Beinecke IIIF manifest in the shared data
   is the authoritative image source for a future check.

## Line extraction convention

Stolfi numbers the four written lines 0-3: line 0 is the top-margin line,
lines 1-3 are in the normal text frame. Some publications number them 1-4.
D7 uses L0-L3 (Stolfi) everywhere and maps other sources onto it.

## Script-separation rule

A token is "Voynich script" if it is written in the standard Voynichese
alphabet (EVA-encodable) and is recognised as such by both ZL and the
interlinear. Everything else is "Latin script" (the so-called Michitonese,
which is a Latin alphabet distorted towards Voynichese shapes).
Pre-registered expectation: exactly one Voynich-script sequence, "oror sheey",
at the start of L3 (voynich.nu: "1 pair of words, counted as a label of
external writing"). Any other candidate (e.g. the claimed three-letter word in
the left margin) is reported separately with its source.

## Readings table inclusion rules

Include a reading if it is (a) printed in a publication, book, article, wiki
page or mailing list by a named author, and (b) given as a transcription of a
whole line or of a named segment. Exclude free-running "decipherments" that
assign meanings without a letter-level transcription (e.g. visionary
translations), but list them in a separate "interpretations" section.

## Dictionary protocol

For every distinct Latin-script word form produced by any included reading:

- Classical Latin: Lewis & Short via Perseus (morphological analysis at
  hopper/morph, then the L&S entry). Cross-check: Wiktionary Latin section
  (full wikitext, checked via the MediaWiki API).
- Medieval Latin: Du Cange (ducange.enc.sorbonne.fr) if reachable; otherwise
  marked "not checked".
- German: Wiktionary German section and DWDS (dwds.de).
- Middle High German: Lexer via Woerterbuchnetz if reachable; otherwise
  Wiktionary Middle High German section, otherwise "not checked".

A form is checked as written (u/v and i/j kept distinct at first, then
normalised in a second pass).

## Decision rules (fixed before the checks)

For each form, with E = the number of letter substitutions/deletions needed to
reach a dictionary headword or attested inflected form:

- ATTESTED: E = 0 and the dictionary gives a form-class compatible with the
  context (or at least an entry for the exact string).
- VARIANT: E = 1 and the dictionary entry itself documents that spelling
  variant (or the change is one of the regular u/v, i/j equivalences).
- POSSIBLE: E = 1 but the variant is not documented in the entry.
- UNSUPPORTED: E >= 2, or no entry within one edit.
- NOT A WORD: the string contains characters that cannot belong to the
  language (e.g. a bare consonant cluster like "tccr").

A line reading is "lexically supported" only if every word that is claimed to
be a language word is ATTESTED or VARIANT. A reading is "pseudo-language" if
at least one word is UNSUPPORTED/NOT A WORD. A reading is a "rebus/anagram"
if it requires reordering or adding/dropping letters beyond E = 1.

## Controls

- Positive controls (must be ATTESTED): Latin portas, multos, te, vix, maria,
  dabas; German so, nim, mich.
- Negative control (must be UNSUPPORTED): zwickelbromm.
- Pseudo-word control (must be UNSUPPORTED in Latin): abracadabra.

## What counts as evidence for the "michiton oladabas" history

For each interpretation in the history (Newbold cipher key, Brumbaugh Bacon
anagram, Zandbergen Pietro d'Abano, Michael Voynich, Olazabal, "nichil obstat",
"michi dabas multas portas", Greek-look, spell/charm, German recipe), record:
who, when, what transformation it needs, and whether the transformation is
letter-level justified or free. No interpretation is called correct; each is
scored only on required emendation count.

## Limits

Descriptive audit only; no statistical test is planned, so no p-values and no
multiple-comparison correction. Absence from a dictionary is not proof that a
word did not exist in 1400s Latin or German.
