# REPORT - Q07 contemporary witness

Workstream Q07, project *Voynich assault*, 2026-12-16. Folder: `wave15/q07-contemporary-witness/`.
Companions: `PRE-REGISTRATION.md`, `data/witnesses.csv`, `src/witness_counts.py`.

**Résumé (français).** *Question :* un témoignage contemporain rattaché au volume peut-il documenter
l'intention d'origine ? *Sources :* docs/PISTES.md (Q07), l'étude 157 et LIVRE_ET_INTERPRETE.md du dépôt
alxbouchard/voynich-research, complétés par l'étude 156, l'enquête Prague-Rome et nos vagues A1, A4 et A3.
*Données :* 23 éléments inventoriés (12 sur le volume, 2 dans le dossier, 5 en correspondance, 3 notices
modernes, 1 externe), la chaîne documentaire graduée et le manifeste IIIF de Yale. *Méthode :* critère de
témoin W\* fixé d'avance (rattachement, date ≤ 1500, proposition sur l'intention, de première main), puis
inventaire et comptage reproductible. *Résultats :* **0 témoin W\*** (0 strict, 0 généreux). Le seul écrit
peut-être contemporain, la note de f116v, est une formule magique sans proposition sur le livre. Le premier
document rattaché date de 1637-1639, soit **199 à 235 ans** après le parchemin (1404-1438). La seule
affirmation sur l'origine est la lettre de Marci (1665/66), de seconde main. *Limites :* aucune visite
d'archive ; datation paléographique de f116v non vérifiée ; les commentaires ZL ne sont pas exhaustifs.
*Prochain test :* pré-enregistré - W2 (tout document candidat passe d'abord le critère d'identification)
et W3 (imagerie UV/multispectrale de f1r et des anciens contreforts de papier).

## Question

Q07 of `alxbouchard/voynich-research` (`docs/PISTES.md`, after studies 156-157):

> To pass from a single reader inside the correspondence to an original intention, a contemporary
> testimony attached to this volume is missing; is such a witness obtainable?

"Contemporary" here means contemporary with the making of the book, not with the 17th-century letters.
The repo's own entry adds that known data do not justify an experiment on this intention and that the
decipherment stop remains in force. This report tests whether the question can be closed with available
data.

## Source

- Codex repo, fetched 2026-12-16: `docs/PISTES.md` (Q07 entry); `research/2026-12-15-deux-couronnes/RAPPORT.md`
  (study 157); `research/2026-12-15-deux-couronnes/LIVRE_ET_INTERPRETE.md` (the essay Q07 points to);
  `research/2026-12-15-formes-et-legendes/RAPPORT.md` (study 156); `research/2026-12-15-prague-rome/RAPPORT.md`
  and `LECTURE_353V.md` (the documentary update the essay cites).
- Our waves: `wave1/a1-anchors` (REPORT.md, ANCHORS.md), `wave4/a4-people` (REPORT.md),
  `wave3/a3-marginalia` (REPORT.md), `wave7/d7-f116v` (PRE-REGISTRATION.md only; no report exists).
- Shared data: `ZL3b-n.txt` comments (the only transcription that records extraneous writing),
  `manifest.json` (Yale IIIF metadata).
- Fetched in this run: the Beinecke pre-1600 catalogue record for MS 408
  (`pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM`).

## Data

All fetched files are in `src/`; the inventory is `data/witnesses.csv` (23 rows, 13 fields).

The inventory covers every element of MS 408's record that is physically attached to the volume, kept in
its dossier, written about it in the 17th century, or asserted about its origin in modern catalogues:
**12 on-volume elements, 2 dossier items, 5 correspondence documents, 3 modern records, 1 external
testimony**. The on-volume rows come from every "extraneous writing / non-Voynich / key-like" comment in
ZL3b-n.txt (16 comment lines mapped to folios), from the Beinecke description (quire signatures,
16th-century foliation, erased Tepenec inscription, binding and early paper pastedowns) and from A3's
marginalia study.

## Method

