// C1-C4: exact bound, exhaustive DP, one-refill windows, edge cases, sensitivity.
import { Q } from './rational.mjs';
import { nMin, nMinRobust, minRefillsDP, oneRefillPositions, expectedWindow } from './bound.mjs';

const results = { c1: {}, c2: {}, c3: [], c4: {}, control: {} };
const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);

// C1: exact rational bound against the exhaustive integer DP.
let pairs = 0, bad = 0;
for (let C = 1; C <= 60; C++) {
  for (let M = 0; M <= 4 * C + 2; M++) {
    pairs++;
    if (BigInt(minRefillsDP(C, M)) !== nMin(M, C)) bad++;
  }
}
results.c1 = { pairs, mismatches: bad, pass: bad === 0 };

// C2: single-refill window by brute force.
let cases = 0, bad2 = 0;
for (let C = 1; C <= 40; C++) {
  for (let M = 1; M <= 3 * C; M++) {
    cases++;
    if (!same(oneRefillPositions(C, M), expectedWindow(C, M))) bad2++;
  }
}
results.c2 = { cases, mismatches: bad2, pass: bad2 === 0, example: { M: 40, C: 30, window: oneRefillPositions(30, 40) } };

// C3: edge cases (formula value is the pre-registered expectation).
const edge = [];
const push = (M, C, note) => edge.push({ M: String(M), C: String(C), nMin: String(nMin(M, C)), note });
push(0, 30, 'no deposit');
push(30, 30, 'M = C: no refill imposed');
push(31, 30, 'M = C+1');
for (let n = 0; n <= 5; n++) {
  push((n + 1) * 30, 30, 'M = (n+1)C, n=' + n);
  push((n + 1) * 30 + 1, 30, 'M = (n+1)C+1, n=' + n);
}
push(7, 1, 'C = 1');
push(1, 1, 'C = 1, M = 1');
push(Q.frac(40, 3), 10, 'rational M = 40/3');
push(Q.frac(40, 3), Q.frac(10, 7), 'both rational');
push(4000000000000000000000001n, 1000000000000n, 'beyond float precision');
results.c3 = edge;

// C4: sensitivity, equal relative errors.
const sens = [0, 10, 14, 15, 20].map(e => Number(nMinRobust(Q.of(40), Q.of(30), BigInt(e), BigInt(e), 100n)));
let cross = null;
for (let i = 0; i <= 1000000; i++) {
  const e = i / 1000000;
  const n = nMinRobust(Q.of(40), Q.of(30), BigInt(i), BigInt(i), 1000000n);
  if (n === 0n) { cross = e; break; }
}
results.c4 = { sensitivities: sens, expected: [1, 1, 1, 0, 0], firstZeroAt: cross, oneSeventh: 1 / 7, pass: same(sens, [1, 1, 1, 0, 0]) && Math.abs(cross - 1 / 7) <= 1e-6 };

// Control: the same DP against the wrong formula ceil(M/C) must fail somewhere.
let controlBad = 0;
for (let C = 1; C <= 20; C++) for (let M = 0; M <= 3 * C; M++) {
  const wrong = M === 0 ? 0 : Number((BigInt(M) + BigInt(C) - 1n) / BigInt(C));
  if (minRefillsDP(C, M) !== wrong) controlBad++;
}
results.control = { mismatchesAgainstWrongFormula: controlBad, hasPower: controlBad > 0 };


// Extra control: with two additions, refills outside the single-refill window
// can suffice. Segments 8, 24, 8 each fit in C = 30, total 40.
const segs = [8, 24, 8];
results.multiRefill = {
  segments: segs, capacity: 30, total: segs.reduce((x, y) => x + y, 0),
  feasible: segs.every(s => s <= 30),
  note: 'refills after 8 and 32 units, outside [10,30]',
};
// Counts over the same ranges as the source DP: C = 1..30, M = 1..3C+2, windows C+1..2C.
results.sourceRanges = {
  pairs: Array.from({ length: 30 }, (_, i) => 3 * (i + 1) + 2).reduce((x, y) => x + y, 0),
  windows: Array.from({ length: 30 }, (_, i) => i + 1).reduce((x, y) => x + y, 0),
};

console.log(JSON.stringify(results, null, 2));
if (Object.values(results).some(x => x && x.pass === false)) process.exitCode = 1;
