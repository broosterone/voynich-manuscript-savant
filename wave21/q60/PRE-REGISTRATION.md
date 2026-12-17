# Q60 pre-registration - a different design for the label-object link

Workstream Q60, wave 21. Date: 2026-12-17. Folder `wave21/q60/`.
Written and hashed **before** any statistic on the manuscript data was computed.
Question (Codex repo map, Q60): *"Labels and objects: no link between label form and
neighbouring object was found; can a different design test it?"* (source
`docs/PISTES.md`, section "Mots et dessins").

No word is assigned a meaning. Every token is an unread form.

## 1. Prior state (read before designing)

- Codex study `research/2026-12-10-etiquettes-et-objets`: within-page comparison of
  label units (first word, 1-3 sign prefixes/suffixes), **max statistic over 54 units**,
  5,000 within-page permutations, threshold 0.0167. **No unit passed.** Nearest:
  container labels with no final `r` (0/36 vs 22/141 plant fragments on the same
  pages; corrected p = 0.087), balneological `o-` (p = 0.09), label length
  (p = 0.026/0.031, uncorrected).
- Codex follow-up `research/2026-12-12-recipients-fin-r`: 0/36 ZL and 0/33 IT
  container labels end in `r`; the only new prediction (tubes/basins) **failed**
  (p = 0.55 ZL, 0.17 IT); about half of the container attributions are uncertain;
  the observation was selected among 54 units and stays unconfirmed.
