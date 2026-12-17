'use strict';
// X1 refill visibility - verification of the pre-registered predictions.
// Contribution to alxbouchard/voynich-research, extending
// research/2026-12-16-physique-de-la-plume/ (2026-12-16).
// Run from src/x1/: node check.js   (writes data/x1/*)

const fs = require('fs');
const path = require('path');
const M = require('./model');
const { q, qInv, Q0, C_of, runHistory, maxAbsDiff } = M;

const BIN = 0.1;
const D_NOM = 60;
const C = C_of(D_NOM);      // uL
const K0 = 0, K15 = 0.15 * C, K1 = C;
const TAU_INF = Infinity;

const outDir = path.join(__dirname, '..', '..', 'data', 'x1');
fs.mkdirSync(outDir, { recursive: true });

const results = [];
const cases = [];
function pred(id, ok, detail) {
  results.push({ id, ok: !!ok, detail });
  console.log((ok ? 'PASS ' : 'FAIL ') + id + '  ' + detail);
}
function fmt(x) { return Number(x).toPrecision(6); }

function caseRow(id, law, h, run, extra) {
  cases.push({
    id, law,
    V0_over_C: h.V0 / C, M0_over_C: h.M0 / C,
    length_mm: h.segments.filter(s => s.type === 'write').reduce((a, s) => a + s.length, 0),
    refills_over_C: run.refillTotal / C,
    deposit_uL: run.totalDeposit,
    M_end_over_C: run.M_end / C,
    V_end_over_C: run.V_end / C,
    mass_residual_over_C: run.massResidual / C,
    ...extra,
  });
}

// ---------- P1 control: identical histories ----------
{
  const h = { K: K1, tau: TAU_INF, M0: 0.5 * C, V0: 0.5 * C,
    segments: [{ type: 'write', length: 10, v: 5 }] };
  const r1 = runHistory(h, { binSize: BIN });
  const r2 = runHistory(h, { binSize: BIN });
  const dSame = maxAbsDiff(r1.bins, r2.bins);
  const rRK = runHistory(h, { binSize: BIN, rk4: true, substeps: 8 });
  const dRK = maxAbsDiff(r1.bins, rRK.bins) / Q0;
  pred('P1', dSame === 0 && dRK <= 1e-12,
    'same-path diff ' + dSame + ', analytic-vs-RK4 ' + fmt(dRK) + ' q0 (threshold 1e-12)');
  caseRow('P1', 'L1', h, r1);
}