1. **Definition fixed before counting** (PRE-REGISTRATION.md): an element is a contemporary intention
   witness **W\*** iff (a) it is attached to the volume or identified with it by a pre-stated
   identification criterion, (b) its own date is ≤ 1500 (T0 ≤ 1450, T1 1451-1500; anchored to the
   radiocarbon interval 1404-1438 plus one generation), (c) it contains a **proposition** - not a name,
   number, symbol, label or vocable - about the making, purpose, author, patron, intended reader or
   origin of the volume, and (d) that proposition is first-hand or verbatim contemporary quotation.
2. **Identification criterion** adopted from LIVRE_ET_INTERPRETE before reading any candidate's
   implications: a credible shelf mark or possession chain, or distinctive verifiable details of the
   volume (e.g. an exact sequence of drawings and signs). General mentions ("a secret book with herbs")
   do not qualify.
3. Each element was graded D (contemporary record or the object itself), A (later testimony or strong
   inference) or S (speculation), and classified by date (T0-T4, TU) and content (K0-K6).
4. **Ambiguity counted against the conclusion:** for undated elements the earliest plausible date was
   also tested ("generous" count). The generous count is the one that could overturn the negative.
5. Counts and horizon arithmetic are reproducible with `python3 src/witness_counts.py`.
6. Controls for the classification: the Marci letter must pass attachment but fail contemporaneity; the
   f116v note must pass attachment and possibly T0 but fail content; Arthur Dee's "hieroglyphic book"
   must fail identification.

## Results (numbers)

**Witness count.** 23 elements inventoried; 14 pass the attachment criterion (a). Of these, **1** is
dated T0/T1 strictly (f116v), **9** under generous dating (undated marks given their earliest plausible
date). Intention propositions occur **3** times in the whole inventory: the Marci letter (V13,
second-hand), and two modern catalogue records (V21, V22, second-hand). First-hand intention
propositions: **0**.

**W\* count: 0 strict, 0 generous.** No element of the known record is at once attached, dated to the
manuscript's own century and first-hand about its intention. The classification therefore closes Q07
negatively for the known data: **such a witness is not obtainable from the record as it stands.**

**Horizon (D2).** Radiocarbon bounds 1404-1438.

