### Independent Distributional Grammar, Line-Boundary & Generator Audit

**Contributor:** stolenangel ([@moisasADR](https://x.com/moisasADR) on X)  
**Scope:** Purely additive, 100% offline-reproducible structural evaluation (`research/2026-12-14-distributional-grammar-audit/`). **No existing files modified. Zero decipherment claimed.** *(AI-agent assistance disclosed transparently in `RAPPORT.md`, following this repository's convention.)*

---

### Summary of Reproducible Findings (Verified on `ZL3b` & `IT2a`, `seed=42`)

Using only data and scripts already in this repository (`ZL3b-n.txt`, `IT2a-n.txt`, single-author *Macer Floridus* Latin, and `fabriquer4.py` with `F3.CHAINE` initialized), we tested **out-of-sample distributional grammar** (alternating 50/50 even/odd folios) and **folio-order-independent semantic clustering** against `fabriquer4.py` and controlled Latin transformations (syllabification & a Naibbe-style verbose slot cipher):

1. **Out-of-sample HMM sequential gain ($\Delta H$ over unigram):** Voynich B (`+0.0453` bits ZL3b / `+0.0595` bits IT2a / `+0.0571` bits Hand 2) is **8×–10× higher** than `fabriquer4.py` (`+0.0059` bits) and **3× higher** than Naibbe verbose slots (`+0.0186` bits), while Currier A / Hand 1 yields negative HMM gain (`-0.0399` / `-0.0487` bits).
2. **Line-break collapse vs. cross-line suffix agreement:** Both character sandhi (`0.244 → 0.022`) and permutation-debiased Brown class MI (`0.195 → 0.027` ZL3b; `0.204 → 0.000` IT2a) collapse across line breaks in Voynich B (~6× above `fabriquer4.py`'s `0.034` intra-line), **yet adjacent 2-char suffix agreement (`Suf2`, excluding identical repeats) persists across line breaks** (`1.22× → 1.21×`, z=+14.8 / +3.3 in Voynich B; `1.44× → 1.26×` in Voynich A), whereas both `fabriquer4.py` (`0.94× → 0.85×`) and Naibbe slots (`0.92× → 0.81×`) remain `< 1.0×`.
3. **Folio-order-independent Montemurro–Zanette ($I_{MZ}$):** Exact hypergeometric $I_{MZ}$ averages `0.313–0.362` bits in Voynich B (**3.3×–3.8×** above `fabriquer4.py`'s `0.095` bits; Naibbe collapses to `-0.003` bits), sharply separating section-locked content words (`qol`, `qokain` in Section B; `lk-` family, `cheo`, `okeey` in Section S) from flat function-like words (`daiin`, `or`, `dar`, `chedy`).
4. **Hard morphological transition laws & false-space separation:** Isolating `[s / r / or] + aiin` as false spaces (`s aiin` PMI `4.38`, `rev=8.5×`), Voynich B Section B still shows **9 hard forbidden `Suffix → Next Prefix` transitions** (vs **0** in `fabriquer4.py`), a strong two-pole `qo-` rule (`-edy → qo-` `1.97×`, z=+26.0 vs `-aiin/-or/-ar/-al ✕→ qo-` `0.29×–0.38×`), line-final `-am/-m` enrichment (`7.7×`), and the recurring 4-word alternating skeleton `CH → QO → CH → QO` (`126×` across `41` folios, `4.51×` lift).

---

### Offline Verification (1 Command, Zero Network)

```bash
python3 -B research/2026-12-14-distributional-grammar-audit/src/run_audit.py --verify
```

Verified byte-for-byte deterministic against `resultats/summary.json`. Full details in `research/2026-12-14-distributional-grammar-audit/RAPPORT.md`.

