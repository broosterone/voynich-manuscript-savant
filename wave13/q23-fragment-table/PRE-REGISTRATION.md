# Q23 - Fragment table: what would restore a plaintext?

Pre-registration written before any computation on the corpora, 2026-12-16.

## Question and source

**Q23 (S140).** "The recipe loses information by construction; deducing a fragment table does not restore a plaintext - what would?"
Source: `docs/PISTES.md`, entry "Apres l'etude 140" (2026-12-15), repo state `open`.
Underlying study: `research/2026-12-15-dictee-des-blancs/RAPPORT.md` and `PROTOCOLE.md` of `alxbouchard/voynich-research`.
The recipe: a "dictation" in which a reader announces the first written vowel of a word and whether it ends in `s`; a scribe writes for each call a memorised model that contains an interior space; models are concatenated. Study 140 showed that this recipe needs at least 87 models for the 148 spaces of f114v and at least 1137 models for one common table over 937 lines. Their own protocol adds: even with the right table, only one vowel and one indicator per word survive, "avec perte du reste".

## Formal model (fixed before analysis)

Let W = w_1..w_n be the plaintext word sequence, C = c_1..c_n the call sequence, M = m_1..m_n the model sequence, O = the written output. The recipe is the Markov chain

  W -> C -> M -> O

with C a deterministic lossy function of W, M a function of C given a table, and O a concatenation of M with the first left margin and last right margin free. By the data-processing inequality I(W;O) <= I(W;C) = H(C) (C is deterministic from W). No amount of model-table or segmentation recovery can exceed this ceiling.

## Data

- Voynich: `ZL3b-n.txt` (EVA), shared read-only corpus. Words parsed from IVTFF lines; prose and labels are pooled, and a prose-only sensitivity is reported.
- Latin control: `nathist_book16.txt` (Pliny, Naturalis Historia book XVI), the control text used by the Codex protocol; 9243 whitespace tokens.

## Channels (all defined now)

For a word w, lowercased and stripped of punctuation:

- phi1(w) = (first vowel in {a,e,i,o,u} or none, ends with s). 10 main classes + a no-vowel class.
- phi1y(w) = same with y also counted as a vowel (sensitivity only).
- phi2(w) = (last vowel, first consonant after it or none).
- phi3(w) = (first letter, last letter).
- phi4(w) = (length bucket: 1-3, 4-5, 6-7, 8+, second letter or none).
- phi0(w) = w (positive control: a lossless channel).
- phirand(w) = uniform random class among 10, independent of w, with a fixed seed (negative control).

## Experiments and primary hypotheses

All hypothesis tests are on held-out halves (split the token stream in two; estimate on one half, evaluate on the other; average both directions). "Exact word recovery" = the predicted word equals the true word token.

**E1 - Information ceiling.** Compute H(phi) in bits per word for phi1, phi1y, phi2, phi0 and phirand on Latin and on Voynich, and the token-weighted mean class size (number of distinct word types sharing a call) and the fraction of tokens whose class holds >= 2 types.

- **H1 (ceiling).** On Latin, held-out exact word recovery from phi1 with an oracle unigram model (the most frequent word of the class in the training half) is <= 20%.
- **H2 (context does not rescue).** Adding the previous plaintext word as context, with backoff to the unigram call model, raises recovery but keeps it <= 50%.
- **H4 (Voynich no easier).** The token-weighted mean phi1 class size is at least as large in the Voynich corpus as in Latin.

Decision rule: a hypothesis is supported if the measured value satisfies the stated inequality, refuted otherwise, and either outcome is reported.

**E2 - Redundancy.** Combine phi1 and phi2 (joint channel), recompute class size and held-out recovery.

- **H5 (redundancy insufficient).** With phi1+phi2, at least 50% of Latin tokens remain in classes with >= 2 competing types and held-out unigram recovery is <= 60%.

**E3 - Segmentation.** Using the exact 10-model table of the Codex protocol:
A: `kain ch` / `kain chckh`; E: `ol lk` / `ey d`; I: `aiin o` / `y ok`; O: `edy qo` / `eedy l`; U: `kar sh` / `tar s`.
Generate O from Latin call sequences (one model per call). Count, by dynamic programming, the number of parsings of O into table models, and the number of distinct call sequences among them. Repeat with a prefix-free relabelling of the same 10 calls (each model gets a unique terminal symbol), which is a positive control for unique decipherability.

- **H3 (segmentation is not the bottleneck).** With the Codex table, at least 25% of generated lines of >= 10 calls admit >= 2 parsings; with the prefix-free relabelling, 0 lines admit >= 2 parsings; and the call-level recovery in H1-H2 is unchanged because it already assumes the call sequence is known.

**E4 - What would restore a plaintext.** Define "plaintext restored" as >= 90% held-out exact word recovery. Compute the k-channel curve for k = 1..4 using the fixed channel order phi1, phi1+phi2, +phi3, +phi4. Report the smallest k reaching 90%. Also compute the residual uncertainty H(W|C) in bits per word on Latin: this is the side information an external source (parallel text, crib, glossary) would have to supply per word. Exploratory (not a hypothesis test): a crib experiment in which a growing aligned prefix of plaintext is revealed and the remaining tokens are predicted with a word bigram estimated from the crib.

**E5 - Controls.** phi0 must give 100% held-out recovery and H = H(W). phirand must give recovery equal to the most-frequent-word baseline (within 1 point) and no context gain. A word-shuffled Latin control must show that any context gain comes from real word order.

**E6 - Voynich application.** Apply phi1 to the Voynich corpus, report the class-size distribution for the most frequent calls and the empirical H(C); compare with Latin (H4). No word-level recovery is measurable on Voynich because no word has a verified meaning.

## Image-data statement (pre-registered scope)

If the question is pursued at the level of the physical gesture, the needed image data are: full-resolution colour IIIF scans of the folios (Yale Beinecke MS 408), plus raking-light or multi-spectral images that make pen-lift and ink-deposit boundaries visible, and expert annotation of model boundaries on a sample of lines. This would address only the segmentation of M (E3), not the information lost by C; E1/E4 quantify that residual loss. Text-only work is what this subagent can execute; no image inspection is claimed.

## Reproduction

All scripts in `src/`, outputs in `data/`. Corpora are read-only; every generated file stays in this folder. No tuning on outcomes: channels, thresholds and hypotheses above are frozen before the first run.
