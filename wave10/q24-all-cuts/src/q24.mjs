#!/usr/bin/env node
// Q24 all cuts at f56r -- exhaustive compatibility of all cuts under several
// sign-counting rules. Workstream Q24, wave 10, Voynich assault, 2026-12-16.
// Self-contained: node >= 18, no dependencies. See PRE-REGISTRATION.md.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const DATA = path.join(ROOT, 'data');

// ---------------------------------------------------------------- utilities
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function shuffleInPlace(arr, rng) {
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}
function csvEscape(s) { return String(s).replaceAll(',', ';'); }

// ---------------------------------------------------------------- IVTFF
// A word is clean when no uncertainty markup remains after keeping the first
// alternative of [x:y] and removing <%> / <$>.
function cleanWord(raw) {
  let w = raw.replaceAll('<%>', '').replaceAll('<$>', '');
  w = w.replace(/\[([^\]:]*):([^\]]*)\]/g, '$1');
  if (/[<>@?*,!]/.test(w)) return { w, clean: false };
  return { w, clean: true };
}
function parseIvtff(file) {
  const lines = [];
  for (const rawLine of fs.readFileSync(file, 'utf8').split('\n')) {
    const line = rawLine.replace(/\r$/, '');
    if (!line.trim() || line.startsWith('#')) continue;
    const m = line.match(/^<([^>]+)>\s+(.*)$/);
    if (!m) continue;
    const loc = m[1];
    if (!loc.includes('.')) continue; // page header
    const [locPart, role = ''] = loc.split(',');
    const [page, numStr] = locPart.split('.');
    const words = [];
    for (const raw of m[2].split('.')) {
      const cw = cleanWord(raw);
      if (cw.w !== '') words.push(cw);
    }
    // A paragraph starts at a locator role starting with @P or at a <%> mark.
    const para = role.startsWith('@P') || m[2].includes('<%>');
    lines.push({ page, num: Number(numStr), para, words });
  }
  return lines;
}

// ---------------------------------------------------------------- cuts
// Mechanical split of S139: before the first non-initial a e i y, else before
// the last character; a singleton serves in both roles.
function fixedCut(w) {
  if (w.length === 1) return [w, w];
  for (let i = 1; i < w.length; i++) if ('aeiy'.includes(w[i])) return [w.slice(0, i), w.slice(i)];
  return [w.slice(0, w.length - 1), w.slice(-1)];
}
function cutsOf(w, strict = false) {
  if (w.length === 1) return [[w, w]];
  if (strict) return [fixedCut(w)];
  const out = [];
  for (let i = 1; i < w.length; i++) out.push([w.slice(0, i), w.slice(i)]);
  return out;
}
// dir R: top = prefix(right) + suffix(left)   (the S139 gesture)
// dir L: top = prefix(left)  + suffix(right)  (opposite control)
function reconstruct(p, q, dir) { return dir === 'R' ? q[0] + p[1] : p[0] + q[1]; }

function joinPairs(left, right, top, dir, strict = false) {
  const res = [];
  for (const p of cutsOf(left, strict)) for (const q of cutsOf(right, strict)) {
    if (reconstruct(p, q, dir) === top) res.push({ p, q });
  }
  return res;
}

// R1: one cut per lower word, shared by both adjacent joins (S139 convention).
function r1Solutions(u, b, dir, strict = false) {
  const opts = b.map((w) => cutsOf(w, strict));
  const sols = [];
  for (const c0 of opts[0]) for (const c1 of opts[1]) for (const c2 of opts[2]) for (const c3 of opts[3]) {
    const cs = [c0, c1, c2, c3];
    let ok = true;
    for (let i = 0; i < 3 && ok; i++) ok = reconstruct(cs[i], cs[i + 1], dir) === u[i];
    if (ok) sols.push(cs);
  }
  return sols;
}
// Independent DP implementation of R1, used only for the implementation audit.
function r1Dp(u, b, dir, strict = false) {
  let states = cutsOf(b[0], strict).map((c) => ({ cut: c, tuple: [c] }));
  for (let i = 1; i < 4; i++) {
    const next = [];
    for (const st of states) for (const c of cutsOf(b[i], strict)) {
      if (reconstruct(st.cut, c, dir) === u[i - 1]) next.push({ cut: c, tuple: [...st.tuple, c] });
    }
    states = next;
  }
  return states.map((s) => s.tuple);
}

