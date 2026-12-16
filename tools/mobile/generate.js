#!/usr/bin/env node
// Builds the mobile content pack: the species the levels use, 100 campaign levels, the endless pool,
// the sandbox roster and recorded test games. Every level is checked by a solver (it can be won,
// and par is its fewest turns), and the levels are picked to get harder along the campaign.
//
//   node tools/mobile/generate.js [--out tools/mobile/pack] [--seed 1] [--endless 240]
//   then: tools/mobile/sync.sh   (copies the pack and the portraits into both apps)
"use strict";
globalThis.window = globalThis;
const fs = require("fs");
const path = require("path");
const ROOT = path.join(__dirname, "..", "..");
require(path.join(ROOT, "tools/balance-sim/data.js"));
require(path.join(ROOT, "tools/balance-sim/engine.js"));
const N = globalThis.NH, D = globalThis.NH_DATA;
const { Game, CELLS, NB } = require("./engine.js");

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf("--" + k); return i >= 0 ? argv[i + 1] : d; };
const OUT = path.resolve(opt("out", path.join(__dirname, "pack")));
let seed = +opt("seed", 1) >>> 0;
const rnd = () => { seed = (seed + 0x6d2b79f5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const pick = a => a[Math.floor(rnd() * a.length)];
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---------- species ----------
const KINDS = ["SaltWater", "FreshWater", "Plain", "Wetland", "Rainforest", "Savanna", "Steppe", "Hill", "Desert", "Tundra", "Mountain"];
const RULE_ABILITIES = new Set(["shell_retreat", "spines", "roll_up", "venom", "ambush", "camouflage", "sprint", "swarm", "echolocation", "electroreception"]);
const speciesJson = JSON.parse(fs.readFileSync(path.join(ROOT, "Assets/Resources/Data/species.json"), "utf8"));
const enDesc = new Map((speciesJson.species || speciesJson).map(s => [s.id, s.description || ""]));
const portraits = new Set(fs.readdirSync(path.join(ROOT, "Assets/Resources/Portraits")).filter(f => f.endsWith(".jpg")).map(f => f.slice(0, -4)));
const animal = s => (s.kingdom === "Animalia" || s.kingdom === "Protista") && portraits.has(s.id) && s.habitats.some(h => KINDS.includes(h))
  && N.styleOf(s) !== "Fixed";
const ALL = D.species.filter(animal);
const byId = new Map(ALL.map(s => [s.id, s]));
function stats(s) {
  const r = N.raw(s);
  return { atk: r.attack, def: r.defense, hp: r.hp, mv: Math.max(1, Math.min(3, r.moves)) };
}
const abilities = s => N.abilitiesOf(s);
const eats = (a, b) => N.isPrey(a, b);
const parents = new Map(), children = new Map();
for (const [f, t] of D.links) {
  if (!byId.has(f) || !byId.has(t)) continue;
  (children.get(f) || children.set(f, []).get(f)).push(t);
  (parents.get(t) || parents.set(t, []).get(t)).push(f);
}
const alive = (s, age) => s.age <= age && s.lastAge >= age;
const poolOf = age => ALL.filter(s => alive(s, age));
const evolveCost = (f, t) => (byId.get(f).group === byId.get(t).group ? 6 : 12);

// ---------- maps ----------
function terrain(age, need) {
  // a few patches of the kinds the level's animals need, the rest of the period's ground
  const sea = age <= 3 ? 0.65 : 0.35;
  const seeds = [];
  for (const k of need) seeds.push({ c: rnd() * 5, r: rnd() * 6, k });
  while (seeds.length < 7) seeds.push({ c: rnd() * 5, r: rnd() * 6, k: rnd() < sea ? "SaltWater" : pick(["Plain", "Hill", "Wetland", "Rainforest", "Savanna", "Steppe", "Desert", "Mountain"]) });
  const out = [];
  for (let i = 0; i < CELLS; i++) {
    const c = i % 5 + (Math.floor(i / 5) % 2 ? 0.5 : 0), r = Math.floor(i / 5);
    let best = null, bd = 1e9;
    for (const s of seeds) { const d = (s.c - c) ** 2 + (s.r - r) ** 2 * 0.8; if (d < bd) { bd = d; best = s; } }
    out.push(best.k);
  }
  return out;
}
const fits = (s, k) => s.habitats.includes(k);
function region(t, s, from) { // cells s can walk to from `from`
  const seen = new Set([from]), q = [from];
  while (q.length) { const c = q.shift(); for (const n of NB[c]) if (!seen.has(n) && fits(s, t[n])) { seen.add(n); q.push(n); } }
  return seen;
}

// ---------- solver ----------
// Breadth-first over turns; inside a turn, the player's units act one after another (dedup by state).
// Returns the fewest turns to win (par) or 0 if none within the limit / the budget.
function solve(level, sp, limit, budget = 60000) {
  let layer = [new Game(level, sp)];
  let work = 0;
  for (let turn = 1; turn <= limit; turn++) {
    const ends = new Map();
    for (const g0 of layer) {
      let partial = new Map([[g0.key(), g0]]);
      const ids = g0.units.filter(u => u.side === 0).map(u => u.id);
      for (const id of ids) {
        const next = new Map();
        for (const g of partial.values()) {
          const u = g.unit(id);
          if (!u || u.acted) { next.set(g.key(), g); continue; }
          for (const a of g.actions(u)) {
            const h = g.clone(); h.act(id, a);
            if (h.result === "won") return { par: turn, work };
            next.set(h.key(), h);
            if (++work > budget) return { par: 0, work, cut: true };
          }
        }
        partial = next;
      }
      for (const g of partial.values()) {
        const h = g.clone(); h.endTurn();
        if (h.result === "won") return { par: turn, work };
        if (h.result !== "lost") ends.set(h.key(), h);
      }
    }
    layer = [...ends.values()];
    if (layer.length > 2500) layer = shuffleDet(layer).slice(0, 2500); // beam: par may then be an upper bound
    if (!layer.length) break;
  }
  return { par: 0, work };
}
function shuffleDet(a) { return a.sort((x, y) => (x.key() < y.key() ? -1 : 1)).filter((_, i) => i % Math.ceil(a.length / 2500) === 0); }

// how often a careless player wins: random legal actions, but no idle resting when something else is possible
function randomWins(level, sp, n = 120) {
  let wins = 0;
  for (let k = 0; k < n; k++) {
    const g = new Game(level, sp);
    while (!g.result) {
      for (const u of g.units.filter(x => x.side === 0)) {
        if (g.result || !g.unit(u.id)) continue;
        const acts = g.actions(g.unit(u.id));
        if (!acts.length) continue;
        const useful = acts.length > 1 ? acts.filter(a => a.k !== "rest") : acts;
        g.act(u.id, pick(useful));
      }
      g.endTurn();
    }
    if (g.result === "won") wins++;
  }
  return wins / n;
}

// ---------- level candidates ----------
const SP = {}; // pack species used so far
function addSpecies(s) {
  if (SP[s.id]) return;
  const st = stats(s);
  SP[s.id] = {
    id: s.id, name: { en: s.en, zh: s.zh }, sci: s.sci, group: { en: s.group, zh: s.groupZh || s.group }, age: s.age,
    size: Math.max(0.001, s.sizeCm), diet: s.diet, habitats: s.habitats.filter(h => KINDS.includes(h)),
    ...st, ab: abilities(s).filter(a => RULE_ABILITIES.has(a)), abText: abilities(s),
    desc: { en: enDesc.get(s.id) || "", zh: s.desc || "" },
  };
}
function speciesTable(ids) { const t = {}; for (const id of ids) { addSpecies(byId.get(id)); t[id] = SP[id]; } return t; }

function place(t, s, taken, near) {
  const cells = shuffle([...Array(CELLS).keys()]).filter(c => fits(s, t[c]) && !taken.has(c) && (near == null || near(c)));
  if (!cells.length) return -1;
  taken.add(cells[0]);
  return cells[0];
}
const dist = (a, b) => { // hex distance, odd-r
  const ax = a % 5 - (Math.floor(a / 5) - (Math.floor(a / 5) & 1)) / 2, az = Math.floor(a / 5);
  const bx = b % 5 - (Math.floor(b / 5) - (Math.floor(b / 5) & 1)) / 2, bz = Math.floor(b / 5);
  const dx = ax - bx, dz = az - bz; return Math.max(Math.abs(dx), Math.abs(dz), Math.abs(dx + dz));
};

function candidate(age, type, tier) {
  const pool = poolOf(age);
  const level = { age, ep: 0, income: 2, units: [], evolve: [], eats: [] };
  let player, wild = [];
  const goal = { type };
  if (type === "evolve") {
    const steps = tier >= 2 && rnd() < 0.5 ? 2 : 1;
    const starts = pool.filter(s => (children.get(s.id) || []).some(c => alive(byId.get(c), age) && (steps === 1 || (children.get(c) || []).some(cc => alive(byId.get(cc), age)))));
    if (!starts.length) return null;
    player = pick(starts);
    let cur = player.id, path = [];
    for (let k = 0; k < steps; k++) {
      const next = (children.get(cur) || []).filter(c => alive(byId.get(c), age) && (k === steps - 1 || (children.get(c) || []).some(cc => alive(byId.get(cc), age))));
      if (!next.length) return null;
      const n = pick(next); path.push([cur, n, evolveCost(cur, n)]); cur = n;
    }
    level.evolve = path;
    goal.species = cur;
    const total = path.reduce((t, l) => t + l[2], 0);
    level.ep = Math.max(0, total - 2 * (1 + Math.floor(rnd() * 3)) - tier);
    level.income = 2 + Math.floor(rnd() * 2);
    wild = shuffle(pool.filter(s => s.id !== player.id && (eats(s, player) || rnd() < 0.3))).slice(0, 1 + Math.min(2, tier));
  } else if (type === "eat") {
    const hunters = pool.filter(s => ["Carnivore", "Omnivore"].includes(s.diet) && pool.some(p => eats(s, p)));
    if (!hunters.length) return null;
    player = pick(hunters);
    const prey = pool.filter(p => eats(player, p) && p.id !== player.id);
    goal.count = Math.min(prey.length >= 1 ? 1 + Math.min(2, tier) : 1, 3);
    wild = shuffle([...prey]).slice(0, goal.count + (rnd() < 0.5 ? 1 : 0));
    const threat = pool.filter(s => eats(s, player));
    if (tier >= 1 && threat.length && rnd() < 0.6) wild.push(pick(threat));
  } else if (type === "clear") {
    player = pick(pool.filter(s => ["Carnivore", "Omnivore"].includes(s.diet)));
    if (!player) return null;
    const foes = pool.filter(s => s.id !== player.id && N.raw(s).hp <= N.raw(player).hp * (1 + 0.15 * tier) && Math.max(s.sizeCm, player.sizeCm) <= 10 * Math.min(s.sizeCm, player.sizeCm));
    if (!foes.length) return null;
    wild = shuffle([...foes]).slice(0, 1 + Math.min(2, tier));
    if (tier >= 2 && rnd() < 0.5) level.units.push({ s: player.id, side: 0, cell: -1 });
  } else if (type === "spread") {
    player = pick(pool.filter(s => !["Carnivore"].includes(s.diet)));
    goal.count = 3 + Math.min(2, tier);
    level.ep = 4 + Math.floor(rnd() * 6); level.income = 3 + Math.floor(rnd() * 3);
    const threat = pool.filter(s => eats(s, player));
    wild = threat.length && tier >= 1 ? [pick(threat)] : [];
  } else if (type === "reach") {
    player = pick(pool);
    const threat = pool.filter(s => eats(s, player) || (s.diet === "Carnivore" && Math.max(s.sizeCm, player.sizeCm) <= 10 * Math.min(s.sizeCm, player.sizeCm)));
    wild = shuffle([...threat]).slice(0, Math.min(3, tier + 1));
  } else if (type === "survive") {
    player = pick(pool);
    const threat = pool.filter(s => eats(s, player));
    if (!threat.length) return null;
    wild = shuffle([...threat]).slice(0, 1 + Math.min(2, tier));
    goal.turns = 4 + Math.min(3, tier);
  }
  if (!player) return null;
  // map: the kinds every animal needs
  const need = [...new Set([player, ...wild, ...(goal.species ? [byId.get(goal.species)] : [])].map(s => pick(s.habitats.filter(h => KINDS.includes(h)))))];
  const t = terrain(age, need);
  const taken = new Set();
  const pc = place(t, player, taken);
  if (pc < 0) return null;
  const home = region(t, player, pc);
  const units = [{ s: player.id, side: 0, cell: pc }];
  for (const u of level.units) { // a second player animal
    const c = place(t, player, taken, x => home.has(x));
    if (c < 0) return null;
    units.push({ s: u.s, side: 0, cell: c });
  }
  for (const w of wild) {
    const c = place(t, w, taken, x => dist(x, pc) >= 2);
    if (c < 0) return null;
    units.push({ s: w.id, side: 1, cell: c });
  }
  if (type === "reach") {
    const far = [...home].filter(c => dist(c, pc) >= 4 && !taken.has(c));
    if (!far.length) return null;
    goal.cell = pick(far);
  }
  if (type === "evolve" && !level.evolve.every(([, to]) => [...home].some(c => fits(byId.get(to), t[c])))) return null;
  level.terrain = t; level.units = units; level.goal = goal;
  const ids = [...new Set(units.map(u => u.s).concat(level.evolve.flatMap(([f, to]) => [f, to])))];
  level.eats = [];
  for (const a of ids) for (const b of ids) if (a !== b && eats(byId.get(a), byId.get(b))) level.eats.push([a, b]);
  level.species = ids;
  return level;
}

// ---------- the campaign ----------
const PLAN = [ // levels per period: 100
  [0, 6], [1, 9], [2, 8], [3, 7], [4, 9], [5, 8], [6, 8], [7, 8], [8, 8], [9, 8], [10, 7], [11, 7], [12, 7]];
const TUTORIAL = ["reach", "eat", "spread", "evolve", "clear", "survive"];
const CYCLE = ["evolve", "eat", "reach", "clear", "spread", "survive", "evolve", "clear", "eat"];

function build(age, type, n, difficulty, tries = 40) {
  // `difficulty` 0..1: the wanted share of careless games lost
  let best = null;
  const tier = Math.min(3, Math.floor(difficulty * 4));
  for (let k = 0; k < tries; k++) {
    const lv = candidate(age, type, tier);
    if (!lv) continue;
    const sp = speciesTable(lv.species);
    lv.limit = 12; lv.par = 99;
    const res = solve(lv, sp, lv.limit);
    if (!res.par || (difficulty > 0.15 && res.par < 2)) continue;
    lv.par = res.par;
    lv.limit = res.par + Math.max(1, 4 - tier);
    const careless = randomWins(lv, sp);
    const fit = Math.abs((1 - careless) - difficulty) + (careless === 1 && difficulty > 0.3 ? 1 : 0);
    if (!best || fit < best.fit) best = { lv, fit, careless };
    if (best.fit < 0.08) break;
  }
  if (!best) return null;
  best.lv.difficulty = +(1 - best.careless).toFixed(2);
  best.lv.n = n;
  return best.lv;
}

function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const levels = [];
  let n = 0;
  for (const [age, count] of PLAN) {
    for (let k = 0; k < count; k++) {
      n++;
      const type = age === 0 ? TUTORIAL[k] : CYCLE[(k + age) % CYCLE.length];
      const difficulty = age === 0 ? 0.05 + 0.05 * k : Math.min(0.97, 0.25 + 0.7 * (n / 100) + 0.08 * (k / count));
      let lv = build(age, type, n, difficulty);
      for (const alt of CYCLE) { if (lv) break; lv = build(age, alt, n, difficulty); }
      if (!lv) throw new Error(`no level for ${D.ages[age]} #${k}`);
      lv.id = "c" + n;
      levels.push(lv);
      process.stdout.write(`${n} ${D.ages[age]} ${lv.goal.type} par ${lv.par}/${lv.limit} hard ${lv.difficulty}\n`);
    }
  }
  const endless = [];
  const E = +opt("endless", 240);
  for (let k = 0; k < E; k++) {
    const age = Math.floor(rnd() * 13), type = pick(CYCLE), difficulty = Math.min(0.97, 0.2 + 0.75 * (k / E));
    const lv = build(age, type, k + 1, difficulty, 12);
    if (!lv) { k--; continue; }
    lv.id = "e" + (k + 1);
    endless.push(lv);
    if (k % 20 === 0) process.stdout.write(`endless ${k}/${E}\n`);
  }
  // sandbox roster: a handful of animals per period that fight well against each other
  const roster = {};
  for (let age = 0; age < 13; age++) {
    const used = new Set(levels.filter(l => l.age === age).flatMap(l => l.species));
    roster[age] = [...used].filter(id => SP[id] && SP[id].age <= age);
  }
  const used = new Set(levels.concat(endless).flatMap(l => l.species));
  for (const id of Object.keys(SP)) if (!used.has(id)) delete SP[id];
  const pack = {
    version: 1, generated: new Date().toISOString().slice(0, 10),
    ages: D.ages.map((a, i) => ({ id: a, zh: D.zh && D.zh[a] ? D.zh[a] : a, index: i })),
    abilities: Object.fromEntries(D.abilities.map(a => [a.id, { zh: a.name, zhDesc: a.desc }])),
    species: SP, levels, endless, roster, rosterEats: rosterEats(roster),
  };
  fs.writeFileSync(path.join(OUT, "pack.json"), JSON.stringify(pack));
  fs.writeFileSync(path.join(OUT, "vectors.json"), JSON.stringify(vectors(levels.slice(0, 40).concat(endless.slice(0, 20)))));
  console.log(`wrote ${levels.length} levels, ${endless.length} endless, ${Object.keys(SP).length} species to ${OUT}`);
}

// who eats whom among each period's sandbox roster (the levels carry their own pairs)
function rosterEats(roster) {
  const out = {};
  for (const [age, ids] of Object.entries(roster))
    out[age] = ids.flatMap(a => ids.filter(b => a !== b && eats(byId.get(a), byId.get(b))).map(b => [a, b]));
  return out;
}

// --repack: add what later versions put in the pack, without making the levels again
function repack() {
  const file = path.join(OUT, "pack.json");
  const pack = JSON.parse(fs.readFileSync(file, "utf8"));
  pack.rosterEats = rosterEats(pack.roster);
  fs.writeFileSync(file, JSON.stringify(pack));
  console.log("repacked " + file);
}

// recorded games for the ports' tests: random legal play, the state after every step
function vectors(list) {
  const out = [];
  for (const lv of list) {
    const g = new Game(lv, SP), steps = [];
    let guard = 0;
    while (!g.result && guard++ < 30) {
      for (const u of g.units.filter(x => x.side === 0)) {
        const cur = g.unit(u.id);
        if (!cur || g.result) continue;
        const acts = g.actions(cur);
        if (!acts.length) continue;
        const a = pick(acts);
        g.act(u.id, a);
        steps.push({ unit: u.id, a, key: g.key(), result: g.result });
      }
      if (g.result) break;
      g.endTurn();
      steps.push({ end: true, key: g.key(), result: g.result, wonTurn: g.wonTurn });
    }
    out.push({ level: lv.id, steps });
  }
  return out;
}

if (require.main === module) (argv.includes("--repack") ? repack : main)();
module.exports = { solve, candidate, Game };
