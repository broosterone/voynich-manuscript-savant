# REPORT.md - A4 people and libraries

Workstream A4 (people dossiers), project *Voynich assault*, 2026-12-16.
Deliverables: `DOSSIERS.md` (four biographical dossiers with archive pointers),
`data/archive-pointers.csv` (25 machine-readable pointers), `PRE-REGISTRATION.md`.

## Question

For each person in the manuscript's documentary chain - Georg Baresch, Jacobus
Horčický de Tepenec, Johannes Marcus Marci, Athanasius Kircher - what is
documented about his life and collections, which archive holds his papers, and
what exactly should a researcher request?

## Data

All files are local under `src/` and `data/`; fetches were read-only (curl), no
messages or config changes.

- Wikipedia biographies, fetched 2026-12-16: en *Georg Baresch*, *Jacobus Sinapius*,
  *Johannes Marcus Marci* (redirect), *Athanasius Kircher*; cs *Jakub Horčický z Tepence*,
  *Jan Marcus Marci*, *Athanasius Kircher*, *Voynichův rukopis*; de *Georg Baresch*,
  *Athanasius Kircher*, *Jan Marek Marci*; it *Museo kircheriano*.
- EMLO: the Kircher correspondence catalogue page (live), and the EMLO work record
  901633 for Baresch's 1639 letter (live check).
- Národní knihovna ČR, Aleph catalogue (aleph.nkp.cz): author search "Marci, Jan Marek"
  (4 records) and the full record of the 2024 Marci correspondence edition
  (cnb003627356).
- Earlier project outputs, reused as context: `wave1/a1-anchors/ANCHORS.md`,
  `wave3/a2-kircher/FINDING_AID.md`, and the shared voynich.nu captures in
  `tmp/voynich-2026-12-16/` (curricula, refs, extra/sinapius_books).
- Scholarly PDF: S. Guzy, *Rudolf II und das väßl mitt allerlai selzamen büchern*
  (Herold-Jahrbuch NF 28, 2023), text as captured by A1.
- Archive websites reached: nacr.cz (address Archivní 2257/4, Praha 4), ahmp.cz,
  nkp.cz, vademecum.nacr.cz, emlo.bodleian.ox.ac.uk.

## Method

`PRE-REGISTRATION.md` fixed evidence grades before this run read any source:
**D** (contemporary record, institutional catalogue, or object), **A** (scholarly
edition/biography that examined the primary sources), **S** (inference, unsourced
assertion). Dates and professions count as documented only with a primary or
institutional source; every conflicting reading is kept. Each dossier must contain
identity, graded biography, collections, an archive table and a request list; a
pointer is either verified online or explicitly marked unverified.

Network searches were attempted with DuckDuckGo (HTML and lite), Bing, Mojeek and
Searx; all were captcha-blocked, so research proceeded by direct URLs and known
catalogues. The Czech archival portal `badatelna.eu` turned out to be an unrelated
commercial blog, not the archive database (negative control on the domain name).
The Národní archiv Vade mecum search form was a POST with session tokens; the POST
returned an empty 200 response, so it produced no result (recorded as a failed
attempt, not as evidence of absence).

**Controls.** (1) The NKP Aleph author search for Marci was expected to find no
manuscripts; it returned exactly 4 modern printed works, none a manuscript -
consistent with his papers being held elsewhere. (2) A search for "Horčický" in the
same catalogue returned no matching records page; this is inconclusive because of
name variants and is not used as a negative claim. (3) Cross-family date checks:
Tepenec's death (25 Sep 1622) is in voynich.nu, en and cs Wikipedia; Marci's
rectorship 1662 is in en and cs Wikipedia; Kircher's dates agree in four sources.

## Results (numbers)

1. **Four dossiers** delivered (Baresch, Horčický de Tepenec, Marci, Kircher),
   with **25 archive pointers** in `data/archive-pointers.csv`: 10 Tepenec, 6 Marci,
   5 Kircher, 4 Baresch. Grades: **5 D, 16 A, 3 A/S, 1 S**. Four pointers (Baresch
   APUG letter, Marci NKP printed works, Kircher APUG letters, Kircher scattered
   letters) were checked online in this run; the rest are marked as documented in
   scholarly sources or unverified.
2. **Baresch (1580/85-1650/55).** Profession: jurist, relator at the Highest Prague
   Burgrave court 1630-1646 (**A**), and alchemist; the Wikipedia label "antique
   collector" is unsupported (**S**). Exactly **1** extant letter (APUG 557 f.
   353r-354v, dated 27 April or 21 April 1639 depending on the source). **0**
   library catalogues: the only statement about his library is Marci's of 1662; its
   fate is Marci's library -> Sagan -> disappeared.
