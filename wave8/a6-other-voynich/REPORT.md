# A6 - The "other Voynich manuscript" is the Rohonc Codex

Workstream A6 (other manuscript), Voynich assault wave 8, 2026-12-16.
Subagent report. Folder: wave8/a6-other-voynich/.

## 1. Question

The 2026 press story "A 1571 Letter Undercuts the Hoax Theory Around the 'Other Voynich Manuscript' and Reveals a Terrified Scribe" (La Brújula Verde) raises three questions: what is the "other Voynich manuscript", what does the 1571 letter show, and who studies it? This report also keeps the two manuscripts clearly distinct, since the press nickname invites confusion.

## 2. Answer in brief

- The "other Voynich manuscript" is the **Rohonc Codex** (Hungarian: Rohonci kódex), an illustrated 448-page book in an undeciphered script, held in Budapest at the Library and Information Centre of the Hungarian Academy of Sciences (MTA KIK), call number K 114. It shares with Beinecke MS 408 only the "undeciphered manuscript" genre; the nickname is press framing, backed by the paper's own opening phrase, "widely regarded as the second most enigmatic encrypted manuscript in the world" (OpenAlex abstract).
- The **1571 letter** was written on 28 June 1571 by Farkas Porhócs, administrator of the Torony estate, to his lord Boldizsár Batthyány. Its enclosure is two folios, i.e. four pages, written in the same script as the Codex. The letter mentions a deák (scribe) who fears mockery and is ill, and who is willing to bring "the books" to the lord if he is guaranteed safety. The year 1571 is confirmed in the paper's abstract; the day, names and quoted content are press-reported (see status table).
- **Who studies it:** the 2026 paper is by Benedek Láng (Eötvös Loránd University, Budapest), Dóra Bobory, Levente Zoltán Király and Gábor Tokai. Earlier work is by Ottó Gyürk, Miklós Locsmándi, Kálmán Némäti, Viorica Enăchiuc, Attila Nyíri, Mahesh Kumar Singh and others; Benedek Láng published a 2011 monograph. Section 5.4 gives details.

## 3. Data

All files are in data/ and were fetched read-only on 2026-12-16.

| File | What it is |
|---|---|
| google-news-other-voynich.xml | Google News RSS result for the exact query "other Voynich manuscript" |
| article-lbv-rohonc-es.md | La Brújula Verde article (Spanish original), fetched through https://r.jina.ai/ |
| article-lbv-rohonc-en.md | Same article, English edition, fetched through https://r.jina.ai/ |
| crossref-rohonc.json | Crossref record for DOI 10.1080/01611194.2026.2711207 |
| openalex-rohonc.json | OpenAlex record including the paper abstract (inverted index) |
| semanticscholar-rohonc.json | Semantic Scholar record (metadata, OA status) |
| doi-cryptologia-rohonc.md | Failed fetch of doi.org through r.jina.ai (domain temporarily blocked) |
| tandfonline-cryptologia-rohonc.md | Failed fetch of the publisher page (CAPTCHA page) |
| wikipedia-rohonc-codex.txt | Wikipedia "Rohonc Codex" raw wikitext, snapshot 2026-12-16 |
| real-repository-rohonc.html | MTA REAL-MS repository page for the digitized Codex (K 114) |
| google-news-rohonc.xml, google-news-rohonci-hu.xml | Broader press searches (English "Rohonc", Hungarian "Rohonci kódex") |
| article-multkor-rohonc-hu.md | Múlt-kor article (Hungarian), 2026-10-15 |
| article-zenitheye-rohonc.md | zenitheye.net explainer (secondary, unsigned; used only for background) |
| lbv-search-voynich.html, ddg-rohonc.html | Site-search and DuckDuckGo pages used to locate the Spanish URL |
| greekreporter-search.html | Blocked (Cloudflare); no GreekReporter article could be read |

## 4. Method

1. Queried the Google News RSS endpoint given in the task and parsed titles, dates and links (src/find_story.py).
2. The RSS item carried a Google News redirect link; direct resolution returned HTTP 429, and r.jina.ai refused news.google.com as an abused domain. I therefore located the publisher URL by searching labrujulaverde.com itself (the article is linked there as the Spanish original) and fetched it through https://r.jina.ai/, plus its English edition.
3. For the primary source I tried doi.org and tandfonline.com; both are bot-protected (record kept in data/). I recovered the bibliographic record and the abstract from Crossref, OpenAlex and Semantic Scholar public APIs, and rendered the abstract locally (src/show_abstract.py).
4. Corroboration: Múlt-kor (Hungarian press), Wikipedia background, the MTA REAL-MS repository page for the holding, and the shared Yale IIIF manifest for the Voynich side.
5. All claims were classified under PRE-REGISTRATION.md before the paper search: CONFIRMED only from a primary source I could read; REPORTED from press/secondary only.

