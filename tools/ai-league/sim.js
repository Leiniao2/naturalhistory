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
//   - founding a habitat center: the group settles (it is gone), more than 3 tiles from any other
//     center, for its birth price (FoundCost)
//   - upkeep (Progression/Upkeep.cs): each group costs 1 + the species before it back to a root of
//     the evolution tree, in flat EP (so over the period factor here) a turn, taken with the income;
//     while EP is below 0 and the income doesn't cover it, the costliest groups die out
//   - raiding: walking onto a rival's center takes it over
//   - wild animals (one more side): strike back, hunt their prey, otherwise stay
// Left out: tree items, bioworks, realm abilities, discoveries, fog, the sky layer, disasters,
// period changes (a game is one period; the league plays every period).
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
  gainPredation: 1.5, gainKill: 1.2, riskBase: 0.5, maxRisk: 1, attackThreshold: 0.15,
  keenWildBase: 0.4, keenWildByAggression: 0.6, keenHuman: 1.1, keenAi: 1, hungryAlwaysHunts: true,
  wanderScale: 0.5,
  // behaviours added by the league (off by default: the old play)
  spendReserve: -1,
  foundReserve: -1,       // >= 0: found without the dice where the range holds foundMinLandforms+ landforms, keeping this much EP
  foundMinLandforms: 2,
  evolveNeedsFood: false,
  restBelow: 0,           // a group under this share of its HP rests to heal: it only breeds, evolves or finishes off a foe
  keenWeakest: 0,         // extra keenness to fight the weakest rival player's groups (by animal power) // only evolve into a species that has food where the group stands   // >= 0: reproduce without the dice roll whenever EP stays at least this after paying
  // "guard" in order: a group on its own center stays to hold it; else it walks onto an unheld own center it can reach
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
      ep: START_POINTS, centers: [], lastBred: new Map(), born: new Map(),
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
      seat.centers.push(c); centers.push({ cell: c, seat: seat.i });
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
        if (st.hungryAlwaysHunts && predation && starving(g)) keen = 1;
        const score = value * keen;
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
    const to = usable.sort((a, b) => strength(b, st) - strength(a, st))[0];
    const cost = to.group === g.def.group ? SMALL_STEP : NEW_GROUP;
    if (seat.ep < cost) return false;
    if (r() > st.evolveBase + st.evolveByMood * seat.mood.evolution) return false;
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

  function tryRaid(g, seat) {
    const st = seat.strategy;
    if (r() > st.raidBase + st.raidByAggression * seat.mood.aggression) return false;
    const reach = game.reach(g);
    let best = null;
    for (const c of centers) {
      if (c.seat === seat.i) continue;
      const rr = reach.get(c.cell);
      if (!rr || rr.passOnly || c.cell === g.cell) continue;
      if (!best || rr.steps < best.steps) best = { c, steps: rr.steps };
    }
    if (!best || !game.move(g, best.c.cell, reach)) return false;
    const old = seats[best.c.seat];
    old.centers = old.centers.filter(x => x !== best.c.cell); old.stats.centersLost++;
    best.c.seat = seat.i; seat.centers.push(best.c.cell); seat.stats.centersTaken++; seat.stats.raid++;
    return true;
  }

  function tryFound(g, seat) {
    const st = seat.strategy;
    if (groupsOf(seat.i).length < st.foundSpareBase + st.foundSparePerCenter * seat.centers.length) return false;
    const cost = birthCost(g);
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

  function tryReproduce(g, seat) {
    const st = seat.strategy;
    const last = seat.lastBred.get(g.uid) ?? -99;
    if (game.turn - last < REPRODUCE_COOLDOWN || (seat.born.get(g.uid) ?? -99) === game.turn) return false;
    const cost = birthCost(g);
    if (seat.ep < cost) return false;
    if (income(seat) - upkeep(seat) - upkeepOf(g.def) <= 0) return false; // the young's upkeep would leave it earning nothing
    const sure = st.spendReserve >= 0 && seat.ep - cost >= st.spendReserve;
    if (!sure && r() > st.reproduceBase + st.reproduceByExpansion * seat.mood.expansion) return false;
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

  // AiPlayers.TryMove: hungry, to the nearest tile with food; else now and then outward
  function tryMove(g, seat, wander) {
    if (g.actions <= 0 || N.styleOf(g.def) === "Fixed") return false;
    const hungry = starving(g);
    if (!hungry && r() > wander * 0.5) return false;
    const reach = game.reach(g);
    let options = [...reach.entries()].filter(([i, rr]) => i !== g.cell && !rr.passOnly);
    const suited = options.filter(([i, rr]) => N.stressOf(g.def, game.cells[i]) <= 0 && rr.hurt <= 0);
    if (suited.length) options = suited;
    if (!options.length) return false;
    let to;
    if (hungry) {
      const fed = options.filter(([i]) => { const s = [g.cell, g.niche]; g.cell = i; g.niche = N.nicheOf(g.def, game.cells[i], age); const f = game.hasFood(g); [g.cell, g.niche] = s; return f; });
      const list = fed.length ? fed : options;
      to = list.sort((a, b) => a[1].steps - b[1].steps)[0][0];
    } else {
      const crowd = i => game.nb[i].reduce((t, n) => t + game.groupsAt(n).filter(o => o !== g && o.side === seat.i).length, 0);
      const least = Math.min(...options.map(([i]) => crowd(i)));
      const spread = options.filter(([i]) => crowd(i) === least);
      to = spread[Math.floor(r() * spread.length)][0];
    }
    return game.move(g, to, reach);
  }

  function playSeat(seat) {
    const st = seat.strategy;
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
          case "move": done = tryMove(g, seat, seat.mood.expansion * st.wanderScale * 2); if (done) seat.stats.move++; break;
          // "build": bioworks aren't modelled
        }
        if (done) break;
      }
      if (!done) seat.stats.idle++;
    }
  }

  // AiPlayers.PlayWild, cut down: strike back, hunt prey next to it
  const lastHit = new Map();
  function playWild() {
    for (const g of groupsOf(WILD)) {
      if (!game.groups.includes(g) || g.attacks <= 0) continue;
      for (const n of game.nb[g.cell]) {
        const foe = game.defender(g, n);
        if (!foe || foe.side === WILD) continue;
        const f = game.predict(g, foe, false);
        if (!f.canFight || f.flees) continue;
        const revenge = lastHit.get(g.uid) === foe.side && !(f.back >= g.hp && !f.kills);
        const hunt = f.eats && r() < 0.6;
        if (revenge || hunt) { strike(g, n); break; }
      }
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
      rank: 1 + score.filter(x => x > score[i]).length, end: end.per[i], stats: s.stats,
      rows: opts.log ? s.rows : undefined,
    })),
  };
}

module.exports = { playGame, DEFAULT_STRATEGY, withDefaults, FACTIONS, AGES: D.ages, period };