- Our `wave3/b3-labels`: label catalog; repeated labels are **not** more common than
  chance. Our `wave4/b4-label-registers`: cross-register overlap is **lower** than
  chance and within-register repetition higher, but both effects are carried by
  single-character labels and by page clustering, and vanish in the strict
  sensitivities. **Neither wave tested object association** (map note: "Label
  catalogues and register structure, not object association").

## 2. What this design changes

1. **No scan over units.** One multivariate statistic per contrast. The Codex design
   paid a 54-unit multiplicity; here there is nothing to correct.
2. **D1 is a pairwise U-statistic** over all token pairs (string similarity), not the
   presence/absence of one prefix or suffix.
3. **D2 is held-out prediction across pages** (leave-one-page-out), not only a
   within-page contrast; it asks whether a kind's label style generalizes to a page
   the model has not seen.
4. The object variable is the **full qualifier taxonomy** of the extended catalog,
   not three hand-picked comparisons.
5. An **in-data negative control** (random splits of one kind) is added to the
   synthetic known-answer controls.

## 3. Hypotheses

- **H_obj:** the form of a label carries information about the kind of object next to
  which it is written, beyond the general style of its page.
- **H0:** within a page, object kind is exchangeable with respect to label form.

## 4. Data (frozen)

- `ZL3b-n.txt` (Zandbergen-Landini, IVTFF Eva- 2.0, v3b), `IT2a-n.txt`
  (Takahashi, IVTFF EvaT 2.0, v2a).
- Extended label catalog of `wave4/b4-label-registers` (`label_occurrences.csv`),
  copied read-only to `data/input_label_occurrences.csv`
  (sha256 fbe05bf8d5cc60954eb74c6d79a34f5e7ecba5df7dd6eefce4f954f9c0265188;
  ZL 1,029 / IT 1,039 occurrences). Same IVTFF cleaning and tokenisation as b3/b4.
- **Kinds** from the IVTFF label qualifier: `c` = container, `f` = plant fragment,
  `s` = star, `n` = nymph (baths), `t` = tube/basin, `z` = zodiac. The mapping of
  `c`/`f` to the Codex study's "recipients"/"fragments" is fixed by its counts
  (36 containers = 36 `c` tokens; its 141 fragments lie inside the 207 `f` tokens of
  those pages). Other qualifiers (`0`, `a`, `p`, `x`) carry no object distinction and
  are excluded from kind analyses.
- **Mixed pages** (>= 2 kinds with >= 2 tokens each): 17 per transcription -
  11 pharmaceutical pages for container vs fragment, 6 balneological pages for
  nymph vs tube. These are the only pages where a within-page object contrast
  exists at all.
- `GC2a-n.txt` (v101) is not used: label qualifiers are not established for it here.
- Structure inventory (pages x kinds) is in `data/structure_inventory.csv`; it is
  design information, not a result.

## 5. Statistics

### D1 - pairwise similarity contrast (within page)

- Token similarity `s(i,j)` = Jaccard index of the character-bigram sets,
  bigrams including `^` (start) and `$` (end) markers.
- Contrasts: **C1** container vs fragment (pharma mixed pages); **C2** nymph vs
  tube (balneological mixed pages).
- Statistic: `Delta = mean s over same-kind pairs - mean s over different-kind pairs`,
  pooled over all unordered pairs of distinct occurrences on the contrast's pages.
  (The number of same-kind and different-kind pairs is invariant under the
  permutation, so the difference of means is a proper statistic.)
- Null: kind labels shuffled within each page. B = 10,000 permutations,
  seed 20261217. One-sided p (Delta > 0) = (1 + #{Delta_perm >= Delta_obs}) / (1 + B).

### D2 - held-out kind prediction (across pages)

- Mixed pages only. For each held-out page P and each kind k: character-bigram
  model with add-0.5 smoothing (boundary markers `^`, `$`), trained on all tokens
  of kind k on pages other than P. Candidate kinds: those with >= 8 training tokens.
- For each token on P: log-likelihood under every candidate model; **rank of the true
  kind**; normalised rank `r = (rank-1)/(K-1)`, ties averaged.
- Statistic: `T = mean r` over all eligible tokens. Smaller T = better prediction.
- Null: true kinds shuffled within each page (the leave-one-page-out models do not
  change under this permutation). B = 10,000, seed 20261217. One-sided
  p (T < observed) = (1 + #{T_perm <= T_obs}) / (1 + B).

## 6. Thresholds and claim rule

- **Claim** for a given test: p < 0.025 in **both** ZL and IT (project convention,
  as in b3/b4). With 2 contrasts in D1 and 1 pooled test per transcription in D2,
  this two-transcription requirement is the multiplicity control; exact p-values are
  always reported and a p at the permutation floor is reported as such.
- **Suggestive:** p < 0.05 in one transcription only.
- Sensitivities and descriptives never produce a claim.
- Because ZL and IT are two readings of the same manuscript, their agreement is
  replication of the reading, not of the data.

## 7. Sensitivities (pre-declared, no claim)

- **S1** multi-character tokens only (D1, D2).
- **S2** tokens without `?` (D1, D2).
- **S3** drop diagram/key-like pages f49v, f57v, f66r, f69r (D1, D2).
- **S4** D1 with prefix similarity LCP(i,j)/max(len) instead of bigram Jaccard.
- **S5** D2 with a unigram character model.
- **S6** D1 on length-matched pairs only (|len_i - len_j| <= 1).
- **S7** D2 on all pages (not only mixed).

## 8. Controls

Synthetic corpora on the real page/kind structure (100 seeds, B = 999, alpha = 0.05;
rejection rates reported for D1-C1, D1-C2, D2):

- **N1 null:** tokens i.i.d. from the pooled character distribution.
- **N2 page style:** each page has its own character distribution (Dirichlet, alpha=1,
  over the pooled EVA alphabet), kind-independent.
- **P1 planted:** each kind has its own character distribution, same page structure.

Expected: N1 and N2 at or below 5%; P1 rejects for D2 if the machinery has power.

**R1 in-data negative control:** container tokens split at random into two pseudo-kinds
within their pages, 100 splits, B = 999; the rejection rate should be about 5%.

## 9. Decision rules

- If neither D1 contrast nor D2 reaches the claim rule, Q60 is **answered negatively for
  this design family**: no object-link is detectable from text-only designs, and the
  report states what is missing and what was established instead.
- A positive claim needs the same contrast significant in both transcriptions and must
  survive S1-S3; otherwise it is downgraded to suggestive.
- Post-hoc observations will be labelled as such and cannot reopen the claim.

## 10. What this design cannot fix

- Object kind is the transcriber's judgment from the drawing. No text-only design can
  make it independent of the label text.
- Only two within-page contrasts exist. The astronomical section has no power (star
  labels on 4 pages, never mixed with other kinds); zodiac labels (350/367) carry no
  within-page object contrast at all.
- The container final-`r` observation cannot be confirmed without new labelled objects;
  any further text-only test reuses the same 36 labels.