## 5. Results

### 5.1 What the Rohonc Codex is

The Codex is named after Rohonc (today Rechnitz, Austria), where the Batthyány family kept its library; Count Gusztáv Batthyány donated that library to the Hungarian Academy of Sciences in 1838, and the Codex is still in the Academy's Library (REAL-MS repository page: "a rohonci Batthyány Könyvtárból 1838-ban került az MTA Könyvtárába"; call number K 114 appears in the repository file names).

Physical description (press and Wikipedia, REPORTED): 224 leaves or 448 pages of paper, about 12 by 10 cm, 9 to 14 lines per page, more than 80 illustrations (87 in Wikipedia), first and last pages missing, 19th-century leather binding. The paper carries a Venetian-type watermark usually dated to the 1530s, a terminus post quem only (Wikipedia, citing Láng 2011 and others; zenitheye gives the same range).

Scholarly history: initial enthusiasm after 1838 (some hoped for an ancient Hungarian script); in 1866 Károly Szabó proposed it was forged by Sámuel Literáti Nemes, and mainstream Hungarian scholarship kept the forgery verdict for about a century (Wikipedia body). In 2011 Benedek Láng argued against the hoax. In 2018 Levente Zoltán Király and Gábor Tokai published "Cracking the code of the Rohonc Codex" in Cryptologia, proposing a code system and a mostly Catholic prayer/breviary content with an internal date of 1593.

### 5.2 Two different manuscripts

| | Voynich manuscript | Rohonc Codex |
|---|---|---|
| Nickname in the story | the Voynich manuscript | "the other Voynich manuscript" |
| Collection | Beinecke Library, Yale University (MS 408; the shared project data is Yale IIIF manifest 2002046, label "Cipher manuscript") | Library and Information Centre, Hungarian Academy of Sciences, Budapest (K 114) |
| Country | United States (New Haven) | Hungary (Budapest) |
| Script | Voynich script (EVA transcription convention) | Rohonc script, hundreds of distinct signs, probably written right to left |
| Support | (not re-checked here) | paper, Venetian-type watermark of the 1530s |
| Size | (not re-checked here) | 448 pages, about 12 by 10 cm, 9-14 lines/page |
| Date evidence | 15th century (press) | paper 1530s; script before 1571; internal note read as 1593 |
| Content | (not re-checked here) | Christian, military and civic illustrations; partial decipherment claimed |
| Research tradition | international | mainly Hungarian, with Romanian, Indian and other attempts |

The two were never the same object; the nickname exists because both are famous unread European manuscripts. The only connection claimed in the article is typological, not material.

### 5.3 The 1571 letter: what it shows

**Discovery (REPORTED).** During the Hungarian National Archives' digitization of 16th-century Batthyány correspondence, historian Béla Hanák noticed a letter with an unusual enclosure and alerted Codex specialists. The letter is catalogued as P 1314, no. 38149 in the Batthyány family archive.

**The document (REPORTED, year CONFIRMED).** Farkas Porhócs, administrator of the Torony estate, wrote in 16th-century Hungarian to Boldizsár Batthyány (1542-1590), a western-Hungarian magnate interested in botany, medicine and alchemy and a friend of the botanist Carolus Clusius. The letter is dated 28 June 1571, three months before Lepanto. With it were two folios (four pages) covered in Rohonc signs.

**Why it had been missed (REPORTED).** Archivist Béla Iványi, before World War II, summarized the enclosure as two papers in Glagolitic script with "primitive drawings" of Eastern-Slavic-style church towers; the authors call this a striking error.

