# D1 imaging - inventory of imaging material for Beinecke MS 408

Date: 2026-12-16. Workstream folder: `wave1/d1-imaging/`.

## Question

What imaging material for the Voynich manuscript (Beinecke MS 408, Yale) is actually public and downloadable today: the Beinecke IIIF set, the Lazarus Project multispectral images released in 2024, and any published multispectral PDFs or datasets? What remains inaccessible, and what should be requested from the Beinecke, through which contact path?

## Data

- Shared read-only data: `tmp/voynich-2026-12-16/manifest.json` (Yale IIIF Presentation 3 manifest, 403,033 bytes), `beinecke.html` (saved copy of the Yale Voynich collection page, 52,818 bytes).
- Live endpoints probed on 2026-12-16 with `curl` (HEAD and small GET/range GET).
- Lazarus Project release: public Google Drive folder `1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig`, announced by Lisa Fagin Davis on Manuscript Road Trip, 2024-09-08: <https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/>.
- No scans on the NAS were needed.

## Method

1. Parsed the IIIF manifest: 213 canvases, each with an Image API 2 service id, dimensions, and a `rendering` entry for a full-size TIFF.
2. Probe with curl: manifest, catalog page, OAI MODS record, PDF rendering, one `info.json`, one full JPEG, one TIFF region, and the `/download/tiff/<id>` endpoint. Controls: a non-existent TIFF id returns 404 (negative), a known-good id returns 200 (positive); a non-existent IIIF `info.json` returns 403 (WAF), so status codes are read with care.
3. Swept all 213 `/download/tiff/<id>` endpoints (8 parallel HEADs) because the manifest advertises them for every canvas; retested the failures and one earlier success.
4. For the multispectral release, decoded the `_DRIVE_ivd` JSON embedded in each public Drive folder page (script `src/gdrive_list.py`), recursed the four top-level folders, and summed Drive-reported file sizes. Two files were actually GET-downloaded to `/tmp` to confirm the files are real and match their reported types, then deleted.
5. Pre-registered download threshold: the task sets a 100 MB limit for downloading multispectral material. The full inventory was computed *before* deciding: 45.16 GB. Therefore nothing was downloaded into `data/`.

## Results

### 1. Beinecke IIIF set (all 213 canvases)

Manifest: <https://collections.library.yale.edu/manifests/2002046> -> HTTP 200, `application/json`.

- 213 canvases: 204 folio-like entries (including multi-part foldouts) plus 9 bracketed cover/binding entries.
- Total 2,507,397,713 pixels (~2.51 GP). Widths 1,030-9,078 px; heights 1,221-7,268 px. The widest item is "88v and 89r" (9,078 x 3,777).
- IIIF Image API 2, level 2. Verified: `info.json` 200; full-size JPEG 200; TIFF output 200 (a 256x256 TIFF region returned 121,209 bytes, `image/tiff`). The service allows the full image area (maxArea 10,145,070 equals 2691 x 3770 for f2r).
- Sample full-size JPEG sizes: 2,057,677 B (11.3 MP), 1,712,121 B (10.4 MP), 7,549,178 B (34.3 MP foldout) -> ~0.19 bytes/pixel, so the complete JPEG set is roughly 0.5 GB (estimate, not a full download). A 1,346-px-wide derivative is 414,578 B / 161,132 B for two samples.
- PDF rendering <https://collections.library.yale.edu/pdfs/2002046.pdf>: HTTP 200, `application/pdf`, 118,428,581 bytes, 214 pages, 216 embedded images, page images RGB JPEG at 2,000 px height (a downsampled facsimile, not full resolution). Note: a range request was ignored (server returned 200, not 206), so this file was fetched in full, inspected, and deleted.
- Catalog HTML <https://collections.library.yale.edu/catalog/2002046>: HTTP 202 with a 1,995-byte WAF challenge to curl. It is a public page in a browser (the shared saved copy is 52,818 bytes), but scripted clients are challenged.
- OAI MODS record (from the manifest `seeAlso`): HTTP 200, XML, 4,511 bytes.

### 2. Lazarus Project multispectral images ("2024" = release year, capture 2014)

The imaging was done in 2014 by the Lazarus Project (Megavision E7 camera; Chester F. Carlson Center for Imaging Science, RIT); Lisa Fagin Davis published it in September 2024 after Roger Easton supplied the files. Ten pages were imaged: **1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v**.

Drive folder contents (public, no login; Drive-reported sizes):

| Folder | Files | Size |
|---|---:|---:|
| Raw TIFFs (16-bit, multi-band) | 428 | 43.05 GB |
| Processed_Images (PCA/MNF/SAM renders) | 38 | 1.58 GB |
| Lab_true_color_TIFF | 6 | 506.6 MB |
| RGB_true_color_JPEG | 6 | 16.7 MB |
| READ ME.pdf | 1 | 58,338 B |
| **Total** | **479** | **45.16 GB** |

