// Extension (a): variable speed.
// The bound M <= (n+1)C involves only the total deposit M, so it is invariant
// under any speed profile. What changes is the window in distance: the ink
// window [M-C, C] maps through the cumulative deposit D(s) = int q(v) ds.
// Demand law and constants: Kim et al. (2011) contact law as used by the
// source project (METHODS.md): q(v) = 2h(a/v + b), a = 0.16A, b = 5.55R,
// A = phi*gamma*h/mu in mm^2/s.
export const P = Object.freeze({ phi: 0.2, gamma: 0.063, h: 0.005, mu: 0.0038, R: 0.05 });
export const A = P.phi * P.gamma * (P.h / 1000) / P.mu * 1e6; // mm^2/s
export const a = 0.16 * A, b = 5.55 * P.R;
export const q = v => 2 * P.h * (a / v + b); // uL/mm
export const L = 20; // mm

function simpson(f, x0, x1, n = 2000) {
  if (n % 2) n++;
  const h = (x1 - x0) / n;
  let s = f(x0) + f(x1);
  for (let i = 1; i < n; i++) s += f(x0 + i * h) * (i % 2 ? 4 : 2);
  return s * h / 3;
}
export function cumulative(profile, s, n = 2000) {
  return s <= 0 ? 0 : simpson(x => q(profile(x)), 0, Math.min(s, L), n);
}
export function invert(profile, target) {
  let lo = 0, hi = L;
  for (let i = 0; i < 200; i++) {
    const mid = (lo + hi) / 2;
    if (cumulative(profile, mid) < target) lo = mid; else hi = mid;
  }
  return (lo + hi) / 2;
}
// Each profile has distance-average speed exactly 5 mm/s.
export const profiles = {
  constant: { v: s => 5, vBar: 5 },
  ramp: { v: s => 2 + 6 * s / L, vBar: 5 },
  piecewise: { v: s => (s < L / 2 ? 2 : 8), vBar: 5 },
  sinusoid: { v: s => 5 + 4 * Math.sin(2 * Math.PI * s / L), vBar: 5 },
};
export function run() {
  const out = { A, a, b, q0: q(5), profiles: {} };
  for (const [name, prof] of Object.entries(profiles)) {
    const v = prof.v, vBar = prof.vBar;
    const M = cumulative(v, L);
    const C = 0.75 * M; // keeps the 40:30 proportion of the source example
    const lo = invert(v, M - C), hi = invert(v, C);
    const Mbar = q(vBar) * L;
    const vMax = Math.max(...Array.from({ length: 1001 }, (_, i) => v(L * i / 1000)));
    // Feasibility of a single refill at s: both segments must fit in C.
    const feasible = s => cumulative(v, s) <= C + 1e-12 && M - cumulative(v, s) <= C + 1e-12;
    const grid = Array.from({ length: 2001 }, (_, i) => L * i / 2000);
    const feas = grid.filter(feasible);
    out.profiles[name] = {
      M, C, distanceWindow: [lo, hi],
      bruteForceWindow: [Math.min(...feas), Math.max(...feas)],
      vBar, Mbar, jensenGap: M - Mbar,
      vMax, MminAtVmax: q(vMax) * L,
      depositAtConstant5: q(5) * L,
    };
  }
  return out;
}
