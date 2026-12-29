// AI league: a theoretical game of Natural History between computer players, each seat with its own
// strategy (Assets/Scripts/Players/AiStrategy.cs; the same JSON). No Unity, no UI: the map is a
// small hex grid of terrain kinds and the fighting, moving, food and terrain rules are the balance
// simulator's port of the game's (tools/balance-sim/engine.js). On top of that, this file models
// the strategic layer the AI decides on, with the game's numbers, all in Ediacaran EP (prices and
// income both grow by the same period factor, EpCosts, so it cancels):
//   - EP: StartingPoints 20; every turn after the first each habitat center brings
//     1 + 2 × landforms in its range (HabitatCenter.PointsFor, range = 2 rings); a kill brings
//     KillRewardFor (3 × (attack+defense+HP)/8 × (1 + 0.2 × abilities)) over the period factor
//   - reproducing: onto a free neighbouring tile with food, every 3 turns,
//     (attack+defense+HP)/era + moves over 3 EP (EvolutionManager.ReproduceCostOf); takes the turn
//   - evolving along a link whose target lives by this period: 6 EP within a group, 12 to another
//   - founding a habitat center: the group settles (it is gone, so it is free), more than 3 tiles from
//     any other center, not on a mountain, not the player's last group
//   - upkeep (Progression/Upkeep.cs): each group costs 1 + the species before it back to a root of
//     the evolution tree, in flat EP (so over the period factor here) a turn, taken with the income;
//     while EP is below 0 and the income doesn't cover it, the costliest groups die out
//   - raiding: walking onto a rival's center takes it over
//   - wild animals (one more side, AiPlayers.PlayWild): near the players they strike back, hunt, now and
//     then drive off a weak neighbour, breed (capped) and roam off the players' land; far off they rest
// Left out: tree items, bioworks and wonders (so breeding for a wonder), special actions (AnimalActions),
// realm abilities, discoveries, the sky layer, disasters, period changes; fog only as what each seat
// has explored (for marching on cradles and exploring) (a game is one period; the league plays every period).
//
// The seat AI (playSeat) mirrors Players/AiPlayers.cs PlayTurn step by step. Keep the two in step:
// a behaviour added to the game's AI must be added here under the same strategy field, and back.
"use strict";
globalThis.window = globalThis;
const path = require("path");
const fs = require("fs");
const BS = path.join(__dirname, "..", "balance-sim");
require(BS + "/data.js");
require(BS + "/engine.js");
const N = globalThis.NH, D = globalThis.NH_DATA;

const ROOT = path.join(__dirname, "..", "..");
const FACTIONS = JSON.parse(fs.readFileSync(path.join(ROOT, "Assets/Resources/Data/factions.json"), "utf8")).factions;

// ---------- the game's numbers ----------
const START_POINTS = 20, CENTER_BASE = 1, PER_LANDFORM = 2, CENTER_RANGE = 2, MIN_CENTER_GAP = 3;
const REPRODUCE_COOLDOWN = 3, REPRODUCE_SHARE = 1 / 3, SMALL_STEP = 6, NEW_GROUP = 12, KILL_REWARD = 3;
const fib = p => { let a = 3, b = 5; for (let i = 0; i < p; i++) [a, b] = [b, a + b]; return b; };
const factorOf = age => fib(age) / 5;

// ---------- defaults: AiStrategy.cs ----------
const DEFAULT_STRATEGY = {
  name: "default",
  order: ["evolve", "attack", "raid", "build", "found", "reproduce", "move"],
  evolveBase: 0.4, evolveByMood: 0.6,
  strengthAttack: 1, strengthDefense: 1, strengthHp: 0.5, strengthMoves: 2,
  raidBase: 0.3, raidByAggression: 0.6,
  foundSpareBase: 2, foundSparePerCenter: 2, foundBase: 0.1, foundByExpansion: 0.3, foundLandforms: 3,
  buildMinGroups: 3, buildBase: 0.08, buildByExpansion: 0.2,
  reproduceBase: 0.2, reproduceByExpansion: 0.7,
  gainPredation: 1.5, gainKill: 1.2, riskBase: 0.35, maxRisk: 1, attackThreshold: 0.06,
  keenWildBase: 0.6, keenWildByAggression: 0.6, keenHuman: 1.3, keenAi: 1.2, hungryAlwaysHunts: true,
  homeReach: 3, homeKeen: 2, homeGain: 0.2, // a foe near one of its centers: homeGain more value, homeKeen times as keen
  wanderScale: 0.5,
  // aiming to win (AiStrategy.cs): wisdomPull (evolving toward Homo sapiens), cradleRaid/cradleMarch (rival
  // cradles), explorePull (wandering toward the unexplored); wonderBuild is about bioworks, not modelled here
  wisdomPull: 0, cradleRaid: 0, cradleMarch: 0, wonderBuild: 0, explorePull: 0,
  // behaviours added by the league (off by default: the old play)
  spendReserve: -1,       // retired: the game's AI breeds only when it needs to (NeedsYoung); kept so old files load
  foundReserve: -1,       // >= 0: found without the dice where the range holds foundMinLandforms+ landforms, keeping this much EP
  foundMinLandforms: 2,
  evolveNeedsFood: false,
  hungryToFood: false,
  upkeepHorizon: 0,       // > 0: a young it can't yet feed from income may still come while its EP would pay the shortfall for this many turns
  avoidDanger: false,     // wandering, it leaves out tiles next to a foe that could eat or kill it there
  foundGateShift: 0,      // added to the groups TryFound waits for (not to NeedsYoung's count)
  raidRichest: false,     // among the rival centers it can reach, the one with the most landforms (not the nearest)
  settlePull: 0,          // a wandering group with animals to spare (TryFound's count) heads, with this chance, for where a center may go    // a hungry group moves only to tiles where it would eat (the game's AI goes to the nearest)
  restBelow: 0,           // a group under this share of its HP rests to heal: it only breeds, evolves or finishes off a foe
  keenWeakest: 0,         // extra keenness to fight the weakest rival player's groups (by animal power) // only evolve into a species that has food where the group stands   // >= 0: reproduce without the dice roll whenever EP stays at least this after paying
  // "guard" in order: a group on its own center stays to hold it; else it walks onto an unheld own center it can reach
  // far goals (AiPlayers.TryScout, TrySettle): scoutShare of the groups that can move (1..scoutMax, from 2
  // groups) head for the nearest unexplored tile, each its own; one settler walks to the best site for a
  // center up to settleReach tiles off and founds it there (0: none)
  scoutShare: 0, scoutMax: 3, settleReach: 0,
  wonderGather: 0, // (AiPlayers.TryGather: wonders and bioworks aren't modelled here)
  aggressionShift: 0, expansionShift: 0, evolutionShift: 0, cautionShift: 0,
};
const withDefaults = s => Object.assign({}, DEFAULT_STRATEGY, s || {});
const clamp01 = x => Math.max(0, Math.min(1, x));
const moodOf = (p, s) => ({
  aggression: clamp01(p.aggression + s.aggressionShift), expansion: clamp01(p.expansion + s.expansionShift),
  evolution: clamp01(p.evolution + s.evolutionShift), caution: clamp01(p.caution + s.cautionShift),
});

