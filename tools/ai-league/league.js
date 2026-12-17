#!/usr/bin/env node
// AI league (.claude/skills/ai-league): strategies play each other in theoretical games (sim.js);
// a challenger replaces the champion only when it beats it, and every past champion, with
// confidence. Commands:
//
//   node tools/ai-league/league.js duel A.json B.json [--games 400] [--turns 30] [--ages 1-12] [--seats 4] [--dump f.jsonl]
//       A against B. Each seed is played twice with the seats swapped (A B A B, then B A B A on the
//       same map and factions), so map and realm luck cancel. Prints A's win share with a 95% interval,
//       per period, and the loser profile: what the side that lost did differently.
//   node tools/ai-league/league.js gauntlet C.json [--games 400]
//       C against the champion and every strategy in strategies/hall/. Passes when C beats the
//       champion (interval above 50%) and doesn't lose clearly (interval under 45%) to any of the hall.
//   node tools/ai-league/league.js promote C.json
//       The champion goes to the hall; C becomes strategies/champion.json and the game's
//       Assets/Resources/Data/ai_strategy.json.
//   node tools/ai-league/league.js evolve [--pop 16] [--gens 8] [--games 160] [--from champion.json]
//       Automatic search: mutants of the champion play it; the best of each generation breeds the
//       next. Writes strategies/candidates/evo-<gen>.json for the gauntlet. Numbers only: new
//       behaviour is for Claude to write (SKILL.md).
//   node tools/ai-league/league.js replay A.json B.json --seed S --age N
//       One game turn by turn (groups/centers/ep/income/species/power per seat), to see how a loss came.
"use strict";
const fs = require("fs");
const path = require("path");
const S = require("./sim.js");

const DIR = __dirname;
const STRATS = path.join(DIR, "strategies");
const CHAMPION = path.join(STRATS, "champion.json");
const HALL = path.join(STRATS, "hall");
const CANDIDATES = path.join(STRATS, "candidates");
const GAME_FILE = path.join(DIR, "..", "..", "Assets/Resources/Data/ai_strategy.json");

// ---------- arguments ----------
const argv = process.argv.slice(2);
const cmd = argv[0];
const pos = argv.slice(1).filter((a, i, all) => !a.startsWith("--") && !(i > 0 && all[i - 1].startsWith("--")));
const opt = (k, d) => { const i = argv.indexOf("--" + k); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const num = (k, d) => +opt(k, d);
function ages() {
  const a = opt("ages", "1-12");
  if (a.includes("-")) { const [x, y] = a.split("-").map(Number); return Array.from({ length: y - x + 1 }, (_, i) => x + i); }
  return a.split(",").map(Number);
}
const load = f => { const s = JSON.parse(fs.readFileSync(f, "utf8")); s.name = s.name || path.basename(f, ".json"); return s; };
const save = (f, s) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(s, null, 2) + "\n"); };

// ---------- matches ----------
function seededFactions(seed, n) {
  const ids = S.FACTIONS.map(f => f.id);
  let x = seed * 2654435761 >>> 0;
  const r = () => ((x = (x * 1103515245 + 12345) >>> 0) / 4294967296);
  for (let k = ids.length - 1; k > 0; k--) { const j = Math.floor(r() * (k + 1)); [ids[k], ids[j]] = [ids[j], ids[k]]; }
  return ids.slice(0, n);
}

// Plays `games` paired games of A against B; returns the summary and every game's result
function duel(A, B, { games = 400, turns = 30, seats = 4, ageList = ages(), seed0 = 1, dump } = {}) {
  const results = [];
  const pairs = Math.max(1, Math.round(games / 2));
  for (let k = 0; k < pairs; k++) {
    const seed = seed0 + k * 7919, age = ageList[k % ageList.length];
    const factions = seededFactions(seed, seats);
    for (const flip of [0, 1]) {
      const lineup = factions.map((f, i) => ({ faction: f, label: (i + flip) % 2 === 0 ? "A" : "B", strategy: (i + flip) % 2 === 0 ? A : B }));
      const res = S.playGame({ seed, age, turns, seats: lineup });
      res.pair = k;
      results.push(res);
      if (dump) fs.appendFileSync(dump, JSON.stringify(res) + "\n");
    }
  }
  return { summary: summarize(results, A, B), results };
}

