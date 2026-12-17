# REPORT.md - A1 anchors: documentary chain of the Voynich manuscript

Workstream A1 (anchors), project *Voynich assault*, 2026-12-16.
Deliverable companion: `ANCHORS.md` (cited timeline, link assessments, inventory status, archive leads).

## Question

Which links in the documentary chain of Beinecke MS 408 - Widemann (1599) -> Rudolf II -> Tepenec ->
Baresch -> Marci -> Kircher -> Collegio Romano/Beckx -> Voynich (1912) - rest on primary sources, which on
later testimony, and which only on speculation? Specifically: is a Widemann inventory, a Tepenec estate
inventory, or a Baresch library list known?

## Data

Read-only shared data: `manifest.json` (Yale IIIF manifest for MS 408) and the Wikipedia dump
`wiki-voynich.txt`. Web sources fetched with curl into `src/` (11 pages from voynich.nu plus two
scholarly PDFs: Guzy 2022, CEUR-WS Vol-3313 paper16; Guzy 2023, Herold-Jahrbuch NF 28). The Beinecke
OAI-MODS record was fetched from the Yale catalogue. All extracted text is in `data/`.

## Method

1. **Evidence grades fixed in advance** (no re-grading after seeing the result): D = documented by a
   contemporary primary record or the object itself; A = attested by later testimony or strong archival
   inference; S = speculative.
2. Every claim was traced to the cited shelf mark or to the manuscript itself. Statements coming only
   from Wilfrid Voynich's own 1921 account were treated as non-independent.
3. **Control for the strongest argument for the Widemann link** (the price match): we asked whether
   600 fl is a discriminating sum. It is not: in 1598 the whole library of Theodor Beza sold for 600 fl
   (Guzy 2022 n.59), Rudolf paid only "a couple of hundred" florins for a Dürer volume, and 370 fl for four
   illuminated Rauwolf herbaria. A 600 fl price is therefore compatible with a single precious codex, a
   small collection, or a whole library.
4. Negative searches were recorded as results (HHStA estate index, Wiener Stadtarchiv, OÖLA Linz for
   Rauwolf's book list).

## Results (numbers)

- **Eight hand-offs** of the MS were assessed: **3 directly documented** (Marci->Kircher 1665;
  Collegio Romano collection->1912 sale; sale->Voynich), **2 attested by inference** (Baresch->Marci;
  Kircher->Collegio Romano), **2 purely speculative** (Rudolf->Tepenec; Tepenec->Baresch), and **1 with a
  documented transaction but speculative manuscript identity** (Widemann->Rudolf, 1599).
- **The three inventories: 0 of 3 found.** No Widemann catalogue, no Tepenec book list, no Baresch library
  list is known.
- Widemann: of 126 book transactions of Rudolf II extracted from c. 6900 archival entries, exactly **1**
  matches the Marci letter's price (500 thaler = 600 fl, March 1599). The transport entry describes only
  "a barrel with all sorts of rare books". **7 codices** from Widemann's c. 1000-volume library have been
  identified by his hand (5 in Leiden, 1 Strahov, 1 ÖNB).
- Tepenec: **8 books** with his ex libris are known (including MS 408, number 19), with numbers up to 40,
  which implies a catalogue. His testament survives (Národní archiv, Jesuitica XLVI 4) but contains **no
  book list**; his estate proceedings were searched in HHStA and Vienna and are presumed destroyed in the
  19th century.
- Baresch: **1** surviving letter (APUG 557 fol. 353) and **0** library inventories; the bequest to Marci is
  known only from Marci's printed sentence of 1662.
- The MS itself is not directly mentioned anywhere between **1665 and 1912 - a 247-year silence**.
- The 1912 sale: c. **280 MSS + 30 printed books** went to the Vatican; Voynich took c. **30 MSS**.
- Correction of the popular story: the collection was stored at **Villa Torlonia, Castel Gandolfo**, not
  Villa Mondragone, Frascati (Potenza 2022, via Zandbergen). The Mondragone story goes back to Hans Kraus
  (1962), 30 years after Voynich's death.

## Limitations

- No physical access to the archives; all shelf marks are taken from published transcriptions and
  citations (Guzy, Zandbergen), not verified on site.
- Much of the synthesis rests on voynich.nu, which is largely the work of one scholar (Rene Zandbergen),
  although it is corroborated by Guzy's independent archival work and by peer-reviewed publications.
- Wikipedia contains demonstrable errors (e.g. Tepenec's ennoblement: 1607 there, 1608-10-20 in the
  nobilitation text) and was used only as orientation.
- The Marci letter is dated 19 Aug 1665 by Zandbergen's reading of MS 408A, but is often cited as 1666.
- Absence of an inventory is not proof of its non-existence: it may survive in private hands or an
  uncatalogued fond.
- Voynich's own statements about the acquisition are demonstrably unreliable; the exact 1912 deal
  remains partly confidential.

## Next test

Highest-value, falsifiable next step: order scans of **FHKA Gedenkbuch Österreichische Reihe 159,
fol. 429r-429v** and **Gedenkbuch 481, fol. 117v-118r** (Vienna), which copy Rudolf's order about the
Widemann books.

Pre-registered decision rule:
- If the entries enumerate titles and include a cipher book / a codex matching MS 408, the Widemann link
  moves from S to A (or D if the MS is described unmistakably).
- If they enumerate all titles and none can be the MS, the Widemann hypothesis is **refuted**.
- If they repeat only "books" without titles, the link stays S and no further archival work on it is
  justified.

Secondary tests: match the APUG 3289 sale list against De Ricci's list of Voynich manuscripts; request any
Baresch/Marci estate inventory from the Prague court records; request the Tepenec testament scan for a
possible book list.