// ---------- P3: L0, refill invisible while V>0 ----------
let p3;
{
  const hA = { K: K0, tau: TAU_INF, M0: 0.8 * C, V0: 0.8 * C,
    segments: [{ type: 'write', length: 20, v: 5 }] };
  const hB = { K: K0, tau: TAU_INF, M0: 0.3 * C, V0: 0.3 * C,
    segments: [{ type: 'write', length: 10, v: 5 }, { type: 'pause', T: 0, refill: 0.5 * C }, { type: 'write', length: 10, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const rB = runHistory(hB, { binSize: BIN });
  const d = maxAbsDiff(rA.bins, rB.bins) / Q0;
  p3 = { d, minVA: rA.V_end / C, minVB: rB.V_end / C };
  pred('P3', d <= 1e-9 && rA.V_end > 0 && rB.V_end > 0,
    'L0 refill mid-stroke: max diff ' + fmt(d) + ' q0 (pred 0); V_end A ' + fmt(p3.minVA) + 'C, B ' + fmt(p3.minVB) + 'C (both > 0)');
  caseRow('P3-A', 'L0', hA, rA);
  caseRow('P3-B', 'L0', hB, rB);
}

// ---------- P4: L0 exhaustion: event yes, split no ----------
let p4;
{
  const hA = { K: K0, tau: TAU_INF, M0: 0.1 * C, V0: 0.1 * C,
    segments: [{ type: 'write', length: 8, v: 5 }, { type: 'pause', T: 0, refill: C }, { type: 'write', length: 60, v: 5 }] };
  const hB = { K: K0, tau: TAU_INF, M0: 0.1 * C, V0: 0.1 * C,
    segments: [{ type: 'write', length: 8, v: 5 }, { type: 'pause', T: 0, refill: 0.5 * C }, { type: 'write', length: 30, v: 5 }, { type: 'pause', T: 0, refill: 0.5 * C }, { type: 'write', length: 30, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const rB = runHistory(hB, { binSize: BIN });
  const d = maxAbsDiff(rA.bins, rB.bins) / Q0;
  const restartAfterGap = (bins) => {
    let sawZero = false;
    for (let i = 0; i < bins.length; i++) {
      if (bins[i] <= 0) sawZero = true;
      else if (sawZero) return i * BIN;
    }
    return -1;
  };
  const inkedA = rA.bins.filter(x => x > 0).length * BIN;
  const inkedB = rB.bins.filter(x => x > 0).length * BIN;
  p4 = { d, restartA: restartAfterGap(rA.bins), restartB: restartAfterGap(rB.bins), inkedA, inkedB, nA: rA.refillEvents.length, nB: rB.refillEvents.length };
  pred('P4', d <= 1e-9 && p4.restartA === p4.restartB && p4.restartA > 0 && inkedA === inkedB && rA.refillEvents.length !== rB.refillEvents.length,
    'restart after the dry gap both at ' + p4.restartA + ' mm; inked ' + inkedA + ' vs ' + inkedB + ' mm; refill counts ' + rA.refillEvents.length + ' vs ' + rB.refillEvents.length + '; max diff ' + fmt(d) + ' q0');
  caseRow('P4-A', 'L0', hA, rA);
  caseRow('P4-B', 'L0', hB, rB);
}

// ---------- P5: L0 recovery mimics refill ----------
let p5;
{
  const tau = 1;
  const hA = { K: K0, tau, M0: 0.9 * C, V0: 0.1 * C,
    segments: [{ type: 'write', length: 6, v: 5 }, { type: 'pause', T: Math.LN2 }, { type: 'write', length: 24, v: 5 }] };
  const hB = { K: K0, tau, M0: 0.9 * C, V0: 0.1 * C,
    segments: [{ type: 'write', length: 6, v: 5 }, { type: 'pause', T: 0, refill: 0.4 * C }, { type: 'write', length: 24, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const rB = runHistory(hB, { binSize: BIN });
  const d = maxAbsDiff(rA.bins, rB.bins) / Q0;
  p5 = { d, MA: rA.M_end / C, MB: rB.M_end / C, VA: rA.V_end / C, VB: rB.V_end / C };
  pred('P5', d <= 1e-9 && Math.abs(p5.MA - p5.MB) > 0.1,
    'L0 recovery(lambda=0.5) vs refill: max diff ' + fmt(d) + ' q0; M_end ' + fmt(p5.MA) + 'C vs ' + fmt(p5.MB) + 'C (unobservable); V_end ' + fmt(p5.VA) + 'C vs ' + fmt(p5.VB) + 'C');
  caseRow('P5-A', 'L0', hA, rA);
  caseRow('P5-B', 'L0', hB, rB);
}

// ---------- P6: L1, speed matching (parallel project pair) ----------
let p6;
{
  const delta1 = C * (1 - Math.exp(-1 / 3));
  const hA = { K: K1, tau: TAU_INF, M0: C, V0: C,
    segments: [{ type: 'write', length: 20, v: 5 }, { type: 'pause', T: 0, refill: delta1 }, { type: 'write', length: 20, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const A2 = rA.bins.slice(200, 400);
  const V_B0 = C * Math.exp(-1 / 3);
  const vB = (s) => {
    const DA = Q0 * Math.exp(-s / 60);
    const VB = V_B0 - C * (1 - Math.exp(-s / 60));
    return qInv(C * DA / VB);
  };
  const hB2 = { K: K1, tau: TAU_INF, M0: V_B0, V0: V_B0, segments: [{ type: 'write', length: 20, v: vB }] };
  const rB2 = runHistory(hB2, { binSize: BIN, rk4: true, substeps: 8 });
  // B mass balance over both paths
  const rB1 = runHistory({ K: K1, tau: TAU_INF, M0: C, V0: C, segments: [{ type: 'write', length: 20, v: 5 }] }, { binSize: BIN });
  const massB = (rB1.massResidual + rB2.massResidual) / C;
  const massA = rA.massResidual / C;
  const d = maxAbsDiff(A2, rB2.bins) / Q0;
  let vmin = Infinity, vmax = -Infinity;
  for (let i = 0; i < 200; i++) { const s = (i + 0.5) * BIN; const v = vB(s); vmin = Math.min(vmin, v); vmax = Math.max(vmax, v); }
  const conv = [];
  for (const sub of [4, 8, 16, 32]) {
    const rr = runHistory(hB2, { binSize: BIN, rk4: true, substeps: sub });
    conv.push({ substeps: sub, maxDiffOverQ0: maxAbsDiff(A2, rr.bins) / Q0 });
  }
  p6 = { d, vmin, vmax, depA: A2.reduce((a, x) => a + x * BIN, 0), depB: rB2.totalDeposit, massA, massB, conv };
  pred('P6', d <= 1e-9 && vmin >= 1 && vmax <= 10 && Math.abs(massA) <= 1e-9 && Math.abs(massB) <= 1e-9,
    'L1 speed match over 200 bins: max diff ' + fmt(d) + ' q0 (threshold 1e-9); v_B in [' + fmt(vmin) + ', ' + fmt(vmax) + '] mm/s; deposits ' + fmt(p6.depA) + ' / ' + fmt(p6.depB) + ' uL; mass ' + fmt(massA) + ' / ' + fmt(massB) + ' C');
  caseRow('P6-A', 'L1', hA, rA);
  caseRow('P6-B2', 'L1', hB2, rB2, { vmin, vmax });

  // profiles.csv
  const lines = ['bin,s_mid_mm,D_A_over_q0,D_B_over_q0,diff_over_q0,v_B_mm_per_s'];
  for (let i = 0; i < 200; i++) {
    const s = (i + 0.5) * BIN;
    lines.push([i, s.toFixed(2), A2[i] / Q0, rB2.bins[i] / Q0, (A2[i] - rB2.bins[i]) / Q0, vB(s)].join(','));
  }
  fs.writeFileSync(path.join(outDir, 'profiles.csv'), lines.join('\n') + '\n');
}

// ---------- P7: L1, known v, hidden refill detectable ----------
// At bin boundaries s_i the observed cumulative deposit gives V_hat(s_i) = V0 - int_0^{s_i} D.
// With v known, the model demands D(s_i) = q0 V_hat(s_i)/C. A hidden refill Delta breaks this
// by exactly q0 Delta/C. Bin sums are exact integrals of the analytic profile, so the residual
// at boundaries is exact (no half-bin offset).
let p7;
{
  const h = { K: K1, tau: TAU_INF, M0: 0.5 * C, V0: 0.5 * C,
    segments: [{ type: 'write', length: 10, v: 5 }, { type: 'pause', T: 0, refill: 0.2 * C }, { type: 'write', length: 10, v: 5 }] };
  const r = runHistory(h, { binSize: BIN });
  const vTrue = (s) => s <= 10 ? 0.5 * C * Math.exp(-s / 60)
                              : (0.5 * C * Math.exp(-s / 60) + 0.2 * C * Math.exp(-(s - 10) / 60));
  let Vhat = 0.5 * C, maxRes = 0;
  for (let i = 0; i < r.bins.length; i++) {
    const s = (i + 1) * BIN; // boundary after bin i
    Vhat -= r.bins[i] * BIN;
    if (s > 10) maxRes = Math.max(maxRes, Math.abs(Q0 * vTrue(s) / C - Q0 * Vhat / C));
  }
  // control without refill
  const r0 = runHistory({ ...h, segments: [{ type: 'write', length: 20, v: 5 }] }, { binSize: BIN });
  let Vhat0 = 0.5 * C, maxRes0 = 0;
  for (let i = 0; i < r0.bins.length; i++) {
    const s = (i + 1) * BIN;
    Vhat0 -= r0.bins[i] * BIN;
    maxRes0 = Math.max(maxRes0, Math.abs(Q0 * 0.5 * Math.exp(-s / 60) - Q0 * Vhat0 / C));
  }
  // binned midpoint estimate (what a naive per-bin reader would get)
  let Vm = 0.5 * C, maxResMid = 0;
  for (let i = 0; i < r.bins.length; i++) {
    const s = (i + 0.5) * BIN;
    const res = Math.abs(r.bins[i] - Q0 * (Vm - 0.5 * r.bins[i] * BIN) / C);
    Vm -= r.bins[i] * BIN;
    if (s > 10.05) maxResMid = Math.max(maxResMid, res);
  }
  p7 = { maxRes: maxRes / Q0, maxRes0: maxRes0 / Q0, maxResMid: maxResMid / Q0 };
  pred('P7', p7.maxRes >= 0.1999 && maxRes0 <= 1e-9,
    'L1 known v: exact boundary residual after refill ' + fmt(p7.maxRes) + ' q0 (pred 0.2), control without refill ' + fmt(p7.maxRes0) + ' q0; naive midpoint estimate ' + fmt(p7.maxResMid) + ' q0 (O(bin) offset)');
  caseRow('P7', 'L1', h, r);
}

// ---------- P8: L1, upward jump ratio 3 is ambiguous ----------
// Two histories: A has a refill at s=5 that multiplies V by 3; B has no refill but a speed jump.
// Both start at the same reserve, so after s=5 the reserve difference stays equal to the refill.
let p8;
{
  const sp = 5, L = 9;
  const V0A = 0.2 * C;
  const Vsp = V0A * Math.exp(-sp / 60);
  const delta = 2 * Vsp; // ratio r = 3 at the pause
  const VApre = (s) => V0A * Math.exp(-s / 60);
  const VApost = (s) => (3 * Vsp) * Math.exp(-(s - sp) / 60);
  const intD = (s) => s <= sp ? V0A - VApre(s) : (V0A - Vsp) + (3 * Vsp - VApost(s));
  const VB = (s) => V0A - intD(s);
  const vBpre = (s) => qInv(C * (Q0 * VApre(s) / C) / VB(s));
  const vBpost = (s) => qInv(C * (Q0 * VApost(s) / C) / VB(s));
  const hA = { K: K1, tau: TAU_INF, M0: V0A, V0: V0A,
    segments: [{ type: 'write', length: sp, v: 5 }, { type: 'pause', T: 0, refill: delta }, { type: 'write', length: L - sp, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const hB = { K: K1, tau: TAU_INF, M0: V0A, V0: V0A,
    segments: [{ type: 'write', length: sp, v: vBpre }, { type: 'write', length: L - sp, v: vBpost }] };
  const rB = runHistory(hB, { binSize: BIN, rk4: true, substeps: 8 });
  const d = maxAbsDiff(rA.bins, rB.bins) / Q0;
  let vmin = Infinity, vmax = -Infinity;
  for (let i = 0; i < L / BIN; i++) {
    const s = (i + 0.5) * BIN;
    const v = s < sp ? vBpre(s) : vBpost(s);
    vmin = Math.min(vmin, v); vmax = Math.max(vmax, v);
  }
  p8 = { d, vmin, vmax, ratio: 3, delta_over_C: delta / C };
  pred('P8', d <= 1e-9 && vmin >= 1 && vmax <= 10,
    'L1 jump r=3 hidden by speed: max diff ' + fmt(d) + ' q0; v_B in [' + fmt(vmin) + ', ' + fmt(vmax) + '] mm/s; mass residual ' + fmt((rA.massResidual + rB.massResidual) / C) + ' C');
  caseRow('P8-A', 'L1', hA, rA);
  caseRow('P8-B', 'L1', hB, rB, { vmin, vmax });
}

// ---------- P9: jump ratio 8 exceeds the speed-only bound ----------
let p9;
{
  const ratio = 8;
  const maxRatio = q(1) / q(10);
  const vNeeded = qInv(ratio * q(10)); // most favourable: pen at max speed before the jump
  p9 = { ratio, maxRatio, vNeeded };
  pred('P9', ratio > maxRatio,
    'jump r=' + ratio + ' vs max speed-only ratio q(1)/q(10) = ' + fmt(maxRatio) + '; required v at best case = ' + fmt(vNeeded) + ' mm/s < 1, infeasible -> V must jump (ink input)');
}

// ---------- P10: L1 recovery vs refill ----------
let p10;
{
  const tau = 1;
  const hA = { K: K1, tau, M0: C, V0: 0.5 * C,
    segments: [{ type: 'write', length: 10, v: 5 }, { type: 'pause', T: Math.LN2 }, { type: 'write', length: 10, v: 5 }] };
  const hB = { K: K1, tau, M0: C, V0: 0.5 * C,
    segments: [{ type: 'write', length: 10, v: 5 }, { type: 'pause', T: 0, refill: 0.25 * C }, { type: 'write', length: 10, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const rB = runHistory(hB, { binSize: BIN });
  const d = maxAbsDiff(rA.bins, rB.bins) / Q0;
  p10 = { d, MA: rA.M_end / C, MB: rB.M_end / C, VA: rA.V_end / C, VB: rB.V_end / C };
  pred('P10', d <= 1e-9 && Math.abs(p10.MA - p10.MB) > 0.1,
    'L1 recovery(lambda=0.5) vs refill: max diff ' + fmt(d) + ' q0; M_end ' + fmt(p10.MA) + 'C vs ' + fmt(p10.MB) + 'C; V_end ' + fmt(p10.VA) + 'C vs ' + fmt(p10.VB) + 'C');
  caseRow('P10-A', 'L1', hA, rA);
  caseRow('P10-B', 'L1', hB, rB);
}

// ---------- P11: L15 saturated refill invisible ----------
let p11;
{
  const hA = { K: K15, tau: TAU_INF, M0: 0.7 * C, V0: 0.7 * C,
    segments: [{ type: 'write', length: 20, v: 5 }] };
  const hB = { K: K15, tau: TAU_INF, M0: 0.5 * C, V0: 0.5 * C,
    segments: [{ type: 'write', length: 10, v: 5 }, { type: 'pause', T: 0, refill: 0.2 * C }, { type: 'write', length: 10, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const rB = runHistory(hB, { binSize: BIN });
  const d = maxAbsDiff(rA.bins, rB.bins) / Q0;
  p11 = { d, VA: rA.V_end / C, VB: rB.V_end / C, knee: 0.15 };
  pred('P11', d <= 1e-9 && rA.V_end >= K15 && rB.V_end >= K15,
    'L15 refill while saturated: max diff ' + fmt(d) + ' q0; V_end ' + fmt(p11.VA) + 'C / ' + fmt(p11.VB) + 'C (both >= knee 0.15C)');
  caseRow('P11-A', 'L15', hA, rA);
  caseRow('P11-B', 'L15', hB, rB);
}

// ---------- P12: third-stroke continuation ----------
let p12;
{
  const V_A = C * Math.exp(-1 / 3);
  const V_B = C * (2 * Math.exp(-1 / 3) - 1);
  const hA = { K: K1, tau: TAU_INF, M0: V_A, V0: V_A, segments: [{ type: 'write', length: 30, v: 5 }] };
  const hB = { K: K1, tau: TAU_INF, M0: V_B, V0: V_B, segments: [{ type: 'write', length: 30, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN, rk4: true, substeps: 8 });
  const rB = runHistory(hB, { binSize: BIN, rk4: true, substeps: 8 });
  const ratio = rB.totalDeposit / rA.totalDeposit;
  const ratioPred = 2 - Math.exp(1 / 3);
  p12 = { depA: rA.totalDeposit, depB: rB.totalDeposit, ratio, ratioPred };
  pred('P12', Math.abs(p12.depA - 0.136686) < 1e-5 && Math.abs(p12.depB - 0.082611) < 1e-5 && Math.abs(ratio - ratioPred) <= 1e-9,
    'third stroke: deposits ' + fmt(p12.depA) + ' / ' + fmt(p12.depB) + ' uL (parallel: 0.136686 / 0.082611); ratio ' + fmt(ratio) + ' vs 2-exp(1/3) = ' + fmt(ratioPred));
  caseRow('P12-A', 'L1', hA, rA);
  caseRow('P12-B', 'L1', hB, rB);
}

// ---------- controls and diagnostics (not pre-registered predictions) ----------
{
  // C1 (task-required control): identical reserve, different hidden total ink -> identical profile
  const hA = { K: K1, tau: TAU_INF, M0: 0.4 * C, V0: 0.4 * C, segments: [{ type: 'write', length: 10, v: 5 }] };
  const hB = { K: K1, tau: TAU_INF, M0: 0.9 * C, V0: 0.4 * C, segments: [{ type: 'write', length: 10, v: 5 }] };
  const rA = runHistory(hA, { binSize: BIN });
  const rB = runHistory(hB, { binSize: BIN });
  const d = maxAbsDiff(rA.bins, rB.bins);
  console.log((d === 0 ? 'PASS ' : 'FAIL ') + 'C1  identical reserve 0.4C, hidden M 0.4C vs 0.9C: max diff ' + d);
}

// ---------- P2 mass balance across all runs ----------
{
  const worst = cases.reduce((w, r) => Math.max(w, Math.abs(r.mass_residual_over_C)), 0);
  pred('P2', worst <= 1e-9, 'worst |mass residual| over ' + cases.length + ' runs: ' + fmt(worst) + ' C (threshold 1e-9 C)');
}

// ---------- write data ----------
fs.writeFileSync(path.join(outDir, 'results.json'), JSON.stringify({
  constants: { Q0, C60: C, q1: q(1), q10: q(10), ratio_q1_q10: q(1) / q(10) },
  predictions: results,
  numbers: { p3, p4, p5, p6, p7, p8, p9, p10, p11, p12 },
}, null, 2));
const keys = Object.keys(cases[0]);
fs.writeFileSync(path.join(outDir, 'cases.csv'),
  [keys.join(','), ...cases.map(r => keys.map(k => r[k] === undefined ? '' : r[k]).join(','))].join('\n') + '\n');

console.log('\n' + results.filter(r => !r.ok).length + ' failed of ' + results.length + ' predictions');
