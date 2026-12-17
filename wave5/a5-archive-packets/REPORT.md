# REPORT - A5 archive packets

Date: 2026-12-16. Workstream A5, *Voynich assault*, wave 5. Folder: `wave5/a5-archive-packets/`.

## Question

Can two ready-to-send request packets be prepared from the existing findings: (1) an APUG reproduction request for the Baresch and Marci letters, and (2) a Beinecke request for multispectral imaging access to MS 408 - each with a formal draft letter, the exact items requested, item citations, and an attachment checklist - without sending anything?

## Data

- `wave3/a2-kircher/FINDING_AID.md` (APUG call numbers, procedure, contacts; compiled 2026-12-16).
- `wave1/d1-imaging/REPORT.md` (Beinecke IIIF and MSI inventory, contact path; 2026-12-16).
- Saved copies consulted read-only: `wave3/a2-kircher/src/archiviopug_servizi.html`, `wb_unigre_contatti.html`, and the shared `tmp/voynich-2026-12-16/beinecke.html`.
- Live read-only checks on 2026-12-16 (curl, status codes only): Yale IIIF manifest 200; `archiviopug.org/servizi/` 200; `unigre.it` contact page 403 to scripted clients (public in a browser).

## Method

1. Extracted every APUG item that belongs to the Baresch/Marci request from the finding aid (section 2 table and section 5 priority order) and recorded it in `data/request_register.json` with shelf mark, faces, date, sender/recipient, evidence grade and known content.
2. Drafted two short formal letters in English (placeholders for sender data), one per repository, around the exact items - not around theories.
3. Added, per packet: an item table, a citation block in each repository's own style, and an attachment checklist.
4. Validation criteria were fixed before running `src/check_register.py`: V1 every shelf mark occurs verbatim in FINDING_AID.md; V2 every shelf mark occurs in PACKETS.md; V3 core counts (7 items = 1 Baresch + 6 Marci, 12 faces; 4 optional); V4 six key contact strings occur in PACKETS.md and in at least one source file.
5. Nothing was sent; no form was requested; no message, automation or config was touched.

## Results

- **Packet A (APUG):** 1 letter; **7 core items - 1 Baresch + 6 Marci - totalling 12 faces** (Baresch bifolium: 4 faces, f. 354r included; Marci: 8 faces across 6 letters). Plus 4 optional context items (2 Kinner letters, index leaves, 568 f. 288r), an 8-point attachment checklist, and the physical-description questions for f. 353-354.
- **Packet B (Beinecke):** 1 letter; **6 request lines** (B1 Rosettes MSI, B2 other MSI inventory, B3 new-MSI proposal, B4 bulk full-resolution download, B5 seven missing TIFFs, B6 digital-library link), an 11-point checklist, and citations to the IIIF record 2002046 and the 2014 Lazarus release.
- **Why the requests are bounded this way:** public MSI covers only **10 pages of the 213 IIIF canvases (4.7%)**, i.e. **203 canvases (~95.3%) without MSI**; the public MSI release is **45.16 GB**, while the visible-light set is **2,507,397,713 px (~2.51 GP)**. The letters therefore ask for existing data first, and only conditionally for new capture.
- **Validation:** `src/check_register.py` ran **39 checks, 0 failures, PASS** (V1 11, V2 11, V3 5, V4 12).
- **Deliverables:** `PACKETS.md` (2 letters, 2 item tables, 2 citation blocks, 2 checklists), `REPORT.md`, `data/request_register.json` (11 APUG items), `src/check_register.py`.

## Limitations

- These are drafts. Nothing was sent, so there are no archive replies and no confirmed current prices, addresses or opening conditions beyond today's read-only checks.
- APUG publishes no e-mail address (as of 2026-12-16): the letter must go through the contact form or by post, and the Archive's own *modulistica* is mandatory for reproductions - the letter alone cannot complete an order.
- The 557A/557B sub-cote and the physical structure of f. 353-354 are not verified; the letter asks the Archive instead of asserting an answer.
- The Beinecke's MSI holdings beyond the ten public pages are unknown; the letter asks for an inventory rather than claiming one.
- The Clemens (2016) reference for the Rosettes lead is incomplete in the source report and must be completed before sending.
- Contact details may change; all were taken from 2026-12-16 sources.

## Next test

1. Fill the placeholders with Matt's details and send Packet A through the APUG contact form (outbound - requires Matt's decision).
2. On receipt of the *modulistica*, paste the A.3 item list into it, keep the register as the copy of record, and re-run `python3 src/check_register.py` after any edit.
3. Send Packet B to beinecke.library@yale.edu with the project description and publication plan attached; log any reply.
4. If APUG answers about f. 354r (content, blank, or archive mark), record the answer as a new finding - it is the one face never seen.
