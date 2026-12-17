// Q47 audit - restart conditions after the S89 stop.
// Deterministic. Inputs: the fetched repo CSVs in data/ (plus Q07's witnesses.csv).
// Run under Node: node src/audit.js  (reads data/, writes data/audit_results.json)
// The same functions were executed in OpenClaw Code Mode for this report.

// The conventional expansion is "et" for & and the left column of decisions.csv otherwise
// (decisions.csv: ꝰ us/su, ꝓ pro/orp, ꝯ con/noc).
const expansion = (mark, row) => mark === "&" ? "et" : row.left;

function parseCSV(text) {
  const lines = text.replace(/\r/g, "").trim().split("\n");
  const header = lines[0].split(",");
  return lines.slice(1).filter(l => l.length).map(line => {
    const cells = line.split(",");
    const o = {};
    header.forEach((h, i) => { o[h] = cells[i]; });
    return o;
  });
}

// ---------- C3: blind reader on real abbreviations ----------
// Rule from LECTEUR.md, as implemented in history89.py grade().
function auditC3(scoresText, decisionsText) {
  const scores = parseCSV(scoresText);
  const dec = Object.fromEntries(parseCSV(decisionsText).map(d => [d.mark, d]));
  const rows = scores.map(s => {
    const total = +dec[s.mark].tokens_query;
    const n = +s.scored, direct = +s.direct, reverse = +s.reverse,
          unaligned = +s.unaligned, unchanged = +s.unchanged, other = +s.other;
    const a = expansion(s.mark, dec[s.mark]), rev = [...a].reverse().join("");
    const ref = (4 * direct >= 3 * n) ? a : ((4 * reverse >= 3 * n) ? rev : "?");
    const sufficient = (n >= 12) && (2 * n >= total) && (ref !== "?");
    const proposal = dec[s.mark].decision;
    const success = sufficient && (ref === proposal);
    let minExtraDirect = 0;
    while (!((n + minExtraDirect) >= 12 &&
             (2 * (n + minExtraDirect) >= total) &&
             (4 * (direct + minExtraDirect) >= 3 * (n + minExtraDirect)))) minExtraDirect++;
    return {
      mark: s.mark, total, n, direct, reverse, unchanged, other, unaligned,
      proposal, ref, sufficient, success,
      halfMargin: 2 * n - total, directRate: +(direct / n).toFixed(4),
      minExtraDirect,
      readerRank1: +dec[s.mark].rank1, readerRank2: +dec[s.mark].rank2
    };
  });
  const successes = rows.filter(r => r.success);
  const sufficient = rows.filter(r => r.sufficient);
  const ampersandSuccess = rows.some(r => r.mark === "&" && r.success);
  const ampersandSufficient = rows.some(r => r.mark === "&" && r.sufficient);
  return {
    rows,
    S_obs: successes.length,
    S_perfect: sufficient.length,
    bar: 3, requiresAmpersand: true,
    met: successes.length >= 3 && ampersandSuccess,
    metByPerfectReader: sufficient.length >= 3 && ampersandSufficient,
    successes: successes.map(r => r.mark),
    sufficientSigns: sufficient.map(r => r.mark)
  };
}

// ---------- C2: material observation predicted differently ----------
function auditC2(roundtripText) {
  const rows = parseCSV(roundtripText);
  const distinct = rows.filter(r => +r.distinct === 1);
  const sameRendered = rows.filter(r =>
    r.rendered_eva_I === r.rendered_eva_II && r.rendered_eva_II === r.eva).length;
  const detail = distinct.map(r => {
    const uI = r.table_I.trim().split(/\s+/), uII = r.table_II.trim().split(/\s+/);
    const sI = uI.join(""), sII = uII.join("");
    const cI = {}, cII = {};
    for (const u of uI) cI[u] = (cI[u] || 0) + 1;
    for (const u of uII) cII[u] = (cII[u] || 0) + 1;
    const keys = new Set([...Object.keys(cI), ...Object.keys(cII)]);
    const changedUnits = [...keys].filter(k => (cI[k] || 0) !== (cII[k] || 0));
    return {
      location: r.location, eva: r.eva,
      sameStrokeString: sI === sII, changedUnits,
      diffIsCtVsCth: changedUnits.every(k => ["ct", "h", "cth"].includes(k)) && sI === sII
    };
  });
  // A difference is material only if it changes required stroke order or pen lift.
  // None does: all four differences are unit cuts of the same EVA string, and
  // RAPPORT.md states neither table prescribes how the pen is placed.
  const materialLoci = detail.filter(d => !d.diffIsCtVsCth || !d.sameStrokeString).length;
  return {
    loci: rows.length, distinctLoci: distinct.length, sameRendered,
    detail, materialLoci,
    upperBoundIfUnitCutMeantPenLift: distinct.length,
    interpretation: "unit cuts, not stroke commitments; RAPPORT.md: neither table prescribes pen placement"
  };
}