// ---------- random ----------
function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ---------- species of a period ----------
const parents = new Map(), children = new Map();
for (const [f, t] of D.links) {
  if (!parents.has(t)) parents.set(t, []); parents.get(t).push(f);
  if (!children.has(f)) children.set(f, []); children.get(f).push(t);
}
// Homo sapiens and every species that can evolve, link by link, into it (AiPlayers.TowardWisdom)
const WISDOM = "homo_sapiens", wisdomPath = new Set();
for (const open = [WISDOM]; open.length;) { const id = open.pop(); if (wisdomPath.has(id)) continue; wisdomPath.add(id); for (const f of parents.get(id) || []) open.push(f); }
const depthCache = new Map();
function depthOf(id) { // species before it back to a root (Upkeep.Depth)
  if (!depthCache.has(id)) { let n = 0; for (let at = id; parents.has(at) && n < 1000; at = parents.get(at)[0]) n++; depthCache.set(id, n); }
  return depthCache.get(id);
}
const periodCache = new Map();
function period(age) {
  if (periodCache.has(age)) return periodCache.get(age);
  const pool = D.species.filter(s => s.age === age && s.playable && N.styleOf(s) !== "Fixed");
  const ids = new Set(pool.map(s => s.id));
  const roots = pool.filter(s => !(parents.get(s.id) || []).some(p => ids.has(p)));
  const alive = D.species.filter(s => s.playable && s.age <= age && s.lastAge >= age && N.styleOf(s) !== "Fixed");
  // starters live off the land (a hunter alone with its own kind would starve)
  const base = roots.length >= 4 ? roots : pool;
  const forage = base.filter(s => ["Forage", "ForageOrPrey"].includes(N.foodSource(s)));
  const res = { pool, roots: forage.length >= 3 ? forage : base, alive };
  periodCache.set(age, res);
  return res;
}

// ---------- map ----------
const LAND = { Plain: 3, Hill: 1.4, Wetland: 1.4, Rainforest: 1.4, Savanna: 1.4, Steppe: 1.2, Desert: 0.6, Mountain: 0.35, FreshWater: 0.6, Tundra: 0.3 };
const LANDFORM = { SaltWater: "sea", FreshWater: "lake", Plain: "plain", Savanna: "plain", Steppe: "plain", Rainforest: "plain", Hill: "hill", Mountain: "mountain", Wetland: "wetland", Desert: "desert", Tundra: "tundra" };
function makeMap(w, h, age, r) {
  const sea = age <= 2 ? 0.7 : age <= 4 ? 0.55 : 0.45; // the land grows with the periods
  const seeds = [];
  const pick = () => { let t = 0; for (const k in LAND) t += LAND[k]; let x = r() * t; for (const k in LAND) { x -= LAND[k]; if (x <= 0) return k; } return "Plain"; };
  for (let i = 0; i < Math.round(w * h / 6); i++) seeds.push({ q: r() * w, r: r() * h, k: r() < sea ? "SaltWater" : pick() });
  const out = new Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let best, bd = 1e9;
    for (const s of seeds) { const d = (s.q - x) ** 2 + (s.r - y) ** 2; if (d < bd) { bd = d; best = s; } }
    out[y * w + x] = best.k;
  }
  return out;
}