// R2 family: independent cuts per join; per word, the largest prefix and the
// largest suffix used must not overlap (each sign at most once).
function r2Solutions(u, b, dir, { strict = false, exact = false, centered = false, singletonS139 = false } = {}) {
  const J = [0, 1, 2].map((i) => joinPairs(b[i], b[i + 1], u[i], dir, strict));
  if (J.some((l) => l.length === 0)) return [];
  const sols = [];
  for (const j0 of J[0]) for (const j1 of J[1]) for (const j2 of J[2]) {
    const js = [j0, j1, j2];
    const uses = b.map(() => ({ pre: 0, suf: 0 }));
    for (let i = 0; i < 3; i++) {
      const { p, q } = js[i];
      if (dir === 'R') {
        uses[i].suf = Math.max(uses[i].suf, p[1].length);
        uses[i + 1].pre = Math.max(uses[i + 1].pre, q[0].length);
      } else {
        uses[i].pre = Math.max(uses[i].pre, p[0].length);
        uses[i + 1].suf = Math.max(uses[i + 1].suf, q[1].length);
      }
    }
    let ok = true;
    let slack = 0;
    for (let i = 0; i < 4; i++) {
      const used = uses[i].pre + uses[i].suf;
      const over = used - b[i].length;
      if (over > 0 && !(singletonS139 && b[i].length === 1 && uses[i].pre === 1 && uses[i].suf === 1)) {
        ok = false; break;
      }
      slack += Math.max(0, b[i].length - used);
    }
    if (!ok) continue;
    if (exact && (uses[1].pre + uses[1].suf !== b[1].length || uses[2].pre + uses[2].suf !== b[2].length)) continue;
    if (centered) {
      let cok = true;
      for (let i = 0; i < 3 && cok; i++) {
        const { p, q } = js[i];
        cok = dir === 'R' ? q[0].length === p[1].length : p[0].length === q[1].length;
      }
      if (!cok) continue;
    }
    sols.push({ joins: js, uses, slack });
  }
  return sols;
}

function evaluate(u, b, dir, strict = false) {
  return {
    R1: r1Solutions(u, b, dir, strict),
    R2: r2Solutions(u, b, dir, { strict }),
    R2e: r2Solutions(u, b, dir, { strict, exact: true }),
    R4: r2Solutions(u, b, dir, { strict, centered: true }),
    R2s: r2Solutions(u, b, dir, { strict, singletonS139: true }),
  };
}
function summarize(sols) {
  if (!sols.length) return { n: 0 };
  const minslack = Math.min(...sols.map((s) => s.slack ?? 0));
  return { n: sols.length, minslack };
}
function witnessR1(cs) { return cs.map((c) => c[0] + '|' + c[1]).join(' '); }
function witnessR2(s) {
  return s.joins.map(({ p, q }) => p[0] + '|' + p[1] + ' + ' + q[0] + '|' + q[1]).join('  ;  ');
}

// ---------------------------------------------------------------- prefilter
// Necessary border conditions of the S139 scan (first/last sign of each join).
function prefilter(u, v, dir) {
  const a = (s) => s[0];
  const z = (s) => s[s.length - 1];
  if (dir === 'R') {
    return a(v[1]) === a(u[0]) && z(v[0]) === z(u[0]) &&
           a(v[2]) === a(u[1]) && z(v[1]) === z(u[1]) &&
           a(v[3]) === a(u[2]) && z(v[2]) === z(u[2]);
  }
  return a(v[0]) === a(u[0]) && z(v[1]) === z(u[0]) &&
         a(v[1]) === a(u[1]) && z(v[2]) === z(u[1]) &&
         a(v[2]) === a(u[2]) && z(v[3]) === z(u[2]);
}

// ---------------------------------------------------------------- page work
function loadPage(edition) {
  const lines = parseIvtff(path.join(DATA, 'f56r-' + edition + '.ivtff.txt'));
  // two paragraph runs, split at lines that start a paragraph
  const runs = [];
  let cur = [];
  for (const ln of lines) {
    if (ln.para && cur.length) { runs.push(cur); cur = []; }
    cur.push(ln);
  }
  if (cur.length) runs.push(cur);
  return { lines, runs };
}
function lineWords(ln) { return ln.words.map((x) => x.w); }
function lineClean(ln) { return ln.words.map((x) => x.clean); }

function scanPair(upper, lower, dir) {
  const hits = [];
  let tested = 0;
  for (let i = 0; i + 2 < upper.length; i++) {
    const u = upper.slice(i, i + 3);
    for (let j = 0; j + 3 < lower.length; j++) {
      const v = lower.slice(j, j + 4);
      if (!prefilter(u, v, dir)) continue;
      tested++;
      const ev = evaluate(u, v, dir, false);
      for (const [model, sols] of Object.entries(ev)) {
        if (sols.length) {
          hits.push({ dir, upperAt: i, lowerAt: j, upper: u.join(' '), lower: v.join(' '), model,
                      n: sols.length, minslack: summarize(sols).minslack,
                      witness: model === 'R1' ? witnessR1(sols[0]) : witnessR2(sols[0]) });
        }
      }
    }
  }
  return { tested, hits };
}

