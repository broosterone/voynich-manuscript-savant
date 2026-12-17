// X2: independent re-derivation and verification of the ink bound.
// Conservation statement: with capacity C, deposit M and n net additions,
//   M <= (n+1) C   hence   n >= max(0, ceil(M/C) - 1).
// The proof is one line: total ink that can ever enter the tool is at most
// C (initial charge) + n C (additions, each net at most C), and deposit can
// never exceed what entered. Losses (evaporation, blotting) only remove ink
// from the left-over side, so they never invalidate the inequality.
import { Q } from './rational.mjs';

export function nMin(M, C) {
  M = Q.of(M); C = Q.of(C);
  if (C.sign() <= 0) throw new RangeError('Capacity must be positive');
  if (M.sign() < 0) throw new RangeError('Deposit must be nonnegative');
  if (M.isZero()) return 0n; // no ink, no addition needed
  const k = M.div(C).ceil() - 1n;
  return k < 0n ? 0n : k;
}
// Sensitivity: multiplicative uncertainty on M and C, u and v in units of d.
export function nMinRobust(m, c, u, v, d) {
  if (u < 0n || u > d || v < 0n || d <= 0n) throw new RangeError('Invalid uncertainty');
  return nMin(m.mul(new Q(d - u, d)), c.mul(new Q(d + v, d)));
}

// Exhaustive dynamic program over integer ink units.
// State r = remaining charge (0..C). One unit is deposited per step.
// Before a step the pen may be topped up to any level 1..C; this costs one
// addition only when the level strictly exceeds r. Initial charge is free.
export function minRefillsDP(C, M) {
  C = Number(C); M = Number(M);
  let cost = new Array(C + 1).fill(0);
  for (let step = 0; step < M; step++) {
    const next = new Array(C + 1).fill(Infinity);
    for (let r = 0; r <= C; r++) {
      if (!Number.isFinite(cost[r])) continue;
      for (let level = Math.max(1, r); level <= C; level++) {
        const c = cost[r] + (level > r ? 1 : 0);
        if (c < next[level - 1]) next[level - 1] = c;
      }
    }
    cost = next;
  }
  return Math.min(...cost);
}

// All deposit positions p (integers 0..M) at which exactly one addition can
// occur: initial charge init in [p, C], net addition extra in [1, C-(init-p)],
// and the second segment M-p must fit in (init-p)+extra.
export function oneRefillPositions(C, M) {
  const out = [];
  for (let p = 0; p <= M; p++) {
    let ok = false;
    for (let init = p; init <= C && !ok; init++) {
      for (let extra = 1; extra <= C - (init - p); extra++) {
        if (init - p + extra >= M - p) { ok = true; break; }
      }
    }
    if (ok) out.push(p);
  }
  return out;
}
export function expectedWindow(C, M) {
  const lo = Math.max(0, M - C), hi = Math.min(M, C);
  return Array.from({ length: Math.max(0, hi - lo + 1) }, (_, j) => lo + j);
}
