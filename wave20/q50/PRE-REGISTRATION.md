# Q50 pre-registration - third admissible occurrence of `okchdy`

Workstream Q50, wave20, folder `wave20/q50/`. Date: 2026-12-17.
Written before the confirmatory statistics below were computed. The
inventory of occurrences was already known from reading the sources
(the question itself quotes it); the pre-registration fixes the
definitions, the decision rule and the statistics so that nothing
below can be tuned after seeing a number.

## Question and prior state

Q50 (OPEN_QUESTIONS_MAP.md, from the Codex repo `docs/PISTES.md`,
bullet "Dessins et inscriptions"): *"a third admissible occurrence of
the same group (okchdy) is needed for an independent prediction"*.

Prior state in the sources:

- `VOISINAGE.md`: the two `okchdy` windows (f78r.2, f83v.34) share an
  opening of a conduit; one also shows a character. "Aucune troisième
  occurrence admissible du même groupe dans cet ensemble" (the 60
  masked windows).
- `VOISINAGE_PLAN.md`: the 60 inscriptions are "Ln et Lt simples à
  lectures concordantes et aux positions déjà contrôlées dans les
  bains"; "Les deux occurrences initiales de okchdy ne laissent aucun
  exemple neuf du même groupe dans les 60."
- `gestes-des-bains/gestes/paire/RAPPORT.md`: family `o·X·ch·d·y`;
  4 concordant L* occurrences (f77r.49 `otchdy`, f78r.2 `okchdy`,
  f80r.2 `olchdy`, f83v.34 `okchdy`), all inside the 60-window set;
  the prediction on new figures found no new concordant figure.

## Data

- ZL: `ZL3b-n.txt` (EVA, Zandbergen v3b). IT: `IT2a-n.txt` (EVA-T,
  Takahashi 2a). Shared read-only corpus. GC2a is excluded: its v101
alphabet is not EVA-comparable at glyph level.
- Codex files (read-only copies in `data/codex/`): `key.csv` (the 60
  window loci and viewer positions), `features.csv` (per-window
  consensus votes), `repeats.csv`, `agreement.csv`.

## Definitions (fixed in advance)

- **Occurrence**: a token exactly equal to `okchdy` after IVTFF
  cleaning (`[a:b]`->first reading, `{}` removed, comments removed),
  in a locus of either transcription.
- **Admissible occurrence** (all four required, taken from
  `VOISINAGE_PLAN.md`):
  - A1 same group: exact token `okchdy`;
  - A2 simple `Ln`/`Lt` label: locus text type L, qualifier n or t,
    single-token locus;
  - A3 concordant readings: the same page.locus reads `okchdy` in
    both ZL and IT;
  - A4 position verified on the scan (a window centre exists in
    `key.csv` or an equivalent checked coordinate).

## Decision rule

- Q50 is **closed-positive** if a third occurrence (distinct from
  f78r.2 and f83v.34) satisfies A1-A4. In that case the independent
prediction to evaluate is the one of the source plan (conduit /
opening, C and J motifs), and the motif ratings of that window would
  be read from `features.csv` if present, or requested from new
  masked readings otherwise.
- Otherwise Q50 is **closed-negative (blocked)**: the question stays
  open, and the report must state exactly which criterion fails for
each remaining occurrence, what was established instead, and why no
  further progress is possible from text alone.

## Confirmatory statistics

- **C1 (census).** Count occurrences satisfying A1-A4, per
transcription, and list every exact `okchdy` occurrence with its
  locus type and failed criteria. Deterministic; no threshold.
- **C2 (motif base rate and power, from `features.csv`, 60 windows).**
  Consensus C=1 means both readers saw a conduit, J=1 both saw an
  opening. Let n_CJ be the number of windows with C=1 and J=1.
  Pre-registered statistic: p_CJ = n_CJ / 60 and the exact
  without-replacement probability that k further windows all show
  C&J: P(k) = prod_{i=0..k-1} (n_CJ - i) / (60 - i). Report the
  minimal k with P(k) < 0.0125 (the source study's per-feature alpha,
  0.05/4, quoted in VOISINAGE_PLAN.md). Prediction: P(1) is the
  quantity a single third occurrence would buy; the rule is fixed
  regardless of the observed value.
- **Controls.** ZL and IT are evaluated independently and reported
  side by side; the IT file lacks the Rosette page entirely, so Rosette
  occurrences can never pass A3 by construction (stated, not a finding).
  The 60-window ratings come from two independent masked readers with
the agreement table `agreement.csv`; windows with a disputed vote
  (`?`) do not count as present in C2.

## Descriptive analyses (no claim)

- D1: full inventory of `okchdy` occurrences by section and locus
  type, and of near-variants (tokens containing `okchd`, edit
distance <=2 in L loci).
- D2: family inventory `^o.chdy$` in L loci per transcription, split
  into IT-concordant and ZL-only.
- D3 (exploratory): label share of `okchdy` against
  frequency-matched word types in ZL; reported with both a binomial
  null (p = label token share) and an empirical percentile band; no
  Q50 claim can rest on it.

## Deviations

Any deviation from this plan (data problem, unreadable file, adds a
check) is reported explicitly in REPORT.md with its reason. Negative
results are reported as fully as positive ones.