- Raw captures per page: 38-46; spectral bands per page: 22-30; 30 distinct band codes in the filenames (12 narrowband reflectance from MB365UV to MB940IR, 8 transmission TX450RB-TX940IR, 10 broadband white-light/UV WBRB.../WBUV...).
- Verified GETs: READ ME.pdf (58,338 B, PDF 1.6) and `Voynich_116v_PSC.jpg` (2,474,519 B; JPEG, 8176x6132, 8-bit, MegaVision E7, CIELab). Both matched their advertised types/sizes.
- A companion "MS Browser" at voynich.nu serves the same ten pages: <https://www.voynich.nu/q01/index.html> (HTTP 200). A community paint-removal derivative is at <https://oshfdkbw.pages.dev/> (HTTP 200; derived, not primary).

### 3. Other public imaging material (not multispectral)

- Internet Archive `TheVoynichManuscript` item: derived JP2 zip (33.1 MB), PDF (56.2 MB), DjVu/EPUB - a third-party derivative, not an authoritative image source.
- Chemical analysis of inks and pigments: the catalog page's old PDF link now redirects to HTML; the working file is <https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf> (HTTP 200, 6,059,189 B). Related to imaging but not an MSI dataset.
- The 2016 Yale University Press facsimile and the 2017 Siloe facsimile are print/reading-room only.

## What remains inaccessible

1. **Multispectral coverage of 203 of the 213 canvases (~95%)**. Only ten pages were ever imaged (2014), and only those are public.
2. **The Rosettes page (f85v+f86r) MSI**. voynich.nu reports that at least part of it was scanned and appeared in Clemens (2016), but the image is not public.
3. **Any newer or higher-quality MSI**. None is published; the released raw files are 2014 16-bit captures.
4. **The original manuscript**. Yale has restricted physical access (fragility + volume of requests); it is available only in exceptional circumstances (see the shared `beinecke.html`).
5. **Seven original TIFFs are missing**. Sweep of all 213 `/download/tiff/<id>` HEADs: 206 x HTTP 200, 7 x HTTP 404. After a cool-down the same 7 returned 404 again while a control id returned 200, so these are genuinely absent at that endpoint: 1r, 2r, 8v, 9v, 18r, 18v, 19v. The IIIF service still generates TIFF for them (verified on 2r: 121,209-byte 256x256 region). Earlier 403 responses were transient throttling.
6. Full-resolution JPEGs are not bundled: the only bulk facsimile is the 118 MB, 2,000-px-high PDF; the full JPEG set must be fetched page by page (~0.5 GB estimated).

## What to request from the Beinecke, and how

Contact path (from the Beinecke/Yale pages):
- Email: **beinecke.library@yale.edu**
- Telephone: (203) 432-2972
- Mail: Beinecke Rare Book & Manuscript Library, P.O. Box 208330, New Haven, CT 06520-8330

Requests:
1. **Access to the original for imaging** (if new MSI is needed): submit a proposal to the email above. It must describe the project, explain why access to the original is necessary, and show the scholarly contribution (e.g. peer-reviewed publication plans). Yale states access is granted only in exceptional circumstances and that researchers should first consult the existing scans.
2. **Imaging/reproduction services**: same email for reproduction orders and questions; formats and costs are quoted on request.
3. **Specific missing material**: ask whether the 2014 Rosettes MSI file can be released, and whether the 2014 Lazarus set can be linked from the digital library. (The ten-page set itself needs no request - it is publicly downloadable.)
4. **Technical questions about the MSI files**: the Lazarus Project, lazarusprojectimaging@gmail.com, (585) 275-2548 (secondary; the Beinecke owns the manuscript).

Beinecke notes it cannot respond to individual theories about the manuscript, so requests should be framed as concrete imaging/access proposals.

## Limitations

- Drive sizes are metadata reported by Google Drive, not byte-verified for all 479 files (two files were verified).
- The total JPEG size for the Yale set is an estimate from three samples (~0.19 B/px), not a full download.
- TIFF endpoint status needed repeat probes; throttling produced transient 403s before the stable 404/200 pattern emerged. The reason the seven originals are absent is unknown.
- I did not view the MSI images (that would require downloads beyond the 100 MB threshold); this report is a file-level and endpoint-level inventory.
- "Lazarus Project 2024" is the release date; the captures are from 2014.
- The catalog page was bot-challenged, so access-policy quotations rely on the shared saved copy from the same public page.

## Next test

1. On a machine with bandwidth, download `Processed_Images` (1.58 GB) and check whether the f1r marginal alphabets are legible enough to reproduce Davis's transcription independently; compare with the IIIF visible-light image of f1r as a control.
2. Register the ten MSI pages against their IIIF counterparts to measure geometric alignment before any multispectral/visible comparison.
3. Compare the seven missing original TIFFs with IIIF-generated TIFFs (resolution, bit depth) to see whether the generated version is an adequate substitute.
4. Ask the Beinecke for the Rosettes MSI file and for a bulk full-resolution download option; if refused, document the reason.