| Anchor | Year | Years after the vellum |
|---|---:|---:|
| Earliest datable attached 17th-c. mark (Tepenec ex libris) | 1608 | 170-204 |
| First attested contact with the volume (Baresch's lost letter) | 1637 | 199-233 |
| First surviving document (Baresch to Kircher, APUG 557 f. 353) | 1639 | 201-235 |

Even taking the latest vellum date and the earliest document, **two centuries** separate manufacture
from the first attached testimony.

**What each near-miss establishes.**

- **f116v (V02)** is the closest thing to a contemporary attached witness: a 15th-century German Gothic
  hand (Pal.Germ.647, 1445-1460 as parallel; RZ suggests 1430-1450), probably the original scribe's
  (voynich.nu, via A3). Its content, audited in A3, is a bilingual magical pastiche - German function
  words (*so*, *nim*, *mich*) around pseudo-Latin vocables (*michiton oladabas*, *fix marix mocix vix*,
  *portas*) - not a colophon, dedication, signature or statement about the book. It fails criterion (c).
- **The Marci letter (V13, MS 408A)** is the only attached document with an origin proposition - Rudolf II
  bought the book for 600 ducats - but it is dated 1665/1666 (T3) and the story is second-hand: Marci
  relays what he heard through Raphael Mnišovský (d. 1644). It fails (b) and (d).
- **Baresch (V16)** does not testify about the makers either. His 1639 letter argues that the content is
  valuable *because* so much effort went into hiding it; LECTURE_353V shows this is the owner's inference,
  and it can arise even if the makers intended nothing of the kind.
- **The 16th-century foliation (V11)** is an attached mark attributed (A/S) to John Dee; it paginates the
  book but says nothing about its intention. Arthur Dee's quoted "booke containing nothing butt
  Hieroglyphicks" (V23) is a reader's failure report, not an origin testimony, and its identification
  with MS 408 is speculative (S), so it fails the identification criterion.
- **The Tepenec ex libris (V09/V10)** is the earliest datable attached mark after the marginalia (1608-1622,
  D) and proves ownership only.

**What is missing, exactly.**

- *Documents:* no 15th- or early-16th-century document naming or describing the volume is known. The three
  named inventories of the later chain (Widemann library, Tepenec estate, Baresch library) are all still
  missing - **0 of 3** found (A1/A4). A1 records a 247-year documentary silence, 1665-1912.
- *Physical evidence:* the erased undertext at f1r (the Tepenec signature is recoverable under UV, the
  Beinecke says), the "remains of early paper pastedowns" recorded by Beinecke, any flyleaf or binding
  fragment, and the erased marks ZL calls extraneous writing. These require UV/multispectral imaging and
  ink analysis, not text processing.
- *Dossier items:* the "essais" Marci says he sent with the book, Baresch's 1637 partial copy, the 1639
  sample lines and the 1640 note are all unlocated (prague-rome). They are 17th-century readership
  documents; even recovered they could not witness the original intention, only early attempts.

**Why no further progress is possible from text alone.**

1. The question is about an external intention, not about a property of the text distribution. We can
   test consequences of an intention only if we can read the text; no word has a verified meaning, so no
   passage - even a hypothetical colophon - can be recognised as one. A candidate colophon would need a
   rule that predicts other passages, which is exactly what is missing.
2. All non-Voynich writing on the volume is already transcribed and published; the transcriptions contain
   no unexamined testimony. ZL's comments are the complete on-volume text inventory available to us, and
   the Beinecke description covers the rest.
3. The printed documentary chain is exhausted: A1 and A4 traced every link to a shelf mark. Nothing in the
   Voynich text can create a 15th-century document.
4. Therefore progress requires evidence of another kind: a new archive find (with the identification
   criterion applied first) or physical/forensic examination of the volume.

**Not the same as "no witness existed".** The negative bounds the known record, not the past. It is
compatible with a private work that had no readers, with a workshop producing a simulacrum, and with a
book reused much later - exactly the multiple trajectories the LIVRE_ET_INTERPRETE table lists. It
cannot choose between them, and it does not support the "single reader" story either.

## Limitations

- No archive visit and no original documents or manuscript inspected; shelf marks come from published
  scholarship and catalogue records (as in A1/A4).
- The f116v dating is palaeographic and second-hand (voynich.nu q20 via A3); it is the load-bearing date
  for the only T0 element and has not been verified on the original.
- ZL records only what its transcriber noticed; absence of a comment is not proof that no writing exists.
  The erased Tepenec inscription is a known case: it exists although it is not a normal-light inscription.
- The Beinecke record is old and partly outdated (it dates the manuscript to the late 15th or 16th century
  and proposes John Dee; the radiocarbon dating is later and the Dee attribution is A/S).
- I could not read the manuscript images in this run (no multispectral data, no UV images), so the
  physical route W3 is stated but not executed.
- The inventory's date classes for undated marks are judgment calls; the generous count was designed to
  absorb that uncertainty and still returns 0.

## Next test

The tests are pre-registered in PRE-REGISTRATION.md; neither is executable here.

1. **W2 - document candidate (archival).** If any 15th-century document is ever proposed, apply the
   identification criterion first (shelf mark/possession chain or distinctive details), then grade D/A/S,
   then W\*. Decision: W\* satisfied -> Q07 closes positively; identified but later or not about
   intention -> Q07 unchanged; not identified -> reject without reading its implications. Positive
   control: the Marci letter must classify as second-hand T3. Negative control: f116v must classify as
   attached T0 without intention. Decoy: Arthur Dee's note must fail identification.
2. **W3 - physical examination (imaging).** UV/multispectral imaging of f1r's erased areas and of the
   early paper pastedowns, with the Tepenec signature as positive control and a blank parchment area as
   negative control. Outcome table fixed in advance: datable intention proposition -> Q07 positive; only
   names/numbers -> no change; nothing recoverable -> documented negative for that surface.

Neither test can be replaced by more statistics on the Voynich text: the decisive information is
archival or physical.
