# PRE-REGISTRATION - Q52 (wave15/q52)

Date: 2026-12-16. Author: Q52 research subagent (Brooster One).
Question (wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md): "Reading: initials of f106r.45 remain pending; a key-free sheet allows external human evaluation; a new key must state exceptions and predict a passage without adjusting rules."
Codex sources read before this registration: docs/PISTES.md (Lecture bullet); research/2026-12-12-unites-de-lecture/lectures/{RAPPORT,ESSAI,LECTEURS,METHODS,PLAN}.md; protocoles/69-deux-initiales.md; resultats/68-initiales/register.csv (f106r.45 rows); resultats/69-stabilite/impact.json; lectures/{cartes/V.csv, avis/decisions.csv, avis/calibration.csv, mesures/{doubles,rare}.csv, answers.csv, atelier.html}. Shared corpus files in tmp/voynich-2026-12-16/ (ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt).

## Prior exposure (declared)

The following are ALREADY KNOWN and therefore not new tests: ZL and IT read `okain.okain` at f106r.45 w2/w3; GC reads `ohan.ahan`; AI-MUSE reads `okain akain`; Tiltman `ODAIL ODAIL`; the two internal AI readers freely preferred `a` for w3 but abstained on the pre-registered D criterion; Codex register impact: okain 77 to 76 on 15 sheets, doublets 89 to 88, akain 0 to 1; sheet audit figures in mesures/audit.json; 26 eligible and 14 comparable doublets, only f106r.45 changed (pair `oa`).

## New analyses (registered before computation)

All corpus work uses the wave1 IVTFF parser (copied unchanged into src/ivtff.py) on the shared read-only corpus files. Types are restricted to `^[a-z]+$` for twin tests. flip(w) = w with the first character swapped o<->a (defined only when the first character is o or a).

**A1. Corpus consequence (descriptive, no threshold).** In ZL: count tokens equal to `okain` and `akain`, their pages; count adjacent equal token pairs (t[i]==t[i+1]); recount after setting f106r.45 w3 to `akain`. Compare with the Codex register numbers above. If full-corpus counts differ from the register counts, report both scopes; no pass/fail.

**A2. Twin attestation (new).** For every ZL word type w starting with o or a, record whether flip(w) occurs as a token anywhere in ZL. Report the share of types (and the token-frequency-weighted share). Repeat for the words of all adjacent equal pairs. Decision rule, fixed now: if the type share is >= 50%, exact repetition of an o/a-initial word is inherently ambiguous evidence and any repetition-based key must list these exceptions; if <= 10%, exact repetition is robust and only the listed cases are exceptions; between 10% and 50%, report the exception list without a general verdict. Thresholds are exploratory.

**A3. Edition contest at the 89 surveyed doublets (new).** Join mesures/doubles.csv to ZL lines by page.line and slot. Align ZL and IT token lists with difflib SequenceMatcher. For each doublet word w at the ZL slot: classify IT as same (`w`), flipped (`flip(w)`), other, or unalignable (no unique mapping / line absent). Where register.csv has the locus, report GC's gc_initial (o/a/other) for the same word. Decision rule: if >= 25% of alignable rows are flipped, doublet initials are contested in the editions themselves; if < 5%, they are stable. Thresholds exploratory.

**A4. Key-free sheet audit (pass/fail).** Pass if all hold: ESSAI.md lists exactly 34 cards V01-V34; cartes/V.csv groups are 16 paired + 6 local + 12 probe; answers.csv has 34 data rows and all answer fields blank; atelier.html contains none of the strings `okain`, `akain`, `ahan`, `ohan`. Additionally record where reference answers are publicly reachable (cartes/V.csv transcription column, avis/decisions.csv ref column) as a blinding caveat, not a failure of the sheet itself.

**A5. Prediction table (committed now).** For f106r.45 w2/w3, under future external reading of w3:
- If w3 = o: okain register count stays 77 (15 sheets), doublets stay 89, akain stays 0.
- If w3 = a: okain 76 (15 sheets), doublets 88, akain 1.
Both branches are committed; no rule will be adjusted afterwards. Decision rule for the future reading stays the one fixed in LECTEURS.md: descending right stroke seen -> a, not seen -> o, uncertainty counts as no success, both readers must pass controls.

## Out of scope

No images are read here (text-only subagent), no new transcription is produced, no messages are sent, no external readers are recruited. The initials question can only be closed by a new image-based or physical observation.