function interval(wins, n) { // Wilson 95%
  if (n === 0) return [0, 1];
  const z = 1.96, p = wins / n, d = 1 + z * z / n, c = p + z * z / (2 * n), m = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n));
  return [(c - m) / d, (c + m) / d];
}

const STAT_KEYS = ["evolve", "attackWild", "attackPlayer", "raid", "found", "reproduce", "move", "idle", "killWild", "killPlayer",
  "lostToWild", "lostToPlayer", "diedAttacking", "attrition", "epEarned", "epSpent", "centersLost", "centersTaken", "upkeep", "diedOut"];

function summarize(results, A, B) {
  let winsA = 0, decided = 0, shareA = 0;
  const byAge = new Map();
  const prof = { A: newProf(), B: newProf(), win: newProf(), lose: newProf() };
  for (const r of results) {
    const w = r.seats[r.winner].label;
    decided++; if (w === "A") winsA++;
    const tot = r.seats.reduce((t, s) => t + s.score, 0) || 1;
    shareA += r.seats.filter(s => s.label === "A").reduce((t, s) => t + s.score, 0) / tot;
    const a = byAge.get(r.ageName) || { n: 0, a: 0 }; a.n++; if (w === "A") a.a++; byAge.set(r.ageName, a);
    for (const s of r.seats) {
      addProf(prof[s.label], s);
      addProf(prof[s.label === w ? "win" : "lose"], s);
    }
  }
  const [lo, hi] = interval(winsA, decided);
  return {
    A: A.name, B: B.name, games: decided, winA: winsA / decided, lo, hi, scoreShareA: shareA / decided,
    byAge: Object.fromEntries([...byAge].map(([k, v]) => [k, +(v.a / v.n).toFixed(2)])),
    profile: Object.fromEntries(Object.entries(prof).map(([k, p]) => [k, finishProf(p)])),
  };
}
function newProf() { return { n: 0, eliminated: 0, groups: 0, centers: 0, ep: 0, species: 0, power: 0, stats: Object.fromEntries(STAT_KEYS.map(k => [k, 0])) }; }
function addProf(p, s) {
  p.n++; if (s.end.groups === 0) p.eliminated++;
  for (const k of ["groups", "centers", "ep", "species", "power"]) p[k] += s.end[k];
  for (const k of STAT_KEYS) p.stats[k] += s.stats[k] || 0;
}
function finishProf(p) {
  const n = Math.max(1, p.n), out = { seats: p.n, eliminated: +(p.eliminated / n).toFixed(3) };
  for (const k of ["groups", "centers", "ep", "species", "power"]) out[k] = +(p[k] / n).toFixed(1);
  for (const k of STAT_KEYS) out[k] = +(p.stats[k] / n).toFixed(2);
  return out;
}

function printDuel(s) {
  const pct = x => (100 * x).toFixed(1) + "%";
  console.log(`${s.A} (A) vs ${s.B} (B): ${s.games} games, A wins ${pct(s.winA)} [${pct(s.lo)}–${pct(s.hi)}], A's score share ${pct(s.scoreShareA)}`);
  console.log("by period (A's win share): " + Object.entries(s.byAge).map(([k, v]) => `${k} ${Math.round(v * 100)}`).join(", "));
  const keys = Object.keys(s.profile.A);
  const rows = [["", "A", "B", "winners", "losers"], ...keys.map(k => [k, s.profile.A[k], s.profile.B[k], s.profile.win[k], s.profile.lose[k]])];
  console.log("per seat, per game:");
  for (const r of rows) console.log("  " + r.map((c, i) => String(c).padStart(i ? 9 : 14)).join(""));
}

