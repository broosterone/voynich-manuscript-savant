'use strict';
// X1 refill visibility - core ink-flow model.
// Units: mm, s, uL (= mm^3). No third-party packages.

const H = 0.005;      // mm, effective h (paper estimate of the parallel project)
const PHI = 0.2;      // dimensionless
const GAMMA = 0.063;  // N/m
const MU = 0.0038;    // Pa s
const R = 0.05;      // mm, half the reported opening

// A = phi*gamma*h/mu, h in m, then m^2 -> mm^2
const A = PHI * GAMMA * (H * 1e-3) / MU * 1e6; // mm^2/s
const ACOEF = 0.16 * A;  // mm^2/s
const BCOEF = 5.55 * R;  // mm

function q(v) {
  if (!(v > 0)) throw new Error('speed must be positive: ' + v);
  return 2 * H * (ACOEF / v + BCOEF); // uL/mm
}
const Q0 = q(5);

function qInv(u) {
  const den = u / (2 * H) - BCOEF;
  if (!(den > 0)) return Infinity;
  return ACOEF / den;
}

function C_of(D) { return Q0 * D; }

// supply factor
function g(V, K) {
  if (V <= 0) return 0;
  if (K <= 0) return 1;
  return Math.min(1, V / K);
}

// Analytic step for constant speed over ds. Mutates state {M, V}; returns deposit.
function stepAnalytic(state, ds, v, K) {
  const qq = q(v);
  if (state.V <= 0) return 0;
  if (K <= 0) {
    const d = Math.min(qq * ds, state.V);
    state.V -= d;
    state.M -= d;
    return d;
  }
  const V0 = state.V;
  if (V0 >= K) {
    const sPlateau = (V0 - K) / qq;
    if (ds <= sPlateau) {
      const d = qq * ds;
      state.V -= d;
      state.M -= d;
      return d;
    }
    const V1 = K * Math.exp(-qq * (ds - sPlateau) / K);
    const d = (V0 - K) + (K - V1);
    state.V = V1;
    state.M -= d;
    return d;
  }
  const V1 = V0 * Math.exp(-qq * ds / K);
  const d = V0 - V1;
  state.V = V1;
  state.M -= d;
  return d;
}

function dVds(V, v, K) { return -q(v) * g(V, K); }

// Classical RK4 on dV/ds = -q(v(s)) g_K(V), substeps per bin.
// v is evaluated at the RK stage times s, s+h/2, s+h (non-autonomous RK4).
function stepRK4(state, s0, ds, vfun, K, substeps) {
  const n = substeps || 8;
  const hs = ds / n;
  let V = state.V;
  for (let i = 0; i < n; i++) {
    const s = s0 + i * hs;
    const k1 = dVds(V, vfun(s), K);
    const k2 = dVds(V + 0.5 * hs * k1, vfun(s + 0.5 * hs), K);
    const k3 = dVds(V + 0.5 * hs * k2, vfun(s + 0.5 * hs), K);
    const k4 = dVds(V + hs * k3, vfun(s + hs), K);
    V += hs / 6 * (k1 + 2 * k2 + 2 * k3 + k4);
    if (V < 0) V = 0;
  }
  const d = state.V - V;
  state.V = V;
  state.M -= d;
  return d;
}

// Run a history. h = {K, tau, M0, V0, segments:[{type:'write',length,v},{type:'pause',T,refill}]}
// opts = {binSize, rk4, substeps}
function runHistory(h, opts) {
  opts = opts || {};
  const binSize = opts.binSize || 0.1;
  const state = { M: h.M0, V: h.V0 };
  const bins = [];
  let s = 0, totalDeposit = 0, refillTotal = 0;
  const refillEvents = [];
  const pauseStates = [];
  for (const seg of h.segments) {
    if (seg.type === 'pause') {
      const T = seg.T || 0;
      const refill = seg.refill || 0;
      state.M += refill;
      state.V += refill;
      if (refill > 0) refillEvents.push({ s, amount: refill });
      refillTotal += refill;
      const lambda = (h.tau > 0 && T > 0) ? (1 - Math.exp(-T / h.tau)) : 0;
      state.V = state.V + lambda * (state.M - state.V);
      if (state.V > state.M) state.V = state.M;
      pauseStates.push({ s, lambda, M: state.M, V: state.V });
    } else {
      const n = Math.round(seg.length / binSize);
      const vfun = typeof seg.v === 'function' ? seg.v : (() => seg.v);
      for (let i = 0; i < n; i++) {
        const s0 = s + i * binSize;
        let d;
        if (opts.rk4) {
          d = stepRK4(state, s0, binSize, vfun, h.K, opts.substeps);
        } else {
          d = stepAnalytic(state, binSize, vfun(s0 + binSize / 2), h.K);
        }
        bins.push(d / binSize);
        totalDeposit += d;
      }
      s += seg.length;
    }
  }
  return {
    bins, totalDeposit, M_end: state.M, V_end: state.V,
    refillTotal, refillEvents,
    massResidual: h.M0 + refillTotal - totalDeposit - state.M,
    pauseStates,
  };
}

function maxAbsDiff(a, b) {
  if (a.length !== b.length) throw new Error('length mismatch ' + a.length + ' vs ' + b.length);
  let m = 0;
  for (let i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i] - b[i]));
  return m;
}

module.exports = {
  H, PHI, GAMMA, MU, R, A, ACOEF, BCOEF, Q0, q, qInv, C_of, g,
  stepAnalytic, stepRK4, runHistory, maxAbsDiff,
};
