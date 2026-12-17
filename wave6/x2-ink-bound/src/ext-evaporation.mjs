// Extension (b): evaporation, conserved mass instead of volume.
// State: volume V (0..C), pigment P, concentration c = P/V.
// Writing removes volume dp at concentration c, so pigment c*dp leaves.
// Evaporation removes volume only. A dip adds volume C-V of bottle ink at
// concentration c0, hence pigment c0*(C-V) <= c0*C.
// Invariants kept by the simulator:
//   V + D + E = V0 + sum(dV)          (volume bookkeeping)
//   P + Dp    = P0 + sum(c0*dV)       (pigment bookkeeping)
export class Pen {
  constructor(C, c0 = 1, P0 = null) {
    this.C = C; this.c0 = c0;
    this.V = C; this.P = P0 === null ? c0 * C : P0;
    this.D = 0; this.Dp = 0; this.E = 0; this.dips = 0; this.addedV = 0;
  }
  // deposit up to x volume; evaporation eps per volume deposited
  write(x, eps = 0) {
    if (this.V <= 0) return 0;
    const c = this.P / this.V;
    const dep = Math.min(x, this.V / (1 + eps)); // V - dep - eps*dep >= 0
    this.V -= dep; this.P -= c * dep; this.D += dep; this.Dp += c * dep;
    const ev = eps * dep;
    this.V -= ev; this.E += ev;
    if (this.V < 1e-12) this.V = 0;
    if (this.P < 1e-12) this.P = 0;
    return dep;
  }
  // evaporate a fixed volume without writing
  evaporate(dv) {
    dv = Math.min(dv, this.V);
    this.V -= dv; this.E += dv;
    return dv;
  }
  dip() {
    const dV = this.C - this.V;
    this.P += this.c0 * dV; this.V = this.C;
    this.dips++; this.addedV += dV;
    return dV;
  }
}

export function run() {
  const out = {};
  const C = 30, c0 = 1;

  // 1. No evaporation: one-refill window for M = 40 must be [10, 30].
  {
    const feas = [];
    for (let p = 0; p <= 40; p += 0.5) {
      const pen = new Pen(C);
      pen.write(p); pen.dip(); const got = pen.write(40 - p);
      if (pen.D >= 40 - 1e-9 && pen.V >= -1e-9) feas.push(p);
    }
    out.noEvaporationWindow = [Math.min(...feas), Math.max(...feas)];
  }

  // 2. Evaporation eps = 0.2 per volume deposited shrinks the window to [15, 25].
  {
    const eps = 0.2, feas = [];
    for (let p = 0; p <= 40; p += 0.5) {
      const pen = new Pen(C);
      const d1 = pen.write(p, eps);
      if (d1 < p - 1e-9) continue;
      pen.dip();
      const d2 = pen.write(40 - p, eps);
      if (d2 >= 40 - p - 1e-9) feas.push(p);
    }
    out.evaporationWindow = [Math.min(...feas), Math.max(...feas)];
    // Analytic: before the refill V = C - 1.2p >= 0 -> p <= 25;
    // after it, (40-p)(1+eps) <= C -> p >= 15.
  }

  // 3. A fully evaporated charge deposits exactly c0*C pigment with no refill.
  {
    const pen = new Pen(C);
    pen.evaporate(20);         // V = 10, P = 30, c = 3
    pen.write(10);            // deposits all 10 volume, all 30 pigment
    out.evaporatedCharge = { depositedVolume: pen.D, depositedPigment: pen.Dp, c0C: c0 * C };
  }

  // 4. Pre-concentration counterexample: two dips with evaporation between.
  {
    const pen = new Pen(C);
    pen.evaporate(20); pen.dip(); // P = 50, V = 30
    const P0 = pen.P;
    pen.write(30);              // deposits all 30 volume, carrying all 50 pigment
    out.preConcentrated = {
      P0, depositedPigment: pen.Dp, depositedVolume: pen.D, extraDips: pen.dips,
      charges: pen.dips + 1,
      naiveMassBound_n0: c0 * C, boundCountingAllCharges: (pen.dips + 1) * c0 * C,
      volumeBound_n0: C,
    };
  }

  // 5. Random trajectories: both invariants and both bounds.
  let seed = 12345;
  const rnd = () => (seed = (1103515245 * seed + 12345) % 2147483648) / 2147483648;
  let massViolations = 0, volumeViolations = 0, bookkeeping = 0, trials = 0;
  for (let t = 0; t < 10000; t++) {
    const pen = new Pen(C, c0);
    const target = 1 + Math.floor(rnd() * 3 * C);
    const nRef = Math.floor(rnd() * 3);
    const cuts = Array.from({ length: nRef }, () => rnd() * target).sort((x, y) => x - y);
    const eps = rnd() * 0.5;
    let done = 0;
    for (const cut of [...cuts, target]) {
      let left = cut - done;
      while (left > 1e-12) {
        const step = Math.min(left, 0.7);
        const got = pen.write(step, eps);
        left -= got;
        if (got <= 1e-12) { pen.dip(); }
      }
      if (cut < target) pen.dip();
      done = cut;
    }
    trials++;
    if (pen.Dp > (pen.dips + 1) * c0 * C + 1e-9) massViolations++;
    if (pen.D > (pen.dips + 1) * C + 1e-9) volumeViolations++;
    if (Math.abs((pen.V + pen.D + pen.E) - (C + pen.addedV)) > 1e-6) bookkeeping++;
    if (Math.abs((pen.P + pen.Dp) - (c0 * C + c0 * pen.addedV)) > 1e-6) bookkeeping++;
  }
  out.random = { trials, massViolations, volumeViolations, bookkeepingFailures: bookkeeping };
  return out;
}