3. **Horčický de Tepenec (1575-25 Sep 1622).** **8** books with his numbered ex
   libris are known, incl. the Voynich MS (no. 19), preserved in **6** institutions
   (Strahov 2, NK ČR 3, Olomouc 1, Charles University 1, Beinecke 1). His autograph
   testament is **Národní archiv, Jesuitica XLVI 4** (**D/A**), with **no book list**;
   **0** estate inventories survive (probably destroyed in the 19th c.). **4**
   relevant pages were located in the Viennese Hoffinanz index books (Bücher 687,
   689, 699) plus the nobilitation request (NA, Stará manipulace S 209 h 187). The
   "botanical garden" is the Jesuit garden at Smíchov, which he managed.
4. **Marci (13 Jun 1595-10 Apr 1667).** **Rector in 1662** of the Charles-Ferdinand
   University (**A**, two Wikipedia source families), protector of the secular
   faculties 1654. His papers: the library went to his son Johannes Ludwig, then to
   the Augustinian house at **Sagan (Żagań)**, and **disappeared without trace**
   (**A** - Smolka 2016 via Zandbergen); the original will is in the **Strahov
   diplomatary** (**A** - Ryba 1969); his letters to Kircher are in **APUG**. The
   2024 edition prints **61 letters (1640-1666)**: **38 Marci -> Kircher**, **1
   Kircher -> Marci**, **16 Caramuel-related**, 2 Kinner, 1 Schönborn, 1 Friesen,
   2 other. The claim that Kircher's letters to Marci "never survived" needs
   qualifying: one Kircher->Marci letter (9 Dec 1656) is printed, so only the
   letters received by Marci are lost.
5. **Kircher (2 May 1602-27 Nov 1680).** His correspondence catalogue contains
   **2,686 records**, of which **2,259 letters** are at **APUG** (Carteggio
   Kircheriano 555-568) and most of the remaining **422** in other European
   archives; **55** further Kircher-related letters. His museum, founded 1651 from
   the Donnini donation, was catalogued by De Sepi (1678) and Bonanni (1709) and
   definitively dispersed by the 1913 decree (objects now in the Museo Nazionale
   Etrusco, Museo Nazionale Romano, Castel Sant'Angelo/Palazzo Venezia, and the
   Pigorini/ Museo delle Civiltà).
6. **Discrepancies recorded rather than resolved:** Baresch letter 27 vs 21 April
   1639; Marci cover letter 1665 vs 1666; Tepenec's birthplace Krumlov vs
   Bojanovice; Tepenec death September vs August 1622 (one source); Marci dean
   "eight times" vs "continuously"; Kircher born 1601 vs 1602; Marci "studied under
   Kircher" (impossible as stated - S).

## Limitations

- No archive visit and no original documents or manuscripts inspected; all shelf
  marks come from published scholarship or catalogue pages.
- Web search was unavailable (captchas); I could only use direct URLs and known
  catalogues, so there may be later literature I did not find.
- The Národní archiv Vade mecum, the Národní digitální badatelna and the Prague
  Publica catalogue are JavaScript applications and could not be queried from here;
  the Vade mecum POST failed. The Charles University archive and the Strahov library
  catalogue did not resolve by DNS.
- EMLO's Kircher metadata derives from one Stanford project (Iva Lelková), so it is
  not independent of other Kircher-project data.
- Wikipedia statements without citations were capped at A/S and are marked.
- The exact shelf mark of Marci's will in the Strahov diplomatary and the present
  location of the Caramuel letters were not established; both are flagged.

## Next test

1. **Národní archiv, Prague:** order a scan of *Jesuitica XLVI 4* (Tepenec's
   testament) and the Mělník correspondence registered at FHKA Bücher 699 f. 552r.
2. **Strahov Library:** find and order the 1666 Marci will from the diplomatary
   (using Ryba 1969, pp. 95-108, for the shelf mark).
3. **Archiv hlavního města Prahy:** search the Old Town records for an estate
   inventory of Georg Baresch (died 1646-1662); it is the only possible source for
   his library list.
4. **APUG, Rome:** order APUG 557 f. 353r-354v with a written description of
   f. 354r (as A2 already requested).
5. Open the 2024 Marci edition at p. 35 ("Základní přehled souboru") to extract the
   repositories of the Caramuel and other non-Kircher letters, then query those
   archives.

Pre-registered decision rule: if steps 1-3 find no book list or inventory, the
Baresch/Tepenec library question is closed as a documented negative and the
dossier becomes the final deliverable for that thread.