// ---------- commands ----------
function cmdDuel() {
  const A = load(pos[0]), B = load(pos[1]);
  const dump = opt("dump");
  if (dump && fs.existsSync(dump)) fs.unlinkSync(dump);
  const { summary } = duel(A, B, { games: num("games", 400), turns: num("turns", 30), seats: num("seats", 4), seed0: num("seed", 1), dump });
  printDuel(summary);
  if (opt("json")) save(opt("json"), summary);
}

function hall() { return fs.existsSync(HALL) ? fs.readdirSync(HALL).filter(f => f.endsWith(".json")).sort().map(f => load(path.join(HALL, f))) : []; }

function cmdGauntlet() {
  const C = load(pos[0]), games = num("games", 400), seed0 = num("seed", 100001);
  const champ = load(CHAMPION);
  const main = duel(C, champ, { games, seed0 }).summary;
  printDuel(main);
  let ok = main.lo > 0.5;
  for (const h of hall()) {
    const s = duel(C, h, { games: Math.round(games / 2), seed0: seed0 + 17 }).summary;
    const bad = s.hi < 0.45;
    console.log(`vs hall ${h.name}: ${(100 * s.winA).toFixed(1)}% [${(100 * s.lo).toFixed(1)}–${(100 * s.hi).toFixed(1)}]${bad ? "  ← loses clearly" : ""}`);
    if (bad) ok = false;
  }
  console.log(ok ? "PASS: may be promoted" : "FAIL: keep the champion");
  process.exitCode = ok ? 0 : 2;
}

function cmdPromote() {
  const C = load(pos[0]);
  const champ = load(CHAMPION);
  save(path.join(HALL, `${champ.name}.json`), champ);
  save(CHAMPION, C);
  // the game reads the same fields (Players/AiStrategy.cs); unknown ones are ignored there
  save(GAME_FILE, C);
  console.log(`${C.name} is the champion; ${champ.name} went to the hall. Wrote ${path.relative(process.cwd(), GAME_FILE)}.`);
}

// ---------- automatic search ----------
const FLOATS = {
  evolveBase: [0, 1], evolveByMood: [0, 1], strengthAttack: [0, 3], strengthDefense: [0, 3], strengthHp: [0, 2], strengthMoves: [0, 5],
  raidBase: [0, 1], raidByAggression: [0, 1], foundBase: [0, 1], foundByExpansion: [0, 1], foundLandforms: [0.5, 8],
  reproduceBase: [0, 1], reproduceByExpansion: [0, 1], gainPredation: [0, 3], gainKill: [0, 3], riskBase: [0, 2], maxRisk: [0.2, 1],
  attackThreshold: [0, 1], keenWildBase: [0, 1.5], keenWildByAggression: [0, 1.5], keenAi: [0, 2], wanderScale: [0, 1],
  aggressionShift: [-0.5, 0.5], expansionShift: [-0.5, 0.5], evolutionShift: [-0.5, 0.5], cautionShift: [-0.5, 0.5],
  spendReserve: [-1, 40], foundReserve: [-1, 40],
};
const INTS = { foundSpareBase: [0, 8], foundSparePerCenter: [0, 5], foundMinLandforms: [0, 6] };
const FLAGS = ["evolveNeedsFood"];

function mutate(base, r, strength = 0.25) {
  const s = JSON.parse(JSON.stringify(S.withDefaults(base)));
  const keys = Object.keys(FLOATS);
  const n = 1 + Math.floor(r() * 3);
  for (let k = 0; k < n; k++) {
    const key = keys[Math.floor(r() * keys.length)], [lo, hi] = FLOATS[key];
    const g = (r() + r() + r() - 1.5) * 2 * strength * (hi - lo);
    s[key] = +Math.min(hi, Math.max(lo, s[key] + g)).toFixed(3);
  }
  if (r() < 0.1) { const f = FLAGS[Math.floor(r() * FLAGS.length)]; s[f] = !s[f]; }
  if (r() < 0.3) { const ks = Object.keys(INTS), key = ks[Math.floor(r() * ks.length)], [lo, hi] = INTS[key]; s[key] = Math.min(hi, Math.max(lo, s[key] + (r() < 0.5 ? -1 : 1))); }
  if (r() < 0.15) { const o = s.order, i = Math.floor(r() * o.length), j = Math.floor(r() * o.length); [o[i], o[j]] = [o[j], o[i]]; }
  return s;
}