**Letter content (press English edition of La Brújula Verde, translating the paper's translation; REPORTED wording).** Porhócs reports that the deák does not want to travel up to the lord's main residences:
- "The man says Batthyány would make him write a letter there that, in his own words, he would not know how to write. He fears the other secretaries would laugh at him and never leave him in peace. He also claims to be very ill, with one side of his body burning and the other freezing."
- "Even so, the scribe would be willing to appear before his lord, and to bring 'the books', if Batthyány came down to Torony and the preacher guaranteed that nobody would harm him."
Porhócs sent a sample of the man's writing, composed at Torony, and said he could not send the man himself because he was on the lands of a nobleman named Zrínyi. This matches the abstract's phrase that "We find him in the southern territory of the Kingdom of Hungary in 1571" (Zrínyi lands lay to the south, while Torony is in the west).

**Physical checks by the authors (REPORTED).**
- The letter was folded like an envelope; one sheet fits it exactly, the other retains a fold from being folded to fit.
- Damage to the sheets predates their insertion in the letter.
- The sheets are not stray leaves of the Codex: Codex leaves are 11.5-12 cm high and about 9 cm wide, the new sheets about 10 by 10.2 cm before damage.
- No visible watermark on the new sheets; paper and ink look very similar to the Codex; the writing is a different size with wider spacing.

**What the paper concludes (abstract, CONFIRMED as the paper's claims).**
- The Codex "likely entered the Batthyány Library ... around the year 1571, not in later centuries."
- "The manuscript was in all likelihood produced in Hungary, or at least within the Central European region."
- "Its author was an erudite individual, a deák (scribe), rather than an unlearned genius or a religious sect."
- "Invented before the year 1571, the Rohonc script constitutes an exceptionally early instance of an artificial language system - or, at the very least, an artificial writing - predating most similar efforts by several decades."
- "It is now possible to definitively rule out the hypothesis that the Rohonc Codex is a 19th-century forgery or hoax, as its script has independently survived in at least two distinct contexts, one of which is a dated sixteenth century source."
- "The four newly discovered pages can be read coherently using the same decryption method previously applied to the Codex."

The last two sentences are the authors' claims. The evidence for the hoax conclusion is the existence of the script in a dated, independent context (the 1571 enclosure), not a new physical dating of the Codex itself.

**Dating tension (REPORTED).** The Codex had been placed in the 1590s because of an internal note read as "1560 years since the Ascension of Christ" (= 1593), earthquake references matching events near Vienna in 1590, and apparent dependence on the Károli Bible (1590). The authors suggest slow composition over years or later additions, and argue from internal structure that much of the text existed by 1571 (e.g. chapter-opening formulae already developed on the new sheets, and a "bed" symbol that looks like an abbreviation of a "stretcher" symbol appearing near page 161). They call this their own reasoning, not an independent dating.

### 5.4 Who studies it

- **2026 paper team:** Benedek Láng (historian of science, Eötvös Loránd University, Budapest), Dóra Bobory (historian; author of a 2009 biography of Boldizsár Batthyány), Levente Zoltán Király, Gábor Tokai.
- **2010s decipherment program:** Király and Tokai (2018 Cryptologia paper; Tokai's 2010-2011 articles on imagery, evangelist codes and year numbers).
- **Monographic background:** Benedek Láng, 2011 book on the Codex.
- **Earlier analysts:** Kálmán Némäti (1889 alphabet, 1892 study), Ottó Gyürk (1970 systematic analysis of sign order and numbers), Miklós Locsmándi (1990s computer analysis).
- **Proposed translations:** Attila Nyíri (1996, Sumero-Hungarian), Viorica Enăchiuc (2002, Daco-Romanian), Mahesh Kumar Singh with Bárdi (2004, Brahmi-Hindi). Wikipedia records that each was criticized for inconsistent transliteration; none is accepted.
- **19th-century scholars who examined it:** Ferenc Toldy, Pál Hunfalvy, Albert Mahl, Josef and Konstantin Jireček, Bernhard Jülg, and the painter Mihály Munkácsy.
- **Institutions:** MTA KIK holds the Codex; scans are in the REAL-MS repository (real-ms.mtak.hu/80) and on archive.org; the letter is in the Hungarian National Archives (REPORTED).

## 6. Numbers and their status

Per PRE-REGISTRATION.md: CONFIRMED = read in a primary source; REPORTED = press/Wikipedia only.

| Claim | Value | Status |
|---|---|---|
| Paper title, authors, journal, DOI | Láng, Bobory, Király, Tokai; Cryptologia; 10.1080/01611194.2026.2711207 | CONFIRMED (Crossref/OpenAlex) |
| Paper publication date | 2026-10-14 | CONFIRMED (Crossref/OpenAlex) |
| Letter year | 1571 | CONFIRMED (abstract) |
| Four pages in Codex script | 2 folios = 4 pages | CONFIRMED (abstract) |
| Letter day and writer/recipient | 28 June 1571; Farkas Porhócs to Boldizsár Batthyány | REPORTED (press) |
| Letter shelfmark | P 1314, no. 38149 | REPORTED (press; archive catalogue not consulted) |
| Codex pages / leaves | 448 pages / 224 leaves | REPORTED (press, Wikipedia) |
| Illustrations | 87 (Wikipedia) or "more than 80" (press) | REPORTED |
| Page size | about 12 by 10 cm | REPORTED |
| Lines per page | 9-14 | REPORTED |
| New sheets size | about 10 by 10.2 cm | REPORTED |
| Codex leaf size | 11.5-12 cm high, about 9 cm wide | REPORTED |
| Call number | K 114 | Indicated on the MTA REAL repository page (file names); catalog entry not consulted |
| Internal date note | 1593 | REPORTED (press, Wikipedia) |
| Content identified | about 98 percent | REPORTED (press; the abstract says "much of the text decipherable") |
| New pages content | passages from Luke's Gospel | REPORTED (press) |

## 7. Limitations

- The full paper was not readable: doi.org was blocked through r.jina.ai and tandfonline.com served a CAPTCHA. All details beyond the abstract (shelfmark, measurements, letter translation, the 98 percent figure, the page 65/161 arguments) are press-reported, not checked against the paper.
- I did not inspect the 1571 letter or its digitized images, nor the Codex pages, page by page. Only the article's two embedded figure URLs were seen as links, not opened.
- The "definitively rule out" hoax conclusion is the authors' own formulation; no independent replication or published critique was found in this pass, though I did not run an exhaustive rebuttal search.
- Wikipedia is tertiary and its article is already updated with the 2026 paper (it cites Láng et al. 2026), so it cannot serve as independent corroboration of paper claims.
- The paper's 1571 library-entry claim depends on interpreting the letter and the enclosure as a coherent unit; the authors' physical argument is plausible but was not re-checked here.
- Press coverage is thin: La Brújula Verde in two languages and Múlt-kor; GreekReporter could not be fetched (Cloudflare).

## 8. Next test

1. Obtain the full Cryptologia text (institutional access or author copy) and verify the letter translation, shelfmark and 98 percent claim against it.
2. Request or view the digitized leaf of P 1314, no. 38149 from the Hungarian National Archives and independently compare its signs with Codex pages.
3. Ask an independent paleographer whether the four pages and the Codex could share a single hand.
4. If a Codex transcription exists, run the project's C4 discriminative feature battery on Rohonc as an out-of-family control, side by side with the Voynich, to quantify how much (or little) the two "enigmatic" texts actually resemble each other.
5. Check for published rebuttals once Cryptologia assigns the article a volume/issue.

## 9. References

Primary

- Láng, B., Bobory, D., Király, L. Z., and Tokai, G. (2026). New evidence on the Rohonc Codex: authorship, provenance, and script continuity. Cryptologia, 1-24. https://doi.org/10.1080/01611194.2026.2711207 (metadata and abstract read via Crossref and OpenAlex)
- Library and Information Centre, Hungarian Academy of Sciences, REAL-MS repository, Rohonc Codex page: https://real-ms.mtak.hu/80/
- Yale University Library, IIIF manifest 2002046 ("Cipher manuscript"): https://collections.library.yale.edu/manifests/2002046 (shared project data)

Secondary

- La Brújula Verde (Spanish original): "Una carta de 1571 descubierta en Budapest confirma la autenticidad del misterioso Códice Rohonc y revela que el escriba que lo redactó estaba aterrorizado", 2026-10-14. https://www.labrujulaverde.com/2026/10/una-carta-de-1571-descubierta-en-budapest-confirma-la-autenticidad-del-misterioso-codice-rohonc-y-revela-escriba-que-lo-redacto-aterrorizado
- La Brújula Verde (English edition): "A 1571 Letter Undercuts the Hoax Theory Around the 'Other Voynich Manuscript' and Reveals a Terrified Scribe". https://www.labrujulaverde.com/en/2026/10/a-1571-letter-undercuts-the-hoax-theory-around-the-other-voynich-manuscript-and-reveals-a-terrified-scribe/
- Múlt-kor: "Újabb bizonyíték került elő a rejtélyes Rohonci kódex keletkezéséről", 2026-10-15. https://mult-kor.hu/ujabb-bizonyitek-kerult-elo-a-rejtelyes-rohonci-kodex-keletkezeserol-20261015
- Wikipedia: "Rohonc Codex", snapshot 2026-12-16. https://en.wikipedia.org/wiki/Rohonc_Codex
- zenitheye.net: "Rohonc Codex: Script, 1571 Evidence and Decipherment" (unsigned explainer, used only for background). https://zenitheye.net/rohonc-codex-undeciphered-manuscript-script/