// ---------------------------------------------------------------- controls
function craft(five) {
  const a = five.map(fixedCut);
  const out = [];
  for (let i = 0; i + 1 < a.length; i++) out.push(a[i + 1][0] + a[i][1]);
  return out;
}
// Mirrored construction for the opposite assembly direction R.
function craftMirror(five) {
  const a = five.map(fixedCut);
  const out = [];
  for (let i = 0; i + 1 < a.length; i++) out.push(a[i][0] + a[i + 1][1]);
  return out;
}
function distinctPermutations(arr) {
  const out = [];
  const rec = (rest, acc) => {
    if (!rest.length) { out.push(acc); return; }
    const seen = new Set();
    for (let i = 0; i < rest.length; i++) {
      if (seen.has(rest[i])) continue;
      seen.add(rest[i]);
      rec([...rest.slice(0, i), ...rest.slice(i + 1)], [...acc, rest[i]]);
    }
  };
  rec(arr, []);
  return out;
}
function controls() {
  const rep = {};
  // 1. positive control from S139
  const five = ['kchedy', 'kary', 'okeey', 'qokar', 'shy'];
  const lower = craft(five);
  rep.craft = lower;
  if (lower.join(' ') !== 'kedy okary qokeey shar') throw new Error('craft mismatch');
  const u = five.slice(1, 4);
  // The S139 gesture is recoverable in direction L (amendment 1); R is the
  // opposite assembly direction used by the f56r diagnostic.
  const strictEval = evaluate(u, lower, 'L', true);
  const freeEval = evaluate(u, lower, 'L', false);
  const opposite = evaluate(u, lower, 'R', false);
  rep.positive = {
    upper: u.join(' '), lower: lower.join(' '), direction: 'L',
    R1strict: summarize(strictEval.R1), R1: summarize(freeEval.R1), R2: summarize(freeEval.R2),
    opposite_R: { R1: summarize(opposite.R1), R2: summarize(opposite.R2) },
    pass: strictEval.R1.length >= 1 && freeEval.R2.length >= 1,
  };
  // 2. implementation audit: R1 product vs DP on random short words
  const rng = mulberry32(20261216);
  const alphabet = ['a', 'b', 'ab', 'ba', 'bab', 'bb', 'aae', 'aa', 'eka', 'ak', 'ed', 'ya', 'dy', 'abdy'];
  let agree = 0;
  const N = 2000;
  for (let t = 0; t < N; t++) {
    const u3 = Array.from({ length: 3 }, () => alphabet[Math.floor(rng() * alphabet.length)]);
    const b4 = Array.from({ length: 4 }, () => alphabet[Math.floor(rng() * alphabet.length)]);
    for (const dir of ['R', 'L']) for (const strict of [false, true]) {
      const a = r1Solutions(u3, b4, dir, strict).length;
      const b = r1Dp(u3, b4, dir, strict).length;
      if (a !== b) throw new Error('R1 audit mismatch');
      agree++;
    }
  }
  rep.audit = { cases: N, comparisons: agree, pass: true };
  // 3. mirrored positive control for direction R (implementation check added
  //    during the analysis, not a pre-registered test)
  const lowerM = craftMirror(five);
  const strictM = evaluate(u, lowerM, 'R', true);
  const freeM = evaluate(u, lowerM, 'R', false);
  rep.mirror = {
    upper: u.join(' '), lower: lowerM.join(' '), direction: 'R',
    R1strict: summarize(strictM.R1), R2: summarize(freeM.R2),
    pass: strictM.R1.length >= 1 && freeM.R2.length >= 1,
  };
  return rep;
}