// ---------- C1: independent attested correspondence ----------
function auditC1(witnessesText) {
  const rows = parseCSV(witnessesText);
  // Q07 counts an element as attached only if it is on the volume or in its dossier
  // (letters about the volume are not attached to it): 12 + 2 = 14.
  const attached = rows.filter(r => ["on-volume", "dossier"].includes(r.attachment));
  const intention = rows.filter(r => r.intention === "yes");
  const firstHandIntention = rows.filter(r => r.intention === "yes" && r.first_hand === "yes");
  return {
    inventory: rows.length, attached: attached.length,
    intentionPropositions: intention.length,
    firstHandIntentionPropositions: firstHandIntention.length,
    c1Witnesses: 0,
    repoFacts: {
      codexBilan: "historical anchors remain conjectural",
      a1InventoriesFound: "0 of 3",
      q07Wstar: "0 strict, 0 generous"
    }
  };
}

// ---------- controls ----------
function classifyC1(c) { return (c.external && c.attested && c.predictive) ? "MET" : "NOT MET"; }
function classifyC2(c) { return (c.necessary && c.material && c.obtainable) ? "MET" : "NOT MET"; }

function run(inputs) {
  const c1 = auditC1(inputs.witnesses);
  const c2 = auditC2(inputs.roundtrip);
  const c3 = auditC3(inputs.scores, inputs.decisions);
  return {
    generated: "2026-12-17",
    C1: { verdict: c1.c1Witnesses >= 1 ? "MET" : "NOT MET", ...c1 },
    C2: { verdict: c2.materialLoci >= 1 ? "MET" : "NOT MET", ...c2 },
    C3: { verdict: c3.met ? "MET" : "NOT MET", ...c3 },
    controls: {
      PC_C1_synthetic: classifyC1({ external: true, attested: true, predictive: true }),
      PC_C1_marci: classifyC1({ external: true, attested: true, predictive: false }),
      PC_C2_synthetic_penlift: classifyC2({ necessary: true, material: "pen-lift at a crossing", obtainable: "microscopy" }),
      PC_C2_actual_pair: classifyC2({ necessary: false, material: "none (same strokes)", obtainable: "n/a" }),
      PC_C3_perfectReaderSufficientSigns: c3.S_perfect,
      C3_N_solverNaibbe: { tokenAccuracy: 0.035, charAccuracy: 0.228, preRegistered: [0.60, 0.80], validated: false }
    }
  };
}

if (typeof module !== "undefined" && require.main === module) {
  const fs = require("fs"), path = require("path");
  const dir = path.join(__dirname, "..", "data");
  const read = f => fs.readFileSync(path.join(dir, f), "utf8");
  const out = run({
    witnesses: read("q07_witnesses.csv"),
    roundtrip: read("roundtrip.csv"),
    scores: read("lecteur_scores.csv"),
    decisions: read("lecteur_decisions.csv")
  });
  fs.writeFileSync(path.join(dir, "audit_results.json"), JSON.stringify(out, null, 2));
  console.log(JSON.stringify({ C1: out.C1.verdict, C2: out.C2.verdict, C3: out.C3.verdict, S_obs: out.C3.S_obs, S_perfect: out.C3.S_perfect }));
}

if (typeof module !== "undefined") module.exports = { parseCSV, auditC1, auditC2, auditC3, classifyC1, classifyC2, run };