function cmdEvolve() {
  let base = load(opt("from", CHAMPION));
  const champ = load(CHAMPION);
  const pop = num("pop", 16), gens = num("gens", 8), games = num("games", 160);
  let x = num("seed", 4242) >>> 0;
  const r = () => ((x = (x * 1103515245 + 12345) >>> 0) / 4294967296);
  fs.mkdirSync(CANDIDATES, { recursive: true });
  for (let gen = 1; gen <= gens; gen++) {
    const kids = Array.from({ length: pop }, (_, i) => Object.assign(mutate(base, r), { name: `evo-g${gen}-${i}` }));
    kids.push(Object.assign(JSON.parse(JSON.stringify(base)), { name: `evo-g${gen}-parent` }));
    const scored = kids.map(k => {
      const s = duel(k, champ, { games, seed0: 1 + gen * 100003 }).summary;
      return { k, s, fit: s.winA + 0.5 * (s.scoreShareA - 0.5) };
    }).sort((a, b) => b.fit - a.fit);
    const top = scored[0];
    console.log(`gen ${gen}: best ${top.k.name} wins ${(100 * top.s.winA).toFixed(1)}% [${(100 * top.s.lo).toFixed(1)}–${(100 * top.s.hi).toFixed(1)}] vs ${champ.name}` +
      `; changed: ${diff(champ, top.k).join(", ") || "nothing"}`);
    base = top.k;
    save(path.join(CANDIDATES, `evo-${gen}.json`), Object.assign({}, top.k, { name: `evo-${gen}` }));
  }
  console.log(`last candidate: ${path.relative(process.cwd(), path.join(CANDIDATES, `evo-${gens}.json`))} — run the gauntlet on it with fresh seeds before promoting`);
}

function diff(a, b) {
  const A = S.withDefaults(a), B = S.withDefaults(b), out = [];
  for (const k of Object.keys(B)) if (k !== "name" && JSON.stringify(A[k]) !== JSON.stringify(B[k])) out.push(`${k} ${JSON.stringify(A[k])}→${JSON.stringify(B[k])}`);
  return out;
}

function cmdReplay() {
  const A = load(pos[0]), B = load(pos[1]);
  const seed = num("seed", 1), age = num("age", 4), seats = num("seats", 4), flip = num("flip", 0);
  const factions = seededFactions(seed, seats);
  const lineup = factions.map((f, i) => ({ faction: f, label: (i + flip) % 2 === 0 ? "A" : "B", strategy: (i + flip) % 2 === 0 ? A : B }));
  const res = S.playGame({ seed, age, turns: num("turns", 30), seats: lineup, log: true });
  console.log(`${res.ageName}, seed ${seed}: winner seat ${res.winner} (${res.winnerLabel})`);
  for (const s of res.seats) {
    console.log(`seat ${s.seat} ${s.label} ${s.faction} score ${s.score} rank ${s.rank}  ${JSON.stringify(s.stats)}`);
    console.log("  turn: groups/centers/ep/income/species/power");
    console.log("  " + s.rows.map(r => `${r[0]}:${r[1]}/${r[2]}/${r[3]}/${r[4]}/${r[5]}/${r[6]}`).join("  "));
  }
}

const cmds = { duel: cmdDuel, gauntlet: cmdGauntlet, promote: cmdPromote, evolve: cmdEvolve, replay: cmdReplay };
if (!cmds[cmd]) { console.log(fs.readFileSync(__filename, "utf8").split("\n").filter(l => l.startsWith("//")).map(l => l.slice(3)).join("\n")); process.exit(1); }
cmds[cmd]();

module.exports = { duel, mutate };