// ---------------------------------------------------------------- primary
function primary() {
  const edition = 'IT';
  const page = loadPage(edition);
  const l1 = page.lines.find((l) => l.num === 1);
  const l2 = page.lines.find((l) => l.num === 2);
  const w1 = lineWords(l1), w2 = lineWords(l2);
  const u = w1.slice(7, 10); // words 8-10, 1-based
  const b = w2.slice(3, 7);  // words 4-7, 1-based
  if (u.join(' ') !== 'chor chy chy' || b.join(' ') !== 'kor chy chykey choty') {
    throw new Error('primary window mismatch: got ' + u.join(' ') + ' / ' + b.join(' '));
  }
  const out = { edition, upper: u, lower: b, models: {}, strict: {} };
  for (const dir of ['R', 'L']) {
    const ev = evaluate(u, b, dir, false);
    const evs = evaluate(u, b, dir, true);
    out.models[dir] = {};
    out.strict[dir] = {};
    for (const m of Object.keys(ev)) {
      out.models[dir][m] = { ...summarize(ev[m]),
        witness: ev[m].length ? (m === 'R1' ? witnessR1(ev[m][0]) : witnessR2(ev[m][0])) : null };
      out.strict[dir][m] = summarize(evs[m]);
    }
  }
  // null: shuffle lower (upper fixed) and upper (lower fixed), 9999 permutations
  const rng = mulberry32(20261216);
  const N = 9999;
  const nullCounts = { lower: { R1: 0, R2: 0, R2e: 0, R4: 0 }, upper: { R1: 0, R2: 0, R2e: 0, R4: 0 } };
  for (let t = 0; t < N; t++) {
    const bp = shuffleInPlace(b.slice(), rng);
    const e1 = evaluate(u, bp, 'R', false);
    for (const m of ['R1', 'R2', 'R2e', 'R4']) if (e1[m].length) nullCounts.lower[m]++;
    const up = shuffleInPlace(u.slice(), rng);
    const e2 = evaluate(up, b, 'R', false);
    for (const m of ['R1', 'R2', 'R2e', 'R4']) if (e2[m].length) nullCounts.upper[m]++;
  }
  out.null = { permutations: N, seed: 20261216, rates: {} };
  for (const m of ['R1', 'R2', 'R2e', 'R4']) {
    out.null.rates[m] = {
      lower: { count: nullCounts.lower[m], p: (nullCounts.lower[m] + 1) / (N + 1) },
      upper: { count: nullCounts.upper[m], p: (nullCounts.upper[m] + 1) / (N + 1) },
    };
  }
  // exact permutation null (cross-check of the Monte Carlo rates)
  out.exactNull = { distinctLower: distinctPermutations(b).length, distinctUpper: distinctPermutations(u).length, rates: {} };
  for (const m of ['R1', 'R2', 'R2e', 'R4']) {
    const cl = distinctPermutations(b).filter((bp) => evaluate(u, bp, 'R', false)[m].length).length;
    const cu = distinctPermutations(u).filter((up) => evaluate(up, b, 'R', false)[m].length).length;
    out.exactNull.rates[m] = {
      lower: { count: cl, of: out.exactNull.distinctLower, rate: cl / out.exactNull.distinctLower },
      upper: { count: cu, of: out.exactNull.distinctUpper, rate: cu / out.exactNull.distinctUpper },
    };
  }
  return out;
}

