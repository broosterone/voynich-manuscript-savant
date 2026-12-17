# E2 literature - REPORT

## Question

What Voynich-manuscript literature appeared in 2024-2026, what does each item claim, what is its status, and has anyone independently replicated it? Which hypotheses gained or lost support?

## Data

All files in this workstream folder `e2-lit/`:

- `data/arxiv-voynich.xml` - arXiv API result for `all:Voynich`, max 50, fetched 2026-12-16 09:53Z (shared dump; live refetch failed: export.arxiv.org returned 503/timeout from this sandbox). 22 entries, 11 dated 2024-2026.
- `data/crossref-voynich.json` - Crossref `query.bibliographic=Voynich`, 100 rows.
- `data/crossref-voynich-2024plus.json` - same query with `filter=from-pub-date:2024-01-01`, 100 rows.
- `data/crossref-control.json` - control query `qwertyzxcvplugh`, 20 rows.
- `data/VEILLE_2026-12.md` - raw from GitHub `alxbouchard/voynich-research` `docs/VEILLE_2026-12.md` (13,737 bytes; byte-identical to the shared `veille.md`).
- `data/news-voynich.xml` - Google News RSS "Voynich", fetched 2026-12-16 09:49Z; 100 items, 53 dated 2024-2026.
- `data/parsed.json`, `data/crossref-2024plus-merged.json` - normalised machine extracts.
- `src/` - parsing and counting scripts (`parse_sources.js`, `merge_crossref.js`, `list_sources.js`, `cite_counts.js`, `show_arxiv.js`, `check_abstracts.js`, `counts.js`).

## Method

1. Fixed the inclusion rule before screening (2024-01-01..2026-12-16; Voynich focus; exclusions for person-name items, pirate listings, metaphors, theatre).
2. Parsed arXiv Atom, Crossref JSON and Google News RSS mechanically; read `arxiv:summary` / Crossref `abstract` fields where present; marked "title-level" otherwise.
3. Classified status as peer-reviewed / preprint / community / press / book.
4. Applied a strict replication rule: "Yes" only for a separate group's verifiable reproduction of the central quantitative claim; press and citation counts are not replication. Citation counts were extracted as an engagement proxy (max found: Tkemaladze preprint 28, Greshko 3, Layfield & Davis 1, Ponnaluri 1, Brewer & Lewis 1).
5. Ran a control: nonsense query returned 0/20 Voynich-titled records.

## Results

- Sources: arXiv 22 entries (11 in window); Crossref 98 unique Voynich-titled records, 45 dated 2024+, merged into 30 distinct works after de-duplication and exclusions; VEILLE contributed 4 further items; Google News RSS 53 press items in window (2024: 11, 2025: 3, 2026: 39).
- Inventory: 14 peer-reviewed/book/review items (A1-A14), 27 preprint/report items (B1-B27), 3 community GitHub analyses (C1-C3), 7 press clusters (D1-D7), plus 3 background decipherment methods.
- Independent replication: 0 full replications; 1 partial (Greshko's Naibbe cipher - blind attacks failed up to 20k units in Frostbyrne, while this project's solver read Naibbe text at 96% without tables given 41k letters of fitting); 1 underlying-observation replication (Currier A/B via Parisel, original observation 1976).
- Convergent findings: no support for 1-1 letter substitution; calibrated tests cannot separate two-key ciphers from the Timm-Schinner copying model; a structured copying/pastiche generator is the strongest current account; no generator reproduces the edge-glyph coupling, the within-line word dependency, or the hapax-rich vocabulary.
- Divergent/unresolved: natural language is neither excluded nor supported; a two-key nomenclator with heavy miscopying survives for Arabic/Hebrew only; binding order is challenged by Layfield & Davis.

## Limitations

- arXiv not fetched live (503/timeout); same-day shared dump used.
- Crossref returns only 100 rows per pull; some items may be missed.
- Main claims for title-only DOI records are provisional.
- Schwartz 2026 and the GitHub projects were not opened directly; described via VEILLE.
- VEILLE is secondary (French), and contains one reference dated 2027-01-02 (after cut-off), excluded from counts.
- No statistical claim of any paper was re-run here.

## Next test

Take the two strongest residual anomalies - edge-glyph coupling and within-line end-to-start word dependency - and test them on the shared transcriptions (ZL3b, IT2a, GC2a) against the Frostbyrne/Tessio22 controls, with a pre-registered power analysis against the Timm-Schinner and Naibbe generators. If both survive a hardened null, they are the best available discriminator between cipher, generator and language.
