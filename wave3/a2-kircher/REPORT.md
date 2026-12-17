# REPORT.md - A2 kircher: Voynich-related correspondence in Kircher's archives

Workstream A2 (Kircher correspondence), project *Voynich assault*, 2026-12-16.
Deliverable companion: `FINDING_AID.md` (call numbers, folios, contents, reproduction order).

## Question

Where exactly in Athanasius Kircher's surviving archives (APUG, Rome) are the
Voynich-related letters - Baresch's 1639 letter, Marci's letters of 1640-1666, Kinner's
letters of 1666-1667 - what is known to be on each folio, and what exactly should be
requested from the archive? Primary lead to test: APUG 557, microfilm roll 3550,
position 07, folio 354r.

## Data

- `alxbouchard/voynich-research`, `research/2026-12-15-prague-rome/`: all 7 files fetched raw (RAPPORT.md, COTES_354R.md, LECTURE_353V.md, METHODS.md, lettres.csv, images.csv, unseen.csv).
- Saint Louis University Vatican Film Library inventories of the APUG fondo (2 PDFs, 43 pp. each, two orderings of one catalogue).
- voynich.nu pages: sources, letters, curricula, history, trivia.
- EMLO work records (archived snapshots): Baresch 1639; Marci 1640, 1641, 1666; Kinner 1666.
- Yale Beinecke EAD 13090 (MS 408A finding aid).
- APUG: archiviopug.org services page and 2016 Kircher-project article; unigre.it archive contact page (archived).
- 2024 Marci-Kircher correspondence edition, table of contents (filosofia.flu.cas.cz).
- Philip Neal's Latin edition of the Baresch letter.
- Archived Kircher digitisation images (archimede.imss.fi.it via Wayback).

All raw files are in `src/`, extracted text and CSV in `data/`.

## Method

`PRE-REGISTRATION.md` fixed the scheme before the web verification: evidence grades
**D** (document quoted/imaged or institutional catalogue entry), **A** (scholarly edition or
source that examined the original), **S** (inference or single non-institutional assertion);
a shelf mark counts only if named by **two independent source families** or imaged directly;
the microfilm counts only if the **VFL inventory itself** lists it; f. 354r receives **no**
blank/written claim without a direct description or legible image; date conflicts keep both
readings; the control is a non-Voynich entry in the same catalogue. Network fetches were
read-only (curl), and one non-Voynich control was checked in the film inventory.

## Results (numbers)

1. **Microfilm, verified.** Both orderings of the VFL inventory list `APUG 557 - roll 3550 - position 07` (fondo-order PDF p. 42 of 43; author A-Z PDF p. 29 of 43) and `APUG 562 - 3550 - 08`. The extent field is empty and both rows share MANUS no. 223571. **Control:** the same roll 3550 lists six unrelated FC manuscripts at positions 01-06, so position 07 is a specific slot and not a search artefact.
2. **Call numbers, verified.** EMLO records Baresch's letter as **557, fols 353r-354v** (27 Apr 1639, Archivio della Pontificia Università Gregoriana). voynich.nu gives **557 f. 353** (letters; Fletcher 1972 n.51: "PUG 557 f. 353. Prague, 27 April, 1639"). A third source, Neal's edition, ends "Pragae Anno Domini 1639. 27 die Aprilis".
3. **Folio 354r, unresolved.** Of **6** digitisation targets tested through the Wayback availability API, **5** exist (353r, 353v, 354v, 127r, 562/138r) and **1** does not: **354r returns an empty snapshot object**. Rechecked later with the same result. A further **5** targets (92r, 71r, 128r, 126r, 151r) all exist, and 568/288r exists. This is evidence of "no archived capture", **not** that the leaf is blank. The direct IMSS server now times out.
4. **Date conflict.** **27 April 1639** is supported by EMLO, Fletcher's note and Neal's edition (3 sources); **21 April 1639** by the voynich.nu chronology (1). Same document, two dates - keep 27 April as the primary reading, note 21 April.
5. **Other APUG letters.** EMLO independently confirms 557 f. 127r-v (Marci, 12 Sep 1640), 557 f. 64r-v (Marci, 12 Jan 1641), 562 f. 138r-v (Kinner, 4 Jan 1666); voynich.nu adds 562 f. 151 (5 Jan 1667); archived images exist for 92r, 71r, 128r, 126r. In total the Voynich-related chain has **11 documented surviving pieces**: **9 in APUG** (1 Baresch, 6 Marci, 2 Kinner), **1 at Yale** (MS 408A folder A), **1 at Prague** (VI B 12b f. 73). A **12th** APUG item, 568 f. 288r (`Literae incognitae`), is a possible but unattributed lead.
6. **Cover letter year.** Yale's EAD allows 1665 or 1666; EMLO and the 2024 edition give 19 Aug 1666; voynich.nu argues 19 Aug 1665. The edition also prints a 10 Sep 1665 Marci letter. **0 of these sources reconcile the two years**; both must be kept.
7. **Collection state.** The APUG project page states that the rebindings/restorations up to 1954-57 disordered the documents and lost the correspondence with the old index; 557's index also covers 568. **ICCU records 557A-B (458 leaves, two volumes, 1955 restoration) could not be rendered**: Manus Online is a JavaScript-only Liferay portal with no archived snapshot, so these figures remain A-grade, not independently verified here.

## Limitations

- No archive visit and no film inspection; folio-level contents come from published editions and catalogues, not the originals.
- 354r is unresolved. Even a blank 354r would not prove that no sample was ever attached - the lines could have been on a separate sheet, and the 1954-57 reorganisation could have separated them.
- EMLO records derive from the Stanford Kircher project (Iva Lelkova), so EMLO and other Kircher-project metadata are not fully independent of each other; the shelf marks are institutional but the dates share one origin.
- ICCU, the APUG online catalogue and the live IMSS server were inaccessible from here.
- The microfilm inventory row proves a film of APUG 557 exists, not what is on any frame.
- I did not perform a diplomatic transcription of the images; a sample of the 353v image was inspected only for the presence of the date/signature block.

## Next test

Order **Priority 1** from `FINDING_AID.md`: a colour scan of **APUG, ms. 557, f. 353r-354v** plus a written description of **f. 354r**, the physical relation of 353/354, and the current A/B sub-cote.

Pre-registered decision rule:
- If Rome describes f. 354r as blank and no enclosure is recorded, close this face and stop the neighbourhood search (no new reference).
- If f. 354r is written, separate letter text, address, archive marks and any possible sample before any comparison.
- If any candidate sample is reported, it must first survive a method that identifies known copies and rejects comparable decoys, with one source passage and a precise prediction on the hidden part; without proven provenance, length or control, abstain.

Secondary test: compare any reported sample with the Voynich corpus using an independent method after the archive answers - not before.