// ---------------------------------------------------------------- scan
function scan(perms = 199, seed = 20261216) {
  const rows = [];
  const hits = [];
  for (const edition of ['IT', 'ZL']) {
    const page = loadPage(edition);
    for (const run of page.runs) {
      for (let li = 0; li + 1 < run.length; li++) {
        const A = run[li], B = run[li + 1];
        const wa = lineWords(A), wb = lineWords(B);
        const ca = lineClean(A), cb = lineClean(B);
        const pair = A.page + '.' + A.num + '-' + B.num;
        const row = { edition, pair };
        for (const dir of ['R', 'L']) {
          // observed: only all-clean windows
          const obsHits = [];
          let tested = 0, surv = 0;
          for (let i = 0; i + 2 < wa.length; i++) {
            if (![ca[i], ca[i + 1], ca[i + 2]].every(Boolean)) continue;
            for (let j = 0; j + 3 < wb.length; j++) {
              if (![cb[j], cb[j + 1], cb[j + 2], cb[j + 3]].every(Boolean)) continue;
              tested++;
              const u = wa.slice(i, i + 3), v = wb.slice(j, j + 4);
              if (!prefilter(u, v, dir)) continue;
              surv++;
              const ev = evaluate(u, v, dir, false);
              for (const [model, sols] of Object.entries(ev)) {
                if (sols.length) {
                  obsHits.push({ dir, upperAt: i, lowerAt: j, upper: u.join(' '), lower: v.join(' '), model,
                                 n: sols.length, minslack: summarize(sols).minslack,
                                 witness: model === 'R1' ? witnessR1(sols[0]) : witnessR2(sols[0]) });
                }
              }
            }
          }
          const obsR1 = new Set(obsHits.filter((h) => h.model === 'R1' && h.dir === dir).map((h) => h.upperAt + ':' + h.lowerAt)).size;
          const obsR2 = new Set(obsHits.filter((h) => h.model === 'R2' && h.dir === dir).map((h) => h.upperAt + ':' + h.lowerAt)).size;
          // null: shuffle clean words of both lines, same scan, R1 and R2 only
          const rng = mulberry32(seed);
          const nullR1 = [], nullR2 = [];
          for (let t = 0; t < perms; t++) {
            const pa = [];
            const poolA = [];
            for (let k = 0; k < wa.length; k++) if (ca[k]) poolA.push(wa[k]);
            shuffleInPlace(poolA, rng);
            let qa = 0;
            for (let k = 0; k < wa.length; k++) pa.push(ca[k] ? poolA[qa++] : wa[k]);
            const pb = [];
            const poolB = [];
            for (let k = 0; k < wb.length; k++) if (cb[k]) poolB.push(wb[k]);
            shuffleInPlace(poolB, rng);
            let qb = 0;
            for (let k = 0; k < wb.length; k++) pb.push(cb[k] ? poolB[qb++] : wb[k]);
            const h1 = new Set(), h2 = new Set();
            for (let i = 0; i + 2 < pa.length; i++) {
              if (![ca[i], ca[i + 1], ca[i + 2]].every(Boolean)) continue;
              for (let j = 0; j + 3 < pb.length; j++) {
                if (![cb[j], cb[j + 1], cb[j + 2], cb[j + 3]].every(Boolean)) continue;
                const u = pa.slice(i, i + 3), v = pb.slice(j, j + 4);
                if (!prefilter(u, v, dir)) continue;
                if (r1Solutions(u, v, dir, false).length) h1.add(i + ':' + j);
                if (r2Solutions(u, v, dir, {}).length) h2.add(i + ':' + j);
              }
            }
            nullR1.push(h1.size);
            nullR2.push(h2.size);
          }
          const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
          const pval = (obs, dist) => (dist.filter((x) => x >= obs).length + 1) / (dist.length + 1);
          row['tested_' + dir] = tested;
          row['surv_' + dir] = surv;
          row['R1_' + dir] = obsR1;
          row['R2_' + dir] = obsR2;
          row['R2e_' + dir] = new Set(obsHits.filter((h) => h.model === 'R2e' && h.dir === dir).map((h) => h.upperAt + ':' + h.lowerAt)).size;
          row['R4_' + dir] = new Set(obsHits.filter((h) => h.model === 'R4' && h.dir === dir).map((h) => h.upperAt + ':' + h.lowerAt)).size;
          row['R2s_' + dir] = new Set(obsHits.filter((h) => h.model === 'R2s' && h.dir === dir).map((h) => h.upperAt + ':' + h.lowerAt)).size;
          row['nullR1mean_' + dir] = mean(nullR1);
          row['nullR1max_' + dir] = Math.max(...nullR1);
          row['nullR2mean_' + dir] = mean(nullR2);
          row['nullR2max_' + dir] = Math.max(...nullR2);
          row['pR1_' + dir] = pval(obsR1, nullR1);
          row['pR2_' + dir] = pval(obsR2, nullR2);
          for (const h of obsHits) hits.push({ edition, pair, ...h });
        }
        rows.push(row);
      }
    }
  }
  return { rows, hits };
}

// ---------------------------------------------------------------- output
function writeCsv(file, rows) {
  if (!rows.length) { fs.writeFileSync(file, ''); return; }
  const cols = Object.keys(rows[0]);
  const lines = [cols.join(',')];
  for (const r of rows) lines.push(cols.map((c) => csvEscape(r[c] ?? '')).join(','));
  fs.writeFileSync(file, lines.join('\n') + '\n');
}

const cmd = process.argv[2] || 'all';
if (cmd === 'controls' || cmd === 'all') {
  const rep = controls();
  fs.writeFileSync(path.join(DATA, 'controls.json'), JSON.stringify(rep, null, 2) + '\n');
  console.log('controls', JSON.stringify(rep.positive), rep.audit.comparisons);
}
if (cmd === 'primary' || cmd === 'all') {
  const rep = primary();
  fs.writeFileSync(path.join(DATA, 'primary.json'), JSON.stringify(rep, null, 2) + '\n');
  console.log('primary done', JSON.stringify(rep.models.R.R2), JSON.stringify(rep.null.rates.R2));
}
if (cmd === 'scan' || cmd === 'all') {
  const { rows, hits } = scan(199, 20261216);
  writeCsv(path.join(DATA, 'scan.csv'), rows);
  writeCsv(path.join(DATA, 'scan_hits.csv'), hits);
  console.log('scan done', rows.length, 'pairs', hits.length, 'hits');
}