// ---------- one game ----------
// opts: { seed, age, turns, w, h, seats: [{ strategy, faction }], wild (groups per 100 tiles), log }
function playGame(opts) {
  const r = rng(opts.seed);
  const age = opts.age, w = opts.w || 22, h = opts.h || 16, turns = opts.turns || 30;
  const per = period(age), factor = factorOf(age);
  const game = new N.Game(w, h, age, makeMap(w, h, age, r));
  game.say = () => {};
  const S = opts.seats.length, WILD = S;
  game.sides = S + 1;
  const seats = opts.seats.map((s, i) => {
    const faction = FACTIONS.find(f => f.id === s.faction) || FACTIONS[i % FACTIONS.length];
    const strategy = withDefaults(s.strategy);
    return {
      i, faction: faction.id, label: s.label || strategy.name, strategy, mood: moodOf(faction.personality || {}, strategy),
      ep: START_POINTS, centers: [], cradle: -1, explored: new Set(), lastBred: new Map(), born: new Map(),
      scouts: new Map(), settler: null, // far goals: group uid -> goal tile (-1: to pick); { uid, cell }
      stats: { evolve: 0, attackWild: 0, attackPlayer: 0, raid: 0, found: 0, reproduce: 0, move: 0, idle: 0,
               killWild: 0, killPlayer: 0, lostToWild: 0, lostToPlayer: 0, diedAttacking: 0, attrition: 0, epEarned: 0, epSpent: 0,
               centersLost: 0, centersTaken: 0, upkeep: 0, diedOut: 0 },
      rows: [],
    };
  });
  const centers = []; // { cell, seat }

  // starting places: far apart, each with two starters of the period on and next to it
  // on its own ground, as the game places starters and wild animals (not just anywhere it can stand)
  const placeOk = (def, i) => N.canPlace(def, game.cells[i], age) && N.fitsHabitat(def, game.cells[i], age) && N.stressOf(def, game.cells[i]) <= 0
    && game.nicheFree(def, i) && game.groupsAt(i).length === 0;
  const taken = [];
  for (const seat of seats) {
    for (let tries = 0; tries < 400; tries++) {
      const c = Math.floor(r() * w * h);
      if (taken.some(t => game.dist(t, c) < Math.max(4, Math.floor(Math.min(w, h) / 2.5)) - Math.floor(tries / 100))) continue;
      const roots = per.roots.filter(d => placeOk(d, c));
      if (roots.length === 0) continue;
      const a = roots[Math.floor(r() * roots.length)];
      game.add(a, c, seat.i);
      const nbs = game.nb[c].filter(n => per.roots.some(d => placeOk(d, n)));
      if (nbs.length) {
        const n = nbs[Math.floor(r() * nbs.length)];
        const opts2 = per.roots.filter(d => placeOk(d, n));
        game.add(opts2[Math.floor(r() * opts2.length)], n, seat.i);
      }
      seat.centers.push(c); centers.push({ cell: c, seat: seat.i }); seat.cradle = c;
      taken.push(c);
      break;
    }
  }
  // wild animals
  const wildCount = Math.round(w * h * (opts.wild ?? 8) / 100);
  for (let k = 0, tries = 0; k < wildCount && tries < wildCount * 20; tries++) {
    const c = Math.floor(r() * w * h);
    if (taken.some(t => game.dist(t, c) < 3)) continue;
    const fits = per.alive.filter(d => placeOk(d, c));
    if (!fits.length) continue;
    game.add(fits[Math.floor(r() * fits.length)], c, WILD);
    k++;
  }

  const groupsOf = i => game.groups.filter(g => g.side === i);
  const strength = (def, st) => { const s = N.statsOf(def); return s.attack * st.strengthAttack + s.defense * st.strengthDefense + s.hp * st.strengthHp + s.moves * st.strengthMoves; };
  const killReward = loser => {
    const s = loser.stats, ab = loser.abil.size;
    return Math.max(1, Math.round(KILL_REWARD * (s.attack + s.defense + s.hp) / 8 * (1 + 0.2 * ab))) / factor;
  };
  const birthCost = g => Math.max(1, REPRODUCE_SHARE * ((g.stats.attack + g.stats.defense + g.stats.hp) / Math.pow(N.P.eraGrowth, age) + g.stats.moves));
  const landforms = c => { const set = new Set(); for (let i = 0; i < w * h; i++) if (game.dist(i, c) <= CENTER_RANGE) set.add(LANDFORM[game.cells[i].kind] || "plain"); return set.size; };
  const income = seat => seat.centers.reduce((t, c) => t + CENTER_BASE + PER_LANDFORM * landforms(c), 0);
  const starving = g => N.P.starvation && !game.hasFood(g);
  const upkeepOf = def => (1 + depthOf(def.id)) / factor; // flat EP, in this file's Ediacaran EP
  const upkeep = seat => groupsOf(seat.i).reduce((t, g) => t + upkeepOf(g.def), 0);
  // in debt and still falling: the costliest group (the weakest of those) dies out, until the EP grows again
  function settle(seat) {
    while (seat.ep < 0 && groupsOf(seat.i).length && income(seat) - upkeep(seat) <= 0) {
      const g = groupsOf(seat.i).sort((a, b) => upkeepOf(b.def) - upkeepOf(a.def) || a.hp - b.hp)[0];
      game.remove(g); seat.stats.diedOut++;
    }
  }

  // a strike, with who killed whom counted
  function strike(g, tile) {
    const res = game.strike(g, tile);
    if (!res) return false;
    const d = res.defender, ga = seats[g.side], gd = seats[d.side];
    if (!game.groups.includes(d)) {
      if (ga) { ga.stats[d.side === WILD ? "killWild" : "killPlayer"]++; const ep = killReward(d); ga.ep += ep; ga.stats.epEarned += ep; }
      if (gd) gd.stats[g.side === WILD ? "lostToWild" : "lostToPlayer"]++;
    }
    if (!game.groups.includes(g)) {
      if (ga) ga.stats.diedAttacking++;
      if (gd) { gd.stats[g.side === WILD ? "killWild" : "killPlayer"]++; const ep = killReward(g); gd.ep += ep; gd.stats.epEarned += ep; }
    }
    return true;
  }

  // ----- AiPlayers.AttackScore / ChooseAttack -----
  const hurt = (g, st) => st.restBelow > 0 && g.hp < st.restBelow * g.stats.hp;
  function weakestRival(seat) {
    let best = -1, low = Infinity;
    for (const s of seats) {
      if (s === seat) continue;
      const gs = groupsOf(s.i);
      if (!gs.length) continue;
      const p = gs.reduce((t, g) => t + N.power(g.stats) * g.hp / g.stats.hp, 0);
      if (p < low) { low = p; best = s.i; }
    }
    return best;
  }

  // in one of its centers' ranges or within `reach` tiles of one (AiPlayers.NearHome)
  const nearHome = (seat, cell, reach) => seat.centers.some(c => game.dist(c, cell) <= Math.max(CENTER_RANGE, reach));

  function chooseAttack(g, seat) {
    if (g.actions <= 0 || g.attacks <= 0) return null;
    const st = seat.strategy, mood = seat.mood;
    const reach = game.reach(g);
    let best = null;
    for (const [from, rr] of reach) {
      if (rr.passOnly || rr.steps >= g.actions) continue;
      const save = [g.cell, g.niche, g.hp];
      g.cell = from; g.niche = N.nicheOf(g.def, game.cells[from], age); g.hp = save[2] - rr.hurt;
      for (const t of game.targetsFrom(g, from)) {
        const foe = t.def;
        const f = game.predict(g, foe, rr.steps > 0);
        if (!f.canFight || f.flees) continue;
        const predation = f.eats;
        const risk = (f.kills ? 0 : f.back) / Math.max(0.1, g.hp);
        if (risk >= st.maxRisk) continue;
        const gain = predation ? st.gainPredation : f.kills ? st.gainKill : f.dealt / Math.max(1, foe.stats.hp);
        const value = gain - risk * (st.riskBase + mood.caution);
        let keen = foe.side === WILD ? st.keenWildBase + st.keenWildByAggression * mood.aggression : mood.aggression * st.keenAi;
        if (foe.side !== WILD && st.keenWeakest > 0 && foe.side === weakestRival(seat)) keen *= 1 + st.keenWeakest;
        if (hurt(g, st) && !(f.kills && f.back <= 0)) continue;
        if (st.hungryAlwaysHunts && predation && starving(g)) keen = Math.max(keen, 1);
        let v = value;
        if (nearHome(seat, t.tile, st.homeReach)) { v += st.homeGain; keen *= st.homeKeen; } // at home: drives it off
        const score = v * keen;
        if (score > st.attackThreshold && (!best || score > best.score)) best = { score, from, tile: t.tile, foe };
      }
      [g.cell, g.niche, g.hp] = save;
    }
    if (best) best.reach = reach;
    return best;
  }

  function tryEvolve(g, seat) {
    const st = seat.strategy;
    const links = (children.get(g.def.id) || []).map(id => N.byId.get(id))
      .filter(d => d && d.playable && d.age <= age && d.lastAge >= age && N.styleOf(d) !== "Fixed" && N.canPlace(d, game.cells[g.cell], age));
    if (!links.length) return false;
    // would it eat there? (a hunter with no prey around starves in a few turns)
    const fed = d => { const t = game.add(d, g.cell, seat.i); const save = game.groups.indexOf(g); game.remove(g); const f = game.hasFood(t); game.remove(t); game.groups.splice(save, 0, g); return f; };
    const usable = st.evolveNeedsFood ? links.filter(fed) : links;
    if (!usable.length) return false;
    const pull = st.wisdomPull * (0.5 + seat.mood.evolution); // Supreme Wisdom: links on the way to Homo sapiens
    const worth = d => strength(d, st) + (wisdomPath.has(d.id) ? pull : 0);
    const to = usable.sort((a, b) => worth(b) - worth(a))[0];
    const cost = to.group === g.def.group ? SMALL_STEP : NEW_GROUP;
    if (seat.ep < cost) return false;
    const wisdom = st.wisdomPull > 0 && to.id === WISDOM; // the win itself: always
    if (!wisdom && r() > st.evolveBase + st.evolveByMood * seat.mood.evolution) return false;
    seat.ep -= cost; seat.stats.epSpent += cost; seat.stats.evolve++;
    const hpShare = g.hp / g.stats.hp, cell = g.cell;
    game.remove(g);
    const ng = game.add(to, cell, seat.i);
    ng.hp = Math.max(1, Math.round(ng.stats.hp * hpShare)); ng.actions = 0; ng.acted = true;
    seat.born.set(ng.uid, game.turn);
    return true;
  }

  // "guard": hold the player's own centers (a free center is taken by any rival walking onto it)
  function tryGuard(g, seat) {
    if (seat.centers.includes(g.cell)) return false; // already holding it (see playSeat)
    const free = seat.centers.filter(c => !game.groupsAt(c).some(o => o.side === seat.i));
    if (!free.length || g.actions <= 0) return false;
    const reach = game.reach(g);
    let best = null;
    for (const c of free) { const rr = reach.get(c); if (rr && !rr.passOnly && (!best || rr.steps < best.steps)) best = { c, steps: rr.steps }; }
    return !!best && game.move(g, best.c, reach);
  }

  // a rival's cradle: the start center of another seat, in someone else's hands than mine
  const rivalCradle = (c, seat) => c.seat !== seat.i && seats.some(s => s.cradle === c.cell);
  function tryRaid(g, seat) {
    const st = seat.strategy;
    if (g.actions <= 0) return false;
    const reach = game.reach(g);
    let best = null;
    for (const c of centers) {
      if (c.seat === seat.i) continue;
      const rr = reach.get(c.cell);
      if (!rr || rr.passOnly || c.cell === g.cell) continue;
      const cradle = rivalCradle(c, seat), worth = st.raidRichest ? -landforms(c.cell) : 0;
      if (!best || cradle > best.cradle || (cradle === best.cradle && (worth < best.worth || worth === best.worth && rr.steps < best.steps))) best = { c, steps: rr.steps, cradle, worth };
    }
    if (!best) return false;
    const chance = st.raidBase + st.raidByAggression * seat.mood.aggression + (best.cradle ? st.cradleRaid * (0.5 + seat.mood.aggression) : 0);
    if (r() > chance) return false;
    if (!game.move(g, best.c.cell, reach)) return false;
    const old = seats[best.c.seat];
    old.centers = old.centers.filter(x => x !== best.c.cell); old.stats.centersLost++;
    best.c.seat = seat.i; seat.centers.push(best.c.cell); seat.stats.centersTaken++; seat.stats.raid++;
    return true;
  }

  const canSpare = seat => { const st = seat.strategy; return groupsOf(seat.i).length >= st.foundSpareBase + st.foundSparePerCenter * seat.centers.length + st.foundGateShift; };
  const canSettle = (g, i) => N.canPlace(g.def, game.cells[i], age) && N.stressOf(g.def, game.cells[i]) <= 0 && game.cells[i].kind !== "Mountain"
    && !centers.some(c => game.dist(c.cell, i) <= MIN_CENTER_GAP);
  function foundHere(g, seat) {
    seat.stats.found++;
    game.remove(g);
    centers.push({ cell: g.cell, seat: seat.i }); seat.centers.push(g.cell);
    return true;
  }
  function tryFound(g, seat) {
    const st = seat.strategy;
    if (seat.settler && seat.settler.uid === g.uid && seat.settler.cell === g.cell) { // a settler at the site it walked to
      seat.settler = null;
      if (groupsOf(seat.i).length > 1 && canSettle(g, g.cell)) return foundHere(g, seat);
    }
    if (groupsOf(seat.i).length < st.foundSpareBase + st.foundSparePerCenter * seat.centers.length + st.foundGateShift || groupsOf(seat.i).length <= 1) return false;
    if (game.cells[g.cell].kind === "Mountain") return false; // no center on a mountain (TerritoryManager.FoundBlocker)
    const cost = 0; // free: the group is gone into it (EP only for a group that keeps, foundKeeps: items aren't modelled)
    const sure = st.foundReserve >= 0 && seat.ep - cost >= st.foundReserve && landforms(g.cell) >= st.foundMinLandforms;
    if (!sure && r() > st.foundBase + st.foundByExpansion * seat.mood.expansion) return false;
    if (!sure && r() > landforms(g.cell) / Math.max(0.1, st.foundLandforms)) return false;
    if (centers.some(c => game.dist(c.cell, g.cell) <= MIN_CENTER_GAP)) return false;
    if (seat.ep < cost) return false;
    seat.ep -= cost; seat.stats.epSpent += cost; seat.stats.found++;
    game.remove(g);
    centers.push({ cell: g.cell, seat: seat.i }); seat.centers.push(g.cell);
    return true;
  }

  // AiPlayers.NeedsYoung: the species down to its last group and the player to very few, or a center
  // to settle and no animals to spare, now and then (wonders, the third reason, aren't modelled)
  function needsYoung(g, seat) {
    const st = seat.strategy, mine = groupsOf(seat.i);
    if (mine.filter(o => o.def.id === g.def.id).length <= 1 && mine.length <= 3) return true;
    const spare = st.foundSpareBase + st.foundSparePerCenter * seat.centers.length;
    return mine.length < spare && r() < st.reproduceBase + st.reproduceByExpansion * seat.mood.expansion;
  }

  function tryReproduce(g, seat) {
    const st = seat.strategy;
    const last = seat.lastBred.get(g.uid) ?? -99;
    if (game.turn - last < REPRODUCE_COOLDOWN || (seat.born.get(g.uid) ?? -99) === game.turn) return false;
    const cost = birthCost(g);
    if (seat.ep < cost) return false;
    if (!needsYoung(g, seat)) return false; // only when it needs to (it used to breed whenever it had EP, filling the map)
    // the young's upkeep would leave it earning nothing (with upkeepHorizon > 0: counting its EP as spread over that many turns)
    if (income(seat) - upkeep(seat) - upkeepOf(g.def) + (st.upkeepHorizon > 0 ? Math.max(0, seat.ep - cost) / st.upkeepHorizon : 0) <= 0) return false;
    const cells = game.nb[g.cell].filter(n => N.canPlace(g.def, game.cells[n], age) && game.openTo(n, g) && game.nicheFree(g.def, n)
      && !game.groupsAt(n).some(o => o.side !== seat.i));
    if (!cells.length) return false;
    const young = game.add(g.def, cells[0], seat.i);
    if (!game.hasFood(young)) { game.remove(young); return false; }
    young.actions = 0; young.acted = true;
    seat.ep -= cost; seat.stats.epSpent += cost; seat.stats.reproduce++;
    seat.lastBred.set(g.uid, game.turn); seat.lastBred.set(young.uid, game.turn); seat.born.set(young.uid, game.turn);
    g.actions = 0; g.acted = true; g.stationed = false;
    return true;
  }

  // what a seat has seen: two rings round its groups and centers (FogOfWar.DefaultVision), kept as they move
  const sight = new Map();
  const ringOf = c => { if (!sight.has(c)) { const out = []; for (let i = 0; i < w * h; i++) if (game.dist(i, c) <= 2) out.push(i); sight.set(c, out); } return sight.get(c); };
  const see = (seat, c) => { for (const i of ringOf(c)) seat.explored.add(i); };

  // AiPlayers.TryMarch: one step toward the nearest rival cradle it has seen (the only far goal it plans for)
  function tryMarch(g, seat) {
    const st = seat.strategy;
    if (st.cradleMarch <= 0 || N.styleOf(g.def) === "Fixed" || g.actions <= 0 || g.attacks <= 0) return false;
    if (r() > st.cradleMarch * seat.mood.aggression) return false;
    let target = -1, bd = Infinity;
    for (const c of centers) if (rivalCradle(c, seat) && seat.explored.has(c.cell)) { const d = game.dist(c.cell, g.cell); if (d < bd) { bd = d; target = c.cell; } }
    if (target < 0) return false;
    const reach = game.reach(g);
    let to = -1, td = Infinity;
    for (const [i, rr] of reach) {
      if (i === g.cell || rr.passOnly || rr.hurt > 0 || N.stressOf(g.def, game.cells[i]) > 0 || !N.canPlace(g.def, game.cells[i], age)) continue;
      const d = game.dist(target, i);
      if (d < td) { td = d; to = i; }
    }
    if (to < 0 || td >= bd) return false;
    return game.move(g, to, reach);
  }

  // AiPlayers.TryMove: hungry, to the nearest tile; else now and then outward, comparing only a
  // handful of the tiles it can reach (SampledOptions), toward the unexplored (explore) or its own fewest
  const SAMPLED = 6;
  function dangerAt(g, i) {
    const save = [g.cell, g.niche]; g.cell = i; g.niche = N.nicheOf(g.def, game.cells[i], age);
    let bad = false;
    for (const n of game.nb[i]) {
      for (const o of game.groupsAt(n)) {
        if (o.side === g.side) continue;
        const f = game.predict(o, g, false);
        if (f.canFight && (f.eats || f.kills)) { bad = true; break; }
      }
      if (bad) break;
    }
    [g.cell, g.niche] = save;
    return bad;
  }
  function tryMove(g, seat, wander, explore = 0) {
    if (g.actions <= 0 || N.styleOf(g.def) === "Fixed") return false;
    const hungry = starving(g);
    if (!hungry && r() > wander * 0.5) return false;
    const reach = game.reach(g);
    let options = [...reach.entries()].filter(([i, rr]) => i !== g.cell && !rr.passOnly && N.canPlace(g.def, game.cells[i], age));
    const suited = options.filter(([i, rr]) => N.stressOf(g.def, game.cells[i]) <= 0 && rr.hurt <= 0);
    if (suited.length) options = suited;
    if (!options.length) return false;
    let to;
    if (hungry) {
      const st = seat && seat.strategy;
      let list = options;
      if (st && st.hungryToFood) { // only tiles where it would eat
        const fed = options.filter(([i]) => { const s = [g.cell, g.niche]; g.cell = i; g.niche = N.nicheOf(g.def, game.cells[i], age); const f = game.hasFood(g); [g.cell, g.niche] = s; return f; });
        if (fed.length) list = fed;
      }
      to = list.sort((a, b) => a[1].steps - b[1].steps)[0][0];
    } else {
      let sample = options;
      if (options.length > SAMPLED) { sample = options.slice(); for (let k = sample.length - 1; k > 0; k--) { const j = Math.floor(r() * (k + 1)); [sample[k], sample[j]] = [sample[j], sample[k]]; } sample = sample.slice(0, SAMPLED); }
      const st = seat && seat.strategy;
      if (st && st.avoidDanger) { // not next to a foe that would eat or kill it there
        const safe = sample.filter(([i]) => !dangerAt(g, i));
        if (safe.length) sample = safe;
      }
      if (st && st.settlePull > 0 && groupsOf(seat.i).length >= st.foundSpareBase + st.foundSparePerCenter * seat.centers.length && r() < st.settlePull) {
        // looking for a place to settle: a tile where a center may go, with the most landforms round it,
        // else the one farthest from every center
        const gap = i => Math.min(...centers.map(c => game.dist(c.cell, i)));
        const worth = i => gap(i) > MIN_CENTER_GAP && game.cells[i].kind !== "Mountain" ? 100 + landforms(i) : gap(i);
        const top = Math.max(...sample.map(([i]) => worth(i)));
        const best = sample.filter(([i]) => worth(i) === top);
        to = best[Math.floor(r() * best.length)][0];
      } else if (seat && explore > 0 && r() < explore) {
        const unknown = i => game.nb[i].filter(n => !seat.explored.has(n)).length + (seat.explored.has(i) ? 0 : 1);
        const most = Math.max(...sample.map(([i]) => unknown(i)));
        const fresh = most > 0 ? sample.filter(([i]) => unknown(i) === most) : sample;
        to = fresh[Math.floor(r() * fresh.length)][0];
      } else {
        const crowd = i => game.nb[i].reduce((t, n) => t + game.groupsAt(n).filter(o => o !== g && o.side === g.side).length, 0);
        const least = Math.min(...sample.map(([i]) => crowd(i)));
        const spread = sample.filter(([i]) => crowd(i) === least);
        to = spread[Math.floor(r() * spread.length)][0];
      }
    }
    return game.move(g, to, reach);
  }

  // ---------- far goals (AiPlayers: PickScouts, TryScout, TrySettle, StepToward, Reachable) ----------
  const GOAL_SEARCH = 2500, SCOUTS_APART = 6;
  // tiles g could walk to over ground it can enter, nearest first, with the steps to each, from `from`
  function reachable(g, reach, from = g.cell) {
    const steps = new Map([[from, 0]]), out = [], open = [from];
    for (let k = 0; k < open.length && steps.size <= GOAL_SEARCH; k++) {
      const c = open[k], s = steps.get(c);
      out.push([c, s]);
      if (s >= reach) continue;
      for (const n of game.nb[c]) if (!steps.has(n) && (n === g.cell || N.canPlace(g.def, game.cells[n], age))) { steps.set(n, s + 1); open.push(n); }
    }
    return out;
  }
  function pickScouts(seat) {
    const st = seat.strategy, mine = groupsOf(seat.i);
    const alive = new Set(mine.map(g => g.uid));
    for (const uid of [...seat.scouts.keys()]) if (!alive.has(uid)) seat.scouts.delete(uid);
    if (seat.settler && !alive.has(seat.settler.uid)) seat.settler = null;
    const movers = mine.filter(g => N.styleOf(g.def) !== "Fixed");
    const want = st.scoutShare <= 0 || movers.length < 2 ? 0 : Math.max(1, Math.min(st.scoutMax, Math.round(movers.length * st.scoutShare)));
    for (const uid of [...seat.scouts.keys()].slice(want)) seat.scouts.delete(uid);
    const fresh = movers.filter(g => !seat.scouts.has(g.uid) && !(seat.settler && seat.settler.uid === g.uid))
      .sort((a, b) => (b.def.moves || 0) - (a.def.moves || 0));
    for (const g of fresh.slice(0, Math.max(0, want - seat.scouts.size))) seat.scouts.set(g.uid, -1);
  }
  function stepToward(g, goal) {
    const toGoal = new Map(reachable(g, Infinity, goal));
    if (!toGoal.has(g.cell)) return false;
    const now = toGoal.get(g.cell), reach = game.reach(g);
    let options = [...reach.entries()].filter(([i, rr]) => i !== g.cell && !rr.passOnly && toGoal.has(i) && toGoal.get(i) < now && N.canPlace(g.def, game.cells[i], age));
    const suited = options.filter(([i, rr]) => N.stressOf(g.def, game.cells[i]) <= 0 && rr.hurt <= 0);
    if (suited.length) options = suited;
    if (!options.length) return false;
    options.sort((a, b) => toGoal.get(a[0]) - toGoal.get(b[0]));
    return game.move(g, options[0][0], reach);
  }
  function tryScout(g, seat) {
    if (!seat.scouts.has(g.uid) || g.actions <= 0 || N.styleOf(g.def) === "Fixed") return false;
    let goal = seat.scouts.get(g.uid);
    if (goal < 0 || seat.explored.has(goal)) {
      const others = [...seat.scouts.entries()].filter(([u, c]) => u !== g.uid && c >= 0).map(([, c]) => c);
      const hit = reachable(g, Infinity).slice(1).find(([c]) => !seat.explored.has(c) && others.every(o => game.dist(o, c) >= SCOUTS_APART));
      if (!hit) { seat.scouts.delete(g.uid); return false; }
      goal = hit[0]; seat.scouts.set(g.uid, goal);
    }
    if (stepToward(g, goal)) return true;
    seat.scouts.set(g.uid, -1);
    return false;
  }
  function trySettle(g, seat) {
    const st = seat.strategy;
    if (st.settleReach <= 0 || g.actions <= 0 || N.styleOf(g.def) === "Fixed") return false;
    if (!seat.settler || seat.settler.uid !== g.uid) {
      if (seat.settler || seat.scouts.has(g.uid) || !canSpare(seat) || seat.settleLooked === game.turn) return false;
      seat.settleLooked = game.turn; // one search a turn
      const here = canSettle(g, g.cell) ? landforms(g.cell) : -1;
      let best = -1, forms = -1, bs = Infinity;
      for (const [c, s] of reachable(g, st.settleReach)) {
        if (!canSettle(g, c)) continue;
        const f = landforms(c);
        if (f > forms || f === forms && s < bs) { best = c; forms = f; bs = s; }
      }
      if (best < 0 || forms <= here) return false;
      seat.settler = { uid: g.uid, cell: best };
    }
    const site = seat.settler.cell;
    if (!canSettle(g, site)) { seat.settler = null; return false; }
    return site !== g.cell && stepToward(g, site);
  }

  function playSeat(seat) {
    const st = seat.strategy;
    pickScouts(seat);
    if (seat.stats.met === undefined) { // the first turn a rival player's group is in its sight
      const seen = new Set(); for (const g of groupsOf(seat.i)) for (const i of ringOf(g.cell)) seen.add(i);
      if (game.groups.some(o => o.side !== seat.i && o.side !== WILD && seen.has(o.cell))) seat.stats.met = game.turn;
    }
    for (const c of seat.centers) see(seat, c);
    for (const g of groupsOf(seat.i)) see(seat, g.cell);
    for (const g of groupsOf(seat.i)) {
      if (!game.groups.includes(g) || seat.born.get(g.uid) === game.turn) continue;
      let done = false;
      // a guard on its own center doesn't leave it: no moving, raiding, founding, nor attacking from elsewhere
      const holding = st.order.includes("guard") && seat.centers.includes(g.cell);
      for (const step of st.order) {
        if (holding && (step === "raid" || step === "move" || step === "found")) continue;
        if (hurt(g, st) && (step === "raid" || step === "found" || (step === "move" && !starving(g)))) continue; // rest and heal
        switch (step) {
          case "evolve": done = tryEvolve(g, seat); break;
          case "attack": {
            const a = chooseAttack(g, seat);
            if (!a || (holding && a.from !== g.cell)) break;
            if (a.from !== g.cell && !game.move(g, a.from, a.reach)) break;
            done = strike(g, a.tile);
            if (done) seat.stats[a.foe.side === WILD ? "attackWild" : "attackPlayer"]++;
            break;
          }
          case "raid": done = tryRaid(g, seat); break;
          case "guard": done = tryGuard(g, seat); if (done) seat.stats.guard = (seat.stats.guard || 0) + 1; break;
          case "found": done = tryFound(g, seat); break;
          case "reproduce": done = tryReproduce(g, seat); break;
          case "move": done = tryScout(g, seat) || trySettle(g, seat) || tryMarch(g, seat) || tryMove(g, seat, seat.mood.expansion * st.wanderScale * 2, st.explorePull * seat.mood.expansion); if (done) seat.stats.move++; break;
          // "build": bioworks aren't modelled
        }
        if (done) break;
      }
      if (!done) seat.stats.idle++;
      if (game.groups.includes(g)) see(seat, g.cell);
    }
  }

  // AiPlayers.PlayWild: far from every player (WildActiveReach) a wild group only rests, breeds or steps
  // aside; near them it strikes back, hunts its prey, now and then drives off a weak neighbour of a
  // player's, goes for food when hungry, breeds (capped) or now and then roams; never onto a player's land
  const WILD_PER_SPECIES = 6, WILD_TOTAL = 220, WILD_BREED = 0.2, WILD_HUNT = 0.6, WILD_BULLY = 0.25, WILD_WANDER = 0.3, WILD_REACH = 8;
  const lastHit = new Map();
  const barred = i => centers.some(c => game.dist(c.cell, i) <= CENTER_RANGE) || game.groupsAt(i).some(o => o.side !== WILD);
  const isHunter = g => ["Prey", "ForageOrPrey"].includes(N.foodSource(g.def));
  function wildBreed(g, count) {
    if (count.total >= WILD_TOTAL || (count.of.get(g.def.id) || 0) >= WILD_PER_SPECIES || g.hp < 0.6 * g.stats.hp || r() >= WILD_BREED) return false;
    const cells = game.nb[g.cell].filter(n => N.canPlace(g.def, game.cells[n], age) && !barred(n) && game.openTo(n, g) && game.nicheFree(g.def, n));
    if (!cells.length) return false;
    const young = game.add(g.def, cells[Math.floor(r() * cells.length)], WILD);
    if (!game.hasFood(young)) { game.remove(young); return false; }
    young.actions = 0; young.acted = true; g.stationed = false;
    count.total++; count.of.set(g.def.id, (count.of.get(g.def.id) || 0) + 1);
    return true;
  }
  function stepAside(g) {
    if (g.actions <= 0 || N.styleOf(g.def) === "Fixed") return;
    const reach = game.reach(g);
    const steps = game.nb[g.cell].filter(n => { const rr = reach.get(n); return rr && !rr.passOnly && rr.steps === 1 && N.canPlace(g.def, game.cells[n], age) && N.stressOf(g.def, game.cells[n]) <= 0 && !barred(n); });
    if (steps.length) game.move(g, steps[Math.floor(r() * steps.length)], reach);
  }
  function wildMove(g, wander) { // TryMove, never onto a player's land
    if (g.actions <= 0 || N.styleOf(g.def) === "Fixed") return false;
    if (!starving(g) && r() > wander * 0.5) return false;
    const reach = game.reach(g);
    const keep = new Map([...reach].filter(([i, rr]) => i === g.cell || !barred(i)));
    let options = [...keep.entries()].filter(([i, rr]) => i !== g.cell && !rr.passOnly && N.canPlace(g.def, game.cells[i], age));
    const suited = options.filter(([i, rr]) => N.stressOf(g.def, game.cells[i]) <= 0 && rr.hurt <= 0);
    if (suited.length) options = suited;
    if (!options.length) return false;
    let to;
    if (starving(g)) to = options.sort((a, b) => a[1].steps - b[1].steps)[0][0];
    else {
      const sample = options.length > 6 ? options.sort(() => r() - 0.5).slice(0, 6) : options;
      const crowd = i => game.nb[i].reduce((t, n) => t + game.groupsAt(n).filter(o => o !== g && o.side === WILD && o.def.id === g.def.id).length, 0);
      const least = Math.min(...sample.map(([i]) => crowd(i)));
      const spread = sample.filter(([i]) => crowd(i) === least);
      to = spread[Math.floor(r() * spread.length)][0];
    }
    return game.move(g, to, reach);
  }
  function playWild() {
    const wild = groupsOf(WILD);
    const count = { total: wild.length, of: new Map() };
    for (const g of wild) count.of.set(g.def.id, (count.of.get(g.def.id) || 0) + 1);
    const players = game.groups.filter(o => o.side !== WILD);
    for (const g of wild) {
      if (!game.groups.includes(g) || g.acted) continue;
      if (!players.some(o => game.dist(o.cell, g.cell) <= WILD_REACH)) {
        if (!wildBreed(g, count) && (r() < WILD_WANDER * 0.5 || starving(g))) stepAside(g);
        continue;
      }
      let target = -1;
      if (g.attacks > 0) {
        const foes = game.nb[g.cell].map(n => ({ n, foe: game.defender(g, n) })).filter(x => x.foe && x.foe.side !== WILD);
        const fight = x => { const f = game.predict(g, x.foe, false); return f.canFight && !f.flees ? f : null; };
        for (const x of foes) { const f = fight(x); if (f && lastHit.get(g.uid) === x.foe.side && !(f.back >= g.hp && !f.kills)) { target = x.n; break; } }
        if (target < 0 && isHunter(g) && r() < WILD_HUNT) for (const x of foes) { const f = fight(x); if (f && f.eats) { target = x.n; break; } }
        if (target < 0 && r() < WILD_BULLY) for (const x of foes) { const f = fight(x); if (f && (f.kills || (f.dealt >= 2 * f.back && f.back < 0.5 * g.hp))) { target = x.n; break; } }
      }
      if (target >= 0 && strike(g, target)) continue;
      if (starving(g) && wildMove(g, 0)) continue;
      if (wildBreed(g, count)) continue;
      wildMove(g, WILD_WANDER);
    }
  }

  function snapshot() {
    const total = { power: 0, centers: centers.length || 1 };
    const per = seats.map(s => {
      const gs = groupsOf(s.i);
      const power = gs.reduce((t, g) => t + N.power(g.stats) * g.hp / g.stats.hp, 0);
      total.power += power;
      return { groups: gs.length, centers: s.centers.length, ep: Math.round(s.ep), income: income(s), species: new Set(gs.map(g => g.def.id)).size, power };
    });
    per.forEach((p, i) => seats[i].rows.push([game.turn, p.groups, p.centers, p.ep, p.income, p.species, Math.round(p.power)]));
    return { per, total };
  }

  // ----- the turns -----
  let t = 0;
  for (; t < turns; t++) {
    if (t > 0) for (const s of seats) {
      const inc = income(s), up = upkeep(s);
      s.ep += inc - up; s.stats.epEarned += inc; s.stats.upkeep += up;
      settle(s);
    }
    snapshot();
    const order = seats.map(s => s.i);
    for (let k = order.length - 1; k > 0; k--) { const j = Math.floor(r() * (k + 1)); [order[k], order[j]] = [order[j], order[k]]; }
    const hpBefore = new Map(game.groups.map(g => [g.uid, g.hp]));
    for (const i of order) { game.current = i; playSeat(seats[i]); }
    // who got hit this turn: the wild strike back
    for (const g of groupsOf(WILD)) if (g.hp < (hpBefore.get(g.uid) ?? g.hp)) {
      const near = game.nb[g.cell].map(n => game.groupsAt(n).find(o => o.side !== WILD)).find(Boolean);
      if (near) lastHit.set(g.uid, near.side);
    }
    game.current = WILD; playWild();
    for (const g of game.groups) if (!g.acted && !g.fought) g.stationed = true;
    const before = new Map(game.groups.map(g => [g.uid, g]));
    game.turn++;
    game.beginTurn();
    for (const g of before.values()) if (!game.groups.includes(g) && seats[g.side]) seats[g.side].stats.attrition++; // hunger, poison, bad ground
    if (seats.filter(s => groupsOf(s.i).length > 0).length <= 1) { t++; break; }
  }
  const end = snapshot();

  // ----- the result: half the share of the players' animal power, half the share of the centers -----
  const score = end.per.map(p => p.groups === 0 ? 0 : 0.5 * p.power / Math.max(1, end.total.power) + 0.5 * p.centers / end.total.centers);
  const best = Math.max(...score);
  const winner = score.indexOf(best);
  return {
    seed: opts.seed, age, ageName: D.ages[age], turns: t, winner, winnerLabel: seats[winner].label,
    seats: seats.map((s, i) => ({
      seat: i, label: s.label, strategy: s.strategy.name, faction: s.faction, score: +score[i].toFixed(4),
      rank: 1 + score.filter(x => x > score[i]).length, end: end.per[i],
      stats: Object.assign(s.stats, { explored: s.explored.size / (w * h), met: s.stats.met ?? turns + 1 }),
      rows: opts.log ? s.rows : undefined,
    })),
  };
}

module.exports = { playGame, DEFAULT_STRATEGY, withDefaults, FACTIONS, AGES: D.ages, period };
