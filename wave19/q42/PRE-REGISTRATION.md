# Q42 - PRE-REGISTRATION

Workstream Q42, wave 19, Voynich assault, 2026-12-17.
Folder: **wave19/q42/**. Written before the line-2..28 statistics, the
lexical counts and the language-model scores were computed. No word is
assigned a meaning anywhere.

## Question (Codex register, docs/PISTES.md, "Apres l'etude 118")

> Deux mots de la ligne hebraique suffisent a tester l'equivalence litterale.
> Il faudrait retrouver l'entree exacte de 2016 pour attribuer l'ecart, puis
> predire un passage sans choisir ses anagrammes. La correction d'une lettre
> n'apporte pas cette preuve.

Source study: alxbouchard/voynich-research, research/2026-12-14-cle-hebraique
(RAPPORT.md, PROTOCOLE.md, CONSTAT.md, METHODS.md, resultats/03-ligne/keys.csv,
resultats/03-ligne/summary.csv, resultats/05-folio/summary.csv).

## Part A - the exact 2016 entry and the attribution of the discrepancy

Known anchors (read before registering):

- **A1.** Hauer & Kondrak, *Decoding Anagrammed Texts Written in an Unknown
  Language and Script*, TACL 4 (2016), ACL Q16-1006, p. 84, section 5.4:
  "The first line of the VMS (VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89)
  is deciphered into Hebrew as ..." followed by ten Hebrew words and
  footnote 5 ("Hebrew is written from right to left"). The VMS line equals
  voynich.now f1r.1 exactly (VAS92.9FAE.AR.APAM.ZOE.ZOR9.QOR92.9.FOR.ZOE89).
- **A2.** Page-84 word coordinates (pdftotext -bbox) place the ten Hebrew words,
  left to right, as the reverse of the 2018 quotation, the last word
  (ha-matsot) alone on the next line at the left margin. This is the
  signature of a left-to-right laid-out Hebrew run, not of an RTL paragraph.
- **A3.** The 2018 Moment interview quotes the same ten words in the opposite
  order and prints tav where the 2016 PDF prints het, at the word aligned
  with QOR92.

Tests, with thresholds fixed now:

- **T1 (lexical).** Count occurrences of the two competing words in the WLC
  (all 39 books; 27 final forms kept; points removed). Beth-yod-tav-vav with
  lamed prefix vs beth-yod-het-vav with lamed prefix.
  Rule: if the het form is unattested (count 0) and the tav form is attested
  (count >= 10), the correction explanation is *supported*; if both are
  attested or both absent, it is *undetermined*.
- **T2 (model).** Character trigram over all WLC books (letters only,
  add-0.1 smoothing, word boundaries kept), score log10 P of the whole
  ten-word sentence in each version. Rule: tav version *preferred* if
  log10 P(tav) - log10 P(het) >= 1; *not preferred* if < 0.3; else *weak*.
- **Attribution rule.** The letter difference is attributed to a single-sign
  correction only if T1 supports it and T2 prefers it; otherwise the report
  states that the cause cannot be assigned without the authors' output file.
  The word-order difference is attributed separately (typesetting/quoting
  direction) and is not counted as a decipherment change.

## Part B - predicting a passage without choosing anagrams

**Data.** voynich.now (Currier, sha256 d919262e...) f1r lines 1-28 (primary
passage: lines 2-28, 205 groups). WLC from openscriptures/morphhb master;
letters U+05D0-05EA after removing points and cantillation. Two conventions:
27 (final forms kept) and 22 (finals merged to kaf-mem-nun-pe-tsadi).
Primary lexicon: the 34 books used by the Codex study (Ps, Isa, Jer, Ezek,
Job held out); sensitivity: all 39 books. Key: the four 27-form solutions in
keys.csv (witness Moment), 14 signs mapped.

**Restrictions.** A group is *consensus-determined* when every character is
one of the 14 mapped signs and all four solutions give the same ordered
Hebrew string. Groups containing *, ?, brackets, commas or other uncertain
marks are excluded. Groups whose sign multiset equals that of one of the ten
published example words are excluded. Repetitions are counted once, at the
first occurrence of each new sign multiset.

**Statistics.**
- E27, E22: number of distinct first-occurrence consensus-determined groups
  whose exact ordered string (no anagram allowed) is in the lexicon.
- B27, B22: same but the letter multiset (anagram allowed) is in the lexicon
  - replication of the Codex bag test.
- N: number of distinct first-occurrence consensus-determined groups.

**Null.** 999 random permutations of the 14 letter values applied jointly to
all four solutions; E27, E22, B27, B22 recomputed each time. One-sided
p = (1 + #{perm >= observed}) / 1000.

**Gates (fixed).**
- *Positive*: E27 >= 5 and E22 >= 5, p27 <= 0.01 and p22 <= 0.01, at least
  five distinct hits, and an independently confirmed reading. Since no
  independent confirmation is possible from the text alone, the strongest
  admissible verdict is "compatible but unconfirmed".
- *Negative*: E27 < 5 or p27 > 0.05 (either convention).
- *Bag comparison*: B27 is compared with the published Codex values
  (26/45, 289/999) as a consistency check only; a mismatch is reported, not
  gated.

**Controls.**
- **C1 (code).** Synthetic ciphertext built from WLC Hebrew words with a
  random one-to-one sign substitution over the same 14 signs and the true key
  known: exact ordered hit rate must be >= 95 % of determined words, else the
  code is declared broken and no Voynich verdict is reported.
- **C2 (first line, no anagram).** For each of the ten published words,
  compare the ordered string produced by the key with the published word
  (2018 sequence for the four Moment keys; 2016 printed sequence separately).
  Rule: a letter-for-letter reading requires >= 8/10 exact; otherwise the
  published line itself is anagram-dependent.
- **C3 (direction).** Repeat C2 with the Hebrew sequence reversed; no gate,
  reported for completeness.
- **C4 (transport).** Repeat the E statistic on f1v (A) and f75r (B) as a
  diagnostic only; no verdict is attached to these pages.

**Honest limits.** The key maps 14 of the 35 Currier signs, so at most a
fraction of groups are determined. The Hebrew lexicon is an approximation of
the authors' Tanach edition. A negative result constrains this key and this
anagram-free rule; it does not exclude every Hebrew reading.
