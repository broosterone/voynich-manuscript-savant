// Extension (c): dipped pen that keeps a meniscus.
// Two reservoirs: an exterior meniscus m and an interior charge Cint.
// BORNE.md counts both in the capacity. This script checks why: with the
// interior alone, a refill is falsely forced for M in (Cint, Cint+m].
export class MeniscusPen {
  constructor(Cint, m, replenish = true) {
    this.Cint = Cint; this.m = m; this.replenish = replenish;
    this.outer = m; this.inner = Cint; this.D = 0; this.dips = 0;
  }
  capacity() { return this.outer + this.inner; }
  deposit(x) {
    let left = x;
    const o = Math.min(left, this.outer); this.outer -= o; left -= o;
    const i = Math.min(left, this.inner); this.inner -= i; left -= i;
    this.D += x - left;
    return x - left;
  }
  dip() {
    this.inner = this.Cint;
    if (this.replenish) this.outer = this.m;
    this.dips++;
  }
}

export function run() {
  const out = {};
  // 1. Without a refill the tool can deposit Cint + m, not Cint.
  out.noRefill = [];
  for (const Cint of [10, 20, 30]) for (const m of [0, 5, 10]) {
    const pen = new MeniscusPen(Cint, m);
    const maxDep = pen.deposit(Cint + m + 1);
    out.noRefill.push({ Cint, m, maxDeposit: maxDep, interiorOnly: Cint, falselyForced: maxDep > Cint });
  }

  // 2. One-refill window with the meniscus replenished at each dip.
  let cases = 0, mismatches = 0;
  for (const Cint of [10, 20, 30]) for (const m of [0, 5, 10]) {
    const Ctot = Cint + m;
    for (let M = 1; M <= 2 * Ctot; M++) {
      cases++;
      const feasible = [];
      for (let p = 0; p <= M; p += 0.5) {
        const pen = new MeniscusPen(Cint, m);
        if (pen.deposit(p) < p - 1e-9) continue;
        pen.dip();
        if (pen.deposit(M - p) < M - p - 1e-9) continue;
        feasible.push(p);
      }
      const lo = Math.max(0, M - Ctot), hi = Math.min(M, Ctot);
      const gotLo = Math.min(...feasible), gotHi = Math.max(...feasible);
      if (Math.abs(gotLo - lo) > 0.51 || Math.abs(gotHi - hi) > 0.51) mismatches++;
    }
  }
  out.windowGrid = { cases, mismatches };

  // 3. A case that distinguishes replenished from non-replenished meniscus.
  const probe = (replenish) => {
    for (let p = 0; p <= 75; p += 0.5) {
      const pen = new MeniscusPen(30, 10, replenish);
      if (pen.deposit(p) < p - 1e-9) continue;
      pen.dip();
      if (pen.deposit(75 - p) >= 75 - p - 1e-9) return { feasible: true, p };
    }
    return { feasible: false };
  };
  out.probe75 = { replenished: probe(true), notReplenished: probe(false) };

  // 4. Localization: meniscus front-loads the deposit, so the distance window moves.
  const m = 10, delta = 2, Cint = 30, Ctot = Cint + m, M = 45;
  const D = s => (s <= delta ? (m / delta) * s : m + (s - delta));
  const inv = t => (t <= m ? t * delta / m : delta + (t - m));
  const feasibleDist = [];
  for (let s = 0; s <= 60; s += 0.01) {
    const p = D(s);
    if (p <= Ctot + 1e-9 && M - p <= Ctot + 1e-9) feasibleDist.push(s);
  }
  out.localization = {
    M, Ctot,
    inkWindow: [Math.max(0, M - Ctot), Math.min(M, Ctot)],
    distanceWindow: [inv(Math.max(0, M - Ctot)), inv(Math.min(M, Ctot))],
    simulated: [Math.min(...feasibleDist), Math.max(...feasibleDist)],
    uniformAssumption: [Math.max(0, M - Ctot), Math.min(M, Ctot)],
  };
  return out;
}
