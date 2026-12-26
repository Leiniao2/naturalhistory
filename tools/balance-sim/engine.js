// Balance simulator engine: the game's combat rules, ported from
//   Assets/Scripts/World/CombatStats.cs      species stats, era factor, period balancing
//   Assets/Scripts/World/Combat.cs           Strike / Predict, damage, counterattack, abilities
//   Assets/Scripts/World/ColonyGroup.Stats.cs HP in whole points with the rest carried, BeginTurn
//   Assets/Scripts/World/FoodWeb.cs, Diets.cs, TerrainStress.cs, Niches.cs, Abilities.cs
// Keep in step with those files. Left out: Functions/Behaviors items (TraitBonuses: wild groups
// fight without them), realm abilities, difficulty, EP, reproduction, fog of war, the sky layer.
(function (global) {
  "use strict";
  const D = global.NH_DATA;

  // ---------- tunables (defaults = the game's constants) ----------
  const DEFAULTS = {
    eraGrowth: 1.2,       // CombatStats.EraGrowth
    lineageStep: 1.1,     // CombatStats.LineageStep
    balanceSpread: 0.5,   // CombatStats.BalanceSpread
    balance: true,        // draw each period toward its median (CombatStats.Balanced)
    maxSizeRatio: 10,     // Combat.MaxSizeRatio
    blowShare: 0.3,       // Combat.BlowShare: share of HP a blow between equals takes
    starveLoss: 0.25,     // Diets.StarveLoss
    healPerTurn: 0.1,     // ColonyGroup.HealPerTurn
    stressHarsh: 0.2, stressWater: 0.15, stressOther: 0.1, // TerrainStress
    starvation: true,     // hunger rule on/off
    terrainStress: true,  // unsuited ground rule on/off
    lockUnlockable: false // abilities that need a Function/Behavior count as not yet unlocked
  };
  const P = Object.assign({}, DEFAULTS);

  const AGES = D.ages;
  const SILURIAN = AGES.indexOf("Silurian");
  const JURASSIC = AGES.indexOf("Jurassic");
  const CRETACEOUS = AGES.indexOf("Cretaceous");
  const byId = new Map(D.species.map(s => [s.id, s]));
  const terrainByKind = new Map(D.terrains.map(t => [t.kind, t]));
  const abilityById = new Map(D.abilities.map(a => [a.id, a]));
  const parentsOf = new Map();
  for (const [from, to] of D.links) {
    if (!parentsOf.has(to)) parentsOf.set(to, []);
    parentsOf.get(to).push(from);
  }

  // Per-species raw stat edits (species.json "attack"/"defense"/"hp"/"moves", before the era factor)
  let overrides = {};

  // ---------- numbers ----------
  // C#'s Math.Round / Mathf.RoundToInt: halves go to the even neighbour
  function roundHE(x) {
    const f = Math.floor(x), d = x - f;
    if (Math.abs(d - 0.5) < 1e-6) return f % 2 === 0 ? f : f + 1;
    return Math.round(x);
  }
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  // Combat.Whole: a hair over a whole number doesn't count as the next one
  const whole = a => (a <= 0 ? 0 : Math.ceil(a - 1e-4));

  const gene = (def, id) => def.genes[id] || 0;
  const era = def => Math.pow(P.eraGrowth, def.age);
  const power = s => s.hp * (s.attack + s.defense) * 0.5;

  // ---------- species stats (CombatStats) ----------
  let rawCache = new Map(), statCache = new Map(), bpCache = new Map(), medians = null;

  function invalidate() { rawCache = new Map(); statCache = new Map(); bpCache = new Map(); medians = null; paces = null; abilityCache = new Map(); }

  function field(def, k) {
    const o = overrides[def.id];
    if (o && o[k] > 0) return o[k];
    return def[k] > 0 ? def[k] : 0;
  }

  function raw(def) {
    let r = rawCache.get(def.id);
    if (r) return r;
    const diet = { Carnivore: 2.5, Omnivore: 1.5, Scavenger: 1.5, Parasite: 1, Herbivore: 1 }[def.diet] || 0;
    const bulk = Math.log10(Math.max(def.sizeCm, 0.001) / 10);
    const attack = 1 + diet + 2.5 * gene(def, "carnivory") + gene(def, "electroreception") + clamp(0.5 * bulk, 0, 1.5);
    const sessile = def.style === "Fixed";
    const defense = 1.5 + 3.5 * gene(def, "armor_thickness") + 1.5 * gene(def, "group_defense") + gene(def, "camouflage")
      + 0.5 * gene(def, "burrowing") + (sessile ? 1 : 0) + (def.diet === "Herbivore" ? 1 : 0) + clamp(0.7 * bulk, 0, 2);
    const hp = 4 + 3 * gene(def, "regeneration") + 1.5 * Math.log10(Math.max(def.sizeCm, 0.001) + 1);
    let moves = ({ Fixed: 1, Drift: 1, Float: 1, Soar: 3, "": 1 })[def.style];
    if (moves === undefined) moves = 2;
    const speed = Math.max(gene(def, "land_speed"), gene(def, "swimming_speed"), gene(def, "flight_capability"));
    if (moves > 1 && speed >= 0.7) moves++;
    const e = era(def);
    const scaled = (v, lo, hi) => Math.max(1, roundHE(clamp(roundHE(v), lo, hi) * e));
    const fa = field(def, "attack"), fd = field(def, "defense"), fh = field(def, "hp"), fm = field(def, "moves");
    r = {
      attack: scaled(fa || attack, 1, 10),
      defense: scaled(fd || defense, 1, 10),
      hp: scaled(fh || hp, 3, 15),
      moves: fm || clamp(moves, 1, 4),
      // what the formula alone gives, before the era factor (for the edit panel)
      formula: { attack: roundHE(clamp(roundHE(attack), 1, 10)), defense: roundHE(clamp(roundHE(defense), 1, 10)), hp: roundHE(clamp(roundHE(hp), 3, 15)), moves: clamp(moves, 1, 4) },
    };
    rawCache.set(def.id, r);
    return r;
  }

  function medianOf(age) {
    if (!medians) {
      medians = new Map();
      const groups = new Map();
      for (const d of D.species) {
        if (!groups.has(d.age)) groups.set(d.age, []);
        groups.get(d.age).push(power(raw(d)));
      }
      for (const [a, ps] of groups) {
        ps.sort((x, y) => x - y);
        const n = ps.length;
        medians.set(a, n % 2 ? ps[n >> 1] : 0.5 * (ps[n / 2 - 1] + ps[n / 2]));
      }
    }
    return medians.get(age) || 0;
  }

  // CombatStats.Pace: 1 / the median attack / defense of the period's species that move about
  let paces = null;
  function paceOf(age) {
    if (!paces) {
      paces = new Map();
      const groups = new Map();
      for (const d of D.species) {
        if (!d.style || ["Fixed", "Drift", "Float"].includes(d.style)) continue;
        if (!groups.has(d.age)) groups.set(d.age, []);
        const r = raw(d);
        groups.get(d.age).push(r.attack / Math.max(1, r.defense));
      }
      for (const [a, xs] of groups) {
        xs.sort((x, y) => x - y);
        const n = xs.length;
        paces.set(a, 1 / Math.max(0.1, n % 2 ? xs[n >> 1] : 0.5 * (xs[n / 2 - 1] + xs[n / 2])));
      }
    }
    return paces.get(age) || 1;
  }

  function balancedPower(def, visiting) {
    if (bpCache.has(def.id)) return bpCache.get(def.id);
    const own = power(raw(def));
    const median = medianOf(def.age);
    let p = median > 0 ? median * Math.pow(own / median, P.balanceSpread) : own;
    visiting.add(def.id);
    for (const pid of parentsOf.get(def.id) || []) {
      const parent = byId.get(pid);
      if (parent && !visiting.has(pid)) p = Math.max(p, balancedPower(parent, visiting) * P.lineageStep);
    }
    visiting.delete(def.id);
    bpCache.set(def.id, p);
    return p;
  }

  const inProgress = new Set();
  function statsOf(def) {
    let s = statCache.get(def.id);
    if (s) return s;
    const r = raw(def);
    if (!P.balance) {
      s = { attack: r.attack, defense: r.defense, hp: r.hp, moves: r.moves };
      statCache.set(def.id, s);
      return s;
    }
    const k = Math.sqrt(balancedPower(def, new Set()) / Math.max(0.01, power(r)));
    s = {
      attack: Math.max(1, roundHE(r.attack * k)),
      defense: Math.max(1, roundHE(r.defense * k)),
      hp: Math.max(1, roundHE(r.hp * k)),
      moves: r.moves,
    };
    inProgress.add(def.id);
    let ancestors = 0;
    for (const pid of parentsOf.get(def.id) || []) {
      const parent = byId.get(pid);
      if (parent && !inProgress.has(pid)) ancestors = Math.max(ancestors, power(statsOf(parent)));
    }
    inProgress.delete(def.id);
    while (power(s) <= ancestors) s.hp++;
    statCache.set(def.id, s);
    return s;
  }

  // ---------- abilities (Abilities.Of) ----------
  let abilityCache = new Map();
  function abilitiesOf(def) {
    let list = abilityCache.get(def.id);
    if (list) return list;
    list = D.abilities.filter(a => a.species.includes(def.id) || a.groups.includes(def.group || "")
      || (def.tags.length && a.tags.some(t => def.tags.includes(t)))
      || (a.gene && gene(def, a.gene) >= a.minGene)).map(a => a.id);
    abilityCache.set(def.id, list);
    return list;
  }
  function has(g, id) {
    if (!g.abil.has(id)) return false;
    return !(P.lockUnlockable && abilityById.get(id).unlock);
  }

  // ---------- terrain, layers, food (Niches, ColonyGroup.CanEnter, FoodWeb, TerrainStress) ----------
  const SOIL = new Set(["annelid", "early bilaterian"]);
  const SEAFLOOR = new Set(["trilobite", "arthropod", "lobopodian", "proarticulate", "stem mollusc", "rangeomorph", "trilobozoan",
    "tubular animal", "parvancorinomorph", "king crab", "spiny lobster", "horseshoe crab", "prawn"]);
  const isWaterKind = k => k === "SaltWater" || k === "FreshWater";
  const styleOf = def => def.style || "Drift";
  const livesOnlyInWater = def => def.habitats.length > 0 && def.habitats.every(isWaterKind);
  const livesOnLand = def => def.habitats.some(h => !isWaterKind(h));
  const livesOnMountains = def => def.habitats.includes("Mountain");
  const isFlyer = def => def.tags.some(t => t.toLowerCase() === "flyer") || ["Soar", "Swarm"].includes(styleOf(def)) || gene(def, "flight_capability") >= 0.4;
  const isPollinator = def => def.tags.some(t => t.toLowerCase() === "pollinator") || gene(def, "nectar_feeding") >= 0.5;
  const onSeabed = def => livesOnlyInWater(def) && (styleOf(def) === "Fixed" || SOIL.has((def.group || "").toLowerCase()) || SEAFLOOR.has((def.group || "").toLowerCase()));
  function mainDiet(def) {
    const d = def.diet === "Omnivore" && def.mainDiet ? def.mainDiet : def.diet;
    if (d === "Herbivore" || d === "Omnivore") return "Herbivore";
    if (d === "Scavenger" || d === "Detritivore") return "Scavenger";
    return "Carnivore";
  }

  // The niche a species takes on a tile (Niches.Of); pollinators and grazers wherever the period has them
  function nicheOf(def, cell, age) {
    const water = isWaterKind(cell.kind);
    if (cell.kind === "Mountain") return "Summit";
    const style = styleOf(def);
    if (water) {
      if (style === "Float" || (isFlyer(def) && style !== "Swim")) return "SeaSurface";
      if (def.sizeCm < 1) return "Plankton";
      if (def.diet === "Filter feeder") return "FilterFeeder";
      if (mainDiet(def) === "Herbivore" && age >= JURASSIC) return "Grazer";
      if (onSeabed(def) || SOIL.has((def.group || "").toLowerCase()) || ["Scavenger", "Herbivore"].includes(mainDiet(def))) return "Benthic";
      return "Predator";
    }
    if (SOIL.has((def.group || "").toLowerCase())) return "Underground";
    if (def.sizeCm < 1) return "Microbe";
    if (isPollinator(def) && age >= CRETACEOUS) return "Pollinator";
    return mainDiet(def);
  }
  const NICHE_LAYER = { Underground: "under", Plankton: "under", FilterFeeder: "under", Predator: "under", Benthic: "under", Grazer: "under", Summit: "sky", Air: "sky" };
  const layerOfNiche = n => NICHE_LAYER[n] || "surface";

  function fitsHabitat(def, cell, age) {
    if (cell.kind === "Mountain" && !livesOnMountains(def)) return false;
    if (!isWaterKind(cell.kind) && age < SILURIAN) return false;
    return def.habitats.includes(cell.kind);
  }
  function canEnter(def, cell, age) {
    if (!isWaterKind(cell.kind) && age < SILURIAN) return false; // before the Silurian all life is in the water
    if (cell.kind === "Mountain" && !livesOnMountains(def)) return false;
    const w = isWaterKind(cell.kind);
    switch (styleOf(def)) {
      case "Ground": return !w;
      case "Swim": case "Float": return w;
      case "Drift": return w || livesOnLand(def);
      case "Soar": case "Swarm": return true;
      default: return false; // Fixed
    }
  }
  function canPlace(def, cell, age) {
    if (styleOf(def) === "Fixed") return fitsHabitat(def, cell, age);
    return canEnter(def, cell, age);
  }
  function stressOf(def, cell) {
    if (!P.terrainStress || cell.kind === "Mountain" || def.habitats.includes(cell.kind)) return 0;
    if (isWaterKind(cell.kind)) return P.stressWater;
    return ["IceSheet", "Desert", "Tundra"].includes(cell.kind) ? P.stressHarsh : P.stressOther;
  }

  function foodSource(def) {
    switch (def.diet) {
      case "Carnivore": return "Prey";
      case "Omnivore": return "ForageOrPrey";
      case "Scavenger": return "Carrion";
      case "Parasite": return "Host";
      default: return "Forage";
    }
  }
  const isAnimal = def => def.kingdom === "Animalia" || def.kingdom === "Protista";
  const tokenMatches = (tok, def) => tok.toLowerCase() === def.id.toLowerCase() || tok.toLowerCase() === (def.group || "").toLowerCase();
  // FoodWeb.IsPrey: on the prey list (species id, species group or clade tag) and no bigger than
  // the hunter can take (FoodWeb.MaxPreySize), nothing else
  function listed(hunter, other) {
    if (!other || other.id === hunter.id || !isAnimal(other)) return false;
    return hunter.prey.some(p => tokenMatches(p, other) || (other.clades || []).includes(p.toLowerCase()));
  }
  function preyShare(prey) { // FoodWeb.PreyShare
    const c = prey.clades || [];
    if (c.includes("mammal")) return 1.5;
    if (c.includes("tetrapod")) return 1;
    if (c.includes("vertebrate") || c.includes("fish")) return 0.5;
    if (c.includes("worm") || (prey.group || "").toLowerCase() === "annelid") return 2;
    return 1;
  }
  function hunterReach(hunter) { // FoodWeb.HunterReach
    let k = Math.max(1, hunter.preyReach || 0);
    for (const a of abilitiesOf(hunter))
      k = Math.max(k, a === "swarm" ? 10 : a === "pack_hunting" || a === "sticky_web" ? 2
        : a === "venom" || a === "stinging_cells" || a === "constriction" ? 1.5 : 1);
    return k;
  }
  const maxPreySize = (hunter, prey) => styleOf(prey) === "Fixed" ? Infinity // grazed, not swallowed
    : Math.max(hunter.sizeCm, 0.0001) * preyShare(prey) * hunterReach(hunter);
  function isPrey(hunter, other) {
    return listed(hunter, other) && other.sizeCm <= maxPreySize(hunter, other);
  }

  // FoodWeb.IsHost: on the parasite's host list (species id, species group or clade tag)
  function isHost(parasite, other) {
    if (!other || other.id === parasite.id) return false;
    return parasite.hosts.some(h => tokenMatches(h, other) || (other.clades || []).includes(h.toLowerCase()));
  }
  const HOST_SHARE = 0.1; // Combat.HostShare

  // ---------- the map ----------
  // Hex grid, pointy tops, odd rows shifted right ("odd-r"); no wrap
  const NB_EVEN = [[1, 0], [-1, 0], [0, -1], [-1, -1], [0, 1], [-1, 1]];
  const NB_ODD = [[1, 0], [-1, 0], [1, -1], [0, -1], [1, 1], [0, 1]];

  class Game {
    constructor(w, h, age, kinds) {
      this.w = w; this.h = h; this.age = age;
      this.cells = [];
      for (let r = 0; r < h; r++) for (let q = 0; q < w; q++)
        this.cells.push({ i: r * w + q, q, r, kind: kinds ? kinds[r * w + q] : "Plain" });
      this.nb = this.cells.map(c => (c.r % 2 ? NB_ODD : NB_EVEN)
        .map(([dq, dr]) => [c.q + dq, c.r + dr]).filter(([q, r]) => q >= 0 && q < w && r >= 0 && r < h).map(([q, r]) => r * w + q));
      this.groups = [];
      this.turn = 1;
      this.sides = 2;
      this.first = 0;      // who moves first each turn
      this.current = 0;    // whose phase it is
      this.log = [];
      this.nextUid = 1;
      this.over = false;
      this.winner = null;
      this.inked = new Map();   // tile -> last turn it stays blacked out (Ink)
      this.inkUsed = new Map(); // group uid -> turn it last inked
      this.openWater = false;   // duels: an inker always has somewhere to slip away to
    }

    // ----- groups -----
    add(def, cellIndex, side) {
      const cell = this.cells[cellIndex];
      const stats = statsOf(def);
      const g = {
        uid: this.nextUid++, def, side, cell: cellIndex,
        stats: { ...stats }, abil: new Set(abilitiesOf(def)),
        hp: stats.hp, carry: 0, actions: 0, attacks: 1, poisonTurns: 0, poisonPer: 0, held: 0,
        limbShed: false, acted: false, fought: false, stationed: false,
        niche: nicheOf(def, cell, this.age),
      };
      g.actions = this.maxActions(g);
      this.groups.push(g);
      return g;
    }
    maxActions(g) { return Math.min(g.stats.moves, 5) + (has(g, "sprint") ? 1 : 0); }
    groupsAt(i) { return this.groups.filter(g => g.cell === i); }
    layer(g) { return layerOfNiche(g.niche); }
    // One side a tile (SpeciesColonies.OpenTo): no other side there, or only groups g takes over
    openTo(i, g, side = g.side) {
      return this.groupsAt(i).every(o => o === g || o.side === side || (g.def && this.sizeRatio(g, o) > P.maxSizeRatio));
    }
    takeOver(g) {
      for (const o of this.groupsAt(g.cell)) if (o !== g && o.side !== g.side && this.sizeRatio(g, o) > P.maxSizeRatio) {
        this.say(`${this.name(o)} 体型太小，归入${["红", "蓝", "绿", "黄"][g.side]}方`); o.side = g.side;
      }
    }
    hidden(i) { return this.inked.has(i) && this.turn <= this.inked.get(i); }
    nicheFree(def, i, except) {
      const n = nicheOf(def, this.cells[i], this.age);
      return !this.groups.some(g => g !== except && g.cell === i && g.niche === n);
    }
    remove(g) {
      const k = this.groups.indexOf(g);
      if (k >= 0) this.groups.splice(k, 1);
    }

    // HP in whole points, rounded to the nearest with the rest carried (ColonyGroup.Loss / Gain)
    change(g, amount, keep) {
      const exact = amount + g.carry;
      const w = Math.floor(exact + 0.5);
      if (keep) g.carry = exact - w;
      return w;
    }
    loss(g, a, keep = true) { return a <= 0 ? 0 : Math.max(0, -this.change(g, -a, keep)); }
    gain(g, a, keep = true) { return a <= 0 ? 0 : Math.max(0, this.change(g, a, keep)); }
    setHp(g, v) { g.hp = v > 0 ? whole(v) : v; }

    foes(a, b) { return a !== b && a.side !== b.side; }
    sizeRatio(a, b) { return Math.max(a.def.sizeCm, 0.0001) / Math.max(b.def.sizeCm, 0.0001); }
    sizesMatch(a, b) { const r = this.sizeRatio(a, b); return r <= P.maxSizeRatio && r >= 1 / P.maxSizeRatio; }
    overwhelms(a, b) { return this.sizeRatio(a, b) < 1 && (has(a, "swarm") || has(a, "blood_feeding")); }
    canFight(a, b) { return this.sizesMatch(a, b) || this.overwhelms(a, b) || this.swallows(a, b) || this.parasitizes(a, b); }
    parasitizes(a, b) { return a.def.diet === "Parasite" && isHost(a.def, b.def); }
    blowRatio(a, b) { const r = this.sizeRatio(a, b); return this.parasitizes(a, b) || this.parasitizes(b, a) ? clamp(r, 1 / P.maxSizeRatio, P.maxSizeRatio) : r; }
    isPredation(a, b) { return isPrey(a.def, b.def); }
    unswallowable(g, crush) { return !crush && (has(g, "spines") || has(g, "roll_up") || has(g, "shell_retreat")); }
    swallows(a, b) { return this.isPredation(a, b) && !this.unswallowable(b, has(a, "crushing_bite")); }

    // Ink: the free neighbouring tile it would slip away to (true in open-water duels), or null
    escapeTile(g, a) {
      if (!has(g, "ink_cloud") || styleOf(g.def) === "Fixed" || this.inkUsed.get(g.uid) === this.turn) return null;
      if (this.openWater) return true;
      let best = null, bestScore = Infinity;
      for (const n of this.nb[g.cell]) {
        if (n === a.cell || this.hidden(n) || !canEnter(g.def, this.cells[n], this.age)) continue;
        if (!this.openTo(n, g) || !this.nicheFree(g.def, n, g)) continue;
        const hurt = whole(g.stats.hp * stressOf(g.def, this.cells[n]));
        if (hurt >= g.hp) continue;
        const da = this.dist(n, a.cell), score = hurt * 100 - da;
        if (score < bestScore) { bestScore = score; best = n; }
      }
      return best;
    }
    dist(i, j) { const a = this.cells[i], b = this.cells[j]; const ax = a.q - (a.r - (a.r & 1)) / 2, bx = b.q - (b.r - (b.r & 1)) / 2; const dx = ax - bx, dz = a.r - b.r; return Math.max(Math.abs(dx), Math.abs(dz), Math.abs(-dx - dz)); }
    escape(g, a) {
      const to = this.escapeTile(g, a);
      if (to == null) return false;
      this.inkUsed.set(g.uid, this.turn);
      if (to === true) return true;
      const from = g.cell;
      const hurt = whole(g.stats.hp * stressOf(g.def, this.cells[to]));
      if (hurt) this.setHp(g, g.hp - hurt);
      g.cell = to; g.niche = nicheOf(g.def, this.cells[to], this.age);
      this.takeOver(g);
      this.inked.set(from, this.turn + 1);
      return true;
    }

    // The biggest foreign group in the attacker's layer on the tile
    defender(attacker, i) {
      if (this.hidden(i)) return null;
      // a parasite goes for its biggest host there, in any layer
      const host = this.groupsAt(i).filter(g => this.foes(attacker, g) && this.parasitizes(attacker, g)).sort((x, y) => y.def.sizeCm - x.def.sizeCm)[0];
      if (host) return host;
      const layer = this.layer(attacker);
      return this.groupsAt(i).filter(g => this.foes(attacker, g) && this.layer(g) === layer)
        .sort((x, y) => y.def.sizeCm - x.def.sizeCm)[0] || null;
    }
    friendNear(g, at, except) {
      for (const t of [at, ...this.nb[at]])
        for (const o of this.groupsAt(t)) if (o !== g && o !== except && o.side === g.side) return true;
      return false;
    }
    damage(from, to) { return from.stats.attack / Math.max(1, to.stats.defense) * era(from.def) * this.blowRatio(from, to) * this.fightScale(from, to); }
    backDamage(d, a) { return d.stats.defense / Math.max(1, a.stats.attack) * era(d.def) * this.blowRatio(d, a) * this.fightScale(d, a); }
    // Combat.FightScale: the same both ways, so it sets how many blows a fight takes, not who wins
    fightScale(a, b) {
      return P.blowShare * Math.sqrt(Math.max(1, a.stats.hp) * Math.max(1, b.stats.hp) * paceOf(a.def.age) * paceOf(b.def.age) / (era(a.def) * era(b.def)));
    }

    // Combat.Predict: what an attack would do, with no chance in it. moved: it gets there by moving first
    predict(a, d, moved) {
      const f = { canFight: false, eats: false, ambush: false, flees: false, dealt: 0, back: 0, kills: false };
      const overwhelm = !this.sizesMatch(a, d) && this.overwhelms(a, d);
      f.canFight = this.canFight(a, d);
      if (!f.canFight) return f;
      if (this.escapeTile(d, a) != null) { f.flees = true; return f; }
      if (this.swallows(a, d)) { f.eats = true; f.kills = true; f.dealt = Math.max(0, d.hp); return f; }
      const acted = a.acted || moved;
      let dealt = this.damage(a, d);
      if (overwhelm) dealt = Math.max(dealt, 0.1 * d.stats.hp);
      if (this.parasitizes(a, d)) dealt = Math.max(dealt, HOST_SHARE * d.stats.hp);
      if (has(a, "electric_shock")) dealt *= 1.5;
      if (has(a, "pack_hunting") && this.friendNear(a, d.cell, d)) dealt *= 1.5;
      if (has(a, "charge") && acted) dealt *= 1.5;
      dealt = this.loss(d, dealt * this.guard(a, d), false); // no floor: protection has no cap
      f.dealt = dealt;
      let hurt = 0;
      if (has(d, "stinging_cells")) hurt += 0.25 * dealt;
      if (has(d, "spines")) hurt += 0.33 * dealt;
      if (has(d, "chemical_spray")) hurt += 0.1 * a.stats.hp;
      if (dealt >= d.hp) { f.kills = true; f.back = this.loss(a, hurt, false); return f; }
      f.ambush = this.ambushes(a, d) && !acted && !has(d, "vigilance");
      const back = f.ambush || this.parasitizes(a, d) ? 0 : this.backDamage(d, a) * (has(d, "tail_weapon") ? 2 : 1);
      f.back = this.loss(a, back + hurt, false);
      return f;
    }

    // Combat.Cloaked / SeesThrough: the camouflage ability on ground of its own habitats makes its
    // attacks ambushes, unless the defender has echolocation or electroreception (items left out)
    cloaked(g) { return has(g, "camouflage") && fitsHabitat(g.def, this.cells[g.cell], this.age); }
    ambushes(a, d) { return has(a, "ambush") || (this.cloaked(a) && !has(d, "echolocation") && !has(d, "electroreception")); }

    guard(a, d, notes) {
      const crush = has(a, "crushing_bite");
      let g = 1;
      const n = s => notes && notes.push(s);
      if (has(d, "burrow") && !has(a, "electroreception")) { g *= 0.5; n("钻进洞穴"); }
      if (has(d, "shell_retreat") && !crush) { g *= 0.5; n("缩进壳里"); }
      else if (has(d, "roll_up") && !crush) { g *= 0.6; n("蜷成一团"); }
      if ((has(d, "herding") || has(d, "schooling")) && this.friendNear(d, d.cell, a)) { g *= 0.7; n("群体防御"); }
      if (crush && (has(d, "shell_retreat") || has(d, "roll_up"))) n("咬碎防御");
      return g;
    }

    poison(g, per, turns) { g.poisonPer = Math.max(g.poisonPer, per); g.poisonTurns = Math.max(g.poisonTurns, turns); }
    hold(g) { g.held = Math.max(g.held, 1); }

    say(msg, kind = "") { this.log.push({ turn: this.turn, side: this.current, msg, kind }); }
    name(g) { return `${["红", "蓝", "绿", "黄"][g.side]}·${g.def.zh}`; }

    // Combat.Strike: attacker's blow lands on tile i
    strike(a, i) {
      const d = this.defender(a, i);
      if (!d) return null;
      const A = this.name(a), Dn = this.name(d);
      const res = { attacker: a, defender: d, dealt: 0, back: 0, killed: false, died: false, ate: false };
      const overwhelm = !this.sizesMatch(a, d) && this.overwhelms(a, d);
      this.spendAttack(a);
      if (!this.canFight(a, d)) { this.say(`${A} 与 ${Dn} 体型相差超过 ${P.maxSizeRatio} 倍，无法交战`); return res; }
      if (this.escape(d, a)) { res.fled = true; this.say(`${A} 攻击 ${Dn}，对方喷出墨汁逃走了`); return res; }
      const notes = [];
      const crush = has(a, "crushing_bite");
      const predation = this.isPredation(a, d);
      if (predation) {
        if (!this.unswallowable(d, crush)) {
          const gained = Math.max(0, d.hp);
          a.hp = Math.min(a.stats.hp, a.hp + this.gain(a, gained));
          this.remove(d);
          res.ate = res.killed = true; res.dealt = gained;
          this.say(`${A} 捕食了 ${Dn}（+${gained} HP）`, "kill");
          return res;
        }
        notes.push("猎物无法整个吞下");
      }
      let dealt = this.damage(a, d);
      if (overwhelm) dealt = Math.max(dealt, 0.1 * d.stats.hp);
      if (this.parasitizes(a, d)) { dealt = Math.max(dealt, HOST_SHARE * d.stats.hp); notes.push("吸取宿主养分"); }
      if (has(a, "electric_shock")) dealt *= 1.5;
      if (has(a, "pack_hunting") && this.friendNear(a, d.cell, d)) { dealt *= 1.5; notes.push("群猎"); }
      if (has(a, "charge") && a.acted) { dealt *= 1.5; notes.push("冲锋"); }
      dealt = this.loss(d, dealt * this.guard(a, d, notes)); // no floor: protection has no cap
      this.setHp(d, d.hp - dealt);
      res.dealt = dealt;
      if (d.hp <= 0 && !d.limbShed && has(d, "autotomy")) { d.hp = 1; d.limbShed = true; notes.push(`${d.def.zh} 断肢逃生`); }
      if (has(a, "blood_feeding")) { a.hp = Math.min(a.stats.hp, a.hp + this.gain(a, 0.5 * dealt)); notes.push("吸血回复"); }
      if (has(a, "trample")) this.trample(a, d, 0.5 * dealt, notes);

      let hurt = 0;
      if (!predation && has(d, "poisonous")) { this.poison(a, 0.2 * a.stats.hp, 2); notes.push(`${a.def.zh} 中毒`); }
      if (has(d, "stinging_cells")) { hurt += 0.25 * dealt; notes.push("被刺细胞蛰伤"); }
      if (has(d, "spines")) { hurt += 0.33 * dealt; notes.push("被棘刺扎伤"); }
      if (has(d, "chemical_spray")) { hurt += 0.1 * a.stats.hp; this.hold(a); notes.push("被化学喷雾击中，下回合无法行动"); }

      const tail = () => (notes.length ? `（${notes.join("；")}）` : "");
      if (d.hp <= 0) {
        this.remove(d);
        const lost = this.loss(a, hurt);
        this.setHp(a, a.hp - lost);
        res.killed = true; res.back = lost;
        if (a.hp <= 0) { this.remove(a); res.died = true; notes.push(`${a.def.zh} 伤重而亡`); }
        this.say(`${A} 攻击 ${Dn}，造成 ${dealt} 伤害并将其消灭${tail()}`, "kill");
        return res;
      }
      if (has(a, "venom")) { this.poison(d, 0.2 * d.stats.hp, 2); notes.push(`${d.def.zh} 中毒`); }
      else if (has(a, "stinging_cells")) { this.poison(d, 0.25 * d.stats.hp, 1); notes.push(`${d.def.zh} 中毒`); }
      if (has(a, "disease")) { this.poison(d, 0.1 * d.stats.hp, 3); notes.push(`${d.def.zh} 被感染`); }
      if (has(a, "electric_shock")) { this.hold(d); notes.push(`${d.def.zh} 被电晕`); }
      else if (has(a, "sticky_web")) { this.hold(d); notes.push(`${d.def.zh} 被蛛网缠住`); }
      else if (has(a, "constriction")) { this.hold(d); notes.push(`${d.def.zh} 被缠绕`); }

      let ambush = this.ambushes(a, d) && !a.acted;
      if (ambush && has(d, "vigilance")) { ambush = false; notes.push("伏击被识破"); }
      const back = ambush || this.parasitizes(a, d) ? 0 : this.backDamage(d, a) * (has(d, "tail_weapon") ? 2 : 1);
      if (ambush) notes.push("伏击：无反击");
      else if (has(d, "tail_weapon")) notes.push("尾锤反击");
      const lost = this.loss(a, back + hurt);
      this.setHp(a, a.hp - lost);
      res.back = lost;
      if (a.hp <= 0) {
        this.remove(a); res.died = true;
        this.say(`${A} 攻击 ${Dn}（${dealt} 伤害），却被反击消灭${tail()}`, "kill");
        return res;
      }
      this.say(`${A} 攻击 ${Dn}：造成 ${dealt}，反受 ${lost}${tail()}`);
      return res;
    }

    trample(a, d, dmg, notes) {
      const other = this.groupsAt(d.cell).find(g => g !== d && this.foes(a, g) && this.layer(g) === this.layer(a));
      if (!other) return;
      dmg = this.loss(other, dmg);
      this.setHp(other, other.hp - dmg);
      if (other.hp > 0) { notes.push(`${other.def.zh} 被践踏（${dmg}）`); return; }
      this.remove(other);
      notes.push(`${other.def.zh} 被践踏致死`);
    }

    spendAttack(g) { g.fought = true; g.stationed = false; g.attacks = 0; g.actions = 0; }
    canStrike(g) { return g.attacks > 0 && g.actions > 0; }

    // ----- movement -----
    // Tiles the group can reach this turn: Dijkstra on actions (one a tile), HP lost on unsuited ground
    reach(g) {
      const res = new Map();
      if (styleOf(g.def) === "Fixed") { res.set(g.cell, { steps: 0, hurt: 0, prev: -1 }); return res; }
      res.set(g.cell, { steps: 0, hurt: 0, prev: -1 });
      const queue = [g.cell];
      while (queue.length) {
        const c = queue.shift();
        const cur = res.get(c);
        if (cur.steps >= g.actions) continue;
        for (const n of this.nb[c]) {
          const cell = this.cells[n];
          if (!canEnter(g.def, cell, this.age)) continue;
          const nicheN = nicheOf(g.def, cell, this.age);
          const layerN = layerOfNiche(nicheN);
          // a foe's tile is a target, not a way through; another side's tile is closed unless it takes them over
          if (this.groups.some(o => o.cell === n && this.foes(g, o) && this.layer(o) === layerN && this.canFight(g, o))) continue;
          if (!this.openTo(n, g)) continue;
          const hurt = cur.hurt + whole(g.stats.hp * stressOf(g.def, cell));
          if (hurt >= g.hp) continue;
          const steps = cur.steps + 1;
          const old = res.get(n);
          if (!old || steps < old.steps || (steps === old.steps && hurt < old.hurt)) {
            res.set(n, { steps, hurt, prev: c });
            queue.push(n);
          }
        }
      }
      // can only stop where its niche is free
      for (const [i] of res) if (i !== g.cell && !this.nicheFree(g.def, i, g)) res.get(i).passOnly = true;
      return res;
    }

    move(g, to, reach) {
      reach = reach || this.reach(g);
      const r = reach.get(to);
      if (!r || r.passOnly || to === g.cell) return false;
      g.actions = Math.max(0, g.actions - r.steps);
      g.acted = true; g.stationed = false;
      if (r.hurt > 0) this.setHp(g, g.hp - r.hurt);
      g.cell = to;
      g.niche = nicheOf(g.def, this.cells[to], this.age);
      this.takeOver(g);
      return true;
    }

    // Attack targets for g: adjacent tiles holding a foe in g's layer (from where it stands)
    targetsFrom(g, from) {
      const niche = nicheOf(g.def, this.cells[from], this.age), layer = layerOfNiche(niche);
      const out = [];
      for (const n of this.nb[from]) {
        if (this.hidden(n)) continue;
        const host = this.groupsAt(n).filter(o => this.foes(g, o) && this.parasitizes(g, o)).sort((x, y) => y.def.sizeCm - x.def.sizeCm)[0];
        if (host) { out.push({ tile: n, def: host }); continue; }
        const d = this.groupsAt(n).filter(o => this.foes(g, o) && this.layer(o) === layer).sort((x, y) => y.def.sizeCm - x.def.sizeCm)[0];
        if (d) out.push({ tile: n, def: d });
      }
      return out;
    }

    // ----- turns -----
    hasFood(g) {
      const src = foodSource(g.def);
      const near = test => [g.cell, ...this.nb[g.cell]].some(t => this.groupsAt(t).some(o => o !== g && test(o.def)));
      const fits = fitsHabitat(g.def, this.cells[g.cell], this.age);
      switch (src) {
        case "Forage": return fits;
        case "ForageOrPrey": return fits || near(d => isPrey(g.def, d));
        case "Prey": return near(d => isPrey(g.def, d));
        case "Carrion": return near(isAnimal);
        case "Host": return near(d => isHost(g.def, d));
      }
      return true;
    }

    // Combat.BeginTurn + ColonyGroup.BeginTurn, for every group
    beginTurn() {
      for (const g of [...this.groups]) {
        const fed = !P.starvation || this.hasFood(g);
        const poisoned = g.poisonTurns > 0;
        const rested = g.stationed && !g.acted && !g.fought;
        g.actions = this.maxActions(g); g.attacks = 1; g.acted = false; g.fought = false;
        if (g.held > 0) { g.held--; g.actions = 0; g.attacks = 0; }
        const heal = rested ? P.healPerTurn * (has(g, "regeneration") ? 2 : 1) : 0;
        if (!fed && !has(g, "dormancy")) this.setHp(g, g.hp - this.loss(g, g.stats.hp * P.starveLoss * (has(g, "blubber") ? 0.5 : 1)));
        else if (g.poisonTurns === 0 && g.hp < g.stats.hp) g.hp = Math.min(g.stats.hp, g.hp + this.gain(g, g.stats.hp * heal));
        if (g.poisonTurns > 0) {
          this.setHp(g, g.hp - this.loss(g, g.poisonPer));
          if (--g.poisonTurns === 0) g.poisonPer = 0;
        }
        const unsuited = whole(g.stats.hp * stressOf(g.def, this.cells[g.cell]));
        if (unsuited > 0 && g.hp > 0) this.setHp(g, g.hp - unsuited);
        if (g.hp > 0) continue;
        this.remove(g);
        this.say(`${this.name(g)} ${fed && poisoned ? "毒发身亡" : fed ? "因不适宜的地形死亡" : "饿死（本格及相邻格没有食物）"}`, "kill");
      }
    }

    sidesAlive() { return [...new Set(this.groups.map(g => g.side))]; }

    // Ends the current side's phase; after the last side, a new turn begins
    endPhase() {
      for (const g of this.groups) if (g.side === this.current && !g.acted && !g.fought) g.stationed = true;
      this.current = (this.current + 1) % this.sides;
      if (this.current === this.first) {
        this.turn++;
        this.beginTurn();
      }
      this.checkOver();
    }

    checkOver(maxTurns) {
      const alive = this.sidesAlive();
      if (alive.length <= 1) { this.over = true; this.winner = alive.length ? alive[0] : -1; }
      else if (maxTurns && this.turn > maxTurns) {
        this.over = true;
        const score = this.scores();
        const best = Math.max(...score);
        const leaders = score.map((s, i) => [s, i]).filter(([s]) => s >= best * 0.95 && s > 0);
        this.winner = leaders.length === 1 ? leaders[0][1] : -1;
      }
      return this.over;
    }

    // Each side's remaining strength: Power scaled by HP left
    scores() {
      const s = new Array(this.sides).fill(0);
      for (const g of this.groups) s[g.side] += power(g.stats) * g.hp / g.stats.hp;
      return s;
    }
  }

  // ---------- AI ----------
  // For every group of the side: the best attack it can make this turn (moving first if need be), else
  // close in on the nearest foe it can fight, else stay put and rest.
  function aiPhase(game, opts = {}) {
    const side = game.current;
    const mine = game.groups.filter(g => g.side === side).sort((a, b) => power(b.stats) - power(a.stats));
    for (const g of mine) {
      if (!game.groups.includes(g)) continue;
      aiGroup(game, g, opts);
      if (game.sidesAlive().length <= 1) break;
    }
  }

  function aiGroup(game, g, opts) {
    if (g.actions <= 0) return;
    const reach = game.reach(g);
    let best = null;
    for (const [from, r] of reach) {
      if (r.passOnly || r.steps >= g.actions) continue; // needs an action left to attack
      // a hypothetical group standing there, to judge the blow
      const saveCell = g.cell, saveNiche = g.niche, saveHp = g.hp;
      g.cell = from; g.niche = nicheOf(g.def, game.cells[from], game.age); g.hp = saveHp - r.hurt;
      for (const t of game.targetsFrom(g, from)) {
        const f = game.predict(g, t.def, r.steps > 0);
        if (!f.canFight || f.flees) continue;
        const tp = power(t.def.stats);
        let score;
        if (f.kills) score = 1000 + tp - f.back * 5;
        else score = 100 * f.dealt / t.def.hp - 100 * f.back / Math.max(1, g.hp) * (opts.caution || 1);
        if (!f.kills && f.back >= g.hp) score = -1e9; // suicide
        score -= r.hurt * 3;
        if (!best || score > best.score) best = { score, from, tile: t.tile };
      }
      g.cell = saveCell; g.niche = saveNiche; g.hp = saveHp;
    }
    if (best && best.score > -20) {
      if (best.from !== g.cell) game.move(g, best.from, reach);
      game.strike(g, best.tile);
      return;
    }
    if (styleOf(g.def) === "Fixed") return;
    // going hungry (AiPlayers.TryMove): the nearest tile with food
    const fedAt = i => { const save = [g.cell, g.niche]; g.cell = i; g.niche = nicheOf(g.def, game.cells[i], game.age); const f = game.hasFood(g); [g.cell, g.niche] = save; return f; };
    if (P.starvation && !game.hasFood(g)) {
      let food = null;
      for (const [i, r] of reach) if (!r.passOnly && i !== g.cell && fedAt(i) && (!food || r.steps + r.hurt < food.cost)) food = { i, cost: r.steps + r.hurt };
      if (food) { game.move(g, food.i, reach); return; }
    }
    // badly hurt: rest
    if (g.hp < g.stats.hp * 0.35 && !opts.reckless) return;
    // close in: distance over the whole map to the nearest foe it could fight
    const dist = distanceToFoes(game, g);
    let target = null;
    for (const [i, r] of reach) {
      if (r.passOnly || i === g.cell) continue;
      const d = dist.get(i);
      if (d === undefined) continue;
      const score = d * 10 + r.hurt * 2 + r.steps * 0.1 + (P.starvation && !fedAt(i) ? 15 : 0); // keep to tiles with food
      if (!target || score < target.score) target = { i, score };
    }
    const here = dist.get(g.cell);
    if (target && (here === undefined || target.score < here * 10)) game.move(g, target.i, reach);
  }

  // BFS over tiles g can enter, from every foe it can fight
  function distanceToFoes(game, g) {
    const dist = new Map(), queue = [];
    for (const o of game.groups) {
      if (!game.foes(g, o) || !game.canFight(g, o)) continue;
      // fight it from a neighbour in the same layer
      for (const n of game.nb[o.cell]) {
        if (!canEnter(g.def, game.cells[n], game.age)) continue;
        if (!game.parasitizes(g, o) && layerOfNiche(nicheOf(g.def, game.cells[n], game.age)) !== game.layer(o)) continue;
        if (!dist.has(n)) { dist.set(n, 0); queue.push(n); }
      }
    }
    while (queue.length) {
      const c = queue.shift();
      for (const n of game.nb[c]) {
        if (dist.has(n) || !canEnter(g.def, game.cells[n], game.age)) continue;
        dist.set(n, dist.get(c) + 1);
        queue.push(n);
      }
    }
    return dist;
  }

  // Plays the game to its end with the AI on every side
  function autoPlay(game, maxTurns = 30) {
    let guard = 0;
    while (!game.checkOver(maxTurns) && guard++ < maxTurns * game.sides + 10) {
      aiPhase(game);
      game.endPhase();
    }
    game.checkOver(maxTurns);
    return game.winner;
  }

  // ---------- one on one ----------
  // Where two species could meet: a kind of tile for each, side by side, in the same layer
  const MEET_KINDS = ["SaltWater", "FreshWater", "Plain", "Wetland", "Rainforest", "Savanna", "Steppe", "Hill", "Desert", "Tundra"];
  function meetingGround(a, b, age) {
    let best = null;
    for (const ka of MEET_KINDS) for (const kb of MEET_KINDS) {
      if (isWaterKind(ka) !== isWaterKind(kb)) continue;
      const ca = { kind: ka }, cb = { kind: kb };
      if (!canPlace(a, ca, age) || !canPlace(b, cb, age)) continue;
      const hosts = (a.diet === "Parasite" && isHost(a, b)) || (b.diet === "Parasite" && isHost(b, a));
      if (!hosts && layerOfNiche(nicheOf(a, ca, age)) !== layerOfNiche(nicheOf(b, cb, age))) continue;
      const cost = (a.habitats.includes(ka) ? 0 : 2) + (b.habitats.includes(kb) ? 0 : 2) + (ka === kb ? 0 : 0.1);
      if (!best || cost < best.cost) best = { ka, kb, cost };
    }
    return best;
  }

  // A duel of two adjacent groups: `first` (0: a, 1: b) strikes first. Each turn both strike once,
  // in order, from where they stand; the very first blow comes after closing in (a charge counts,
  // an ambush doesn't), unless the opener is an ambusher, which lies in wait instead.
  // Returns { result: 'a'|'b'|'draw'|'nofight'|'nomeet', turns, hpA, hpB }
  function duel(a, b, first, opts = {}) {
    const age = Math.max(a.age, b.age);
    const ground = meetingGround(a, b, age);
    if (!ground) return { result: "nomeet" };
    const game = new Game(2, 1, age, [ground.ka, ground.kb]);
    const ga = game.add(a, 0, 0), gb = game.add(b, 1, 1);
    game.openWater = true; // inkers slip away and come back
    if (!game.canFight(ga, gb) && !game.canFight(gb, ga)) return { result: "nofight" };
    if (opts.noStress) { /* each on its own ground already */ }
    const order = first === 0 ? [ga, gb] : [gb, ga];
    const maxTurns = opts.maxTurns || 30;
    const saved = P.starvation; P.starvation = false; // no food web in a duel
    try {
      for (let t = 0; t < maxTurns; t++) {
        for (let k = 0; k < 2; k++) {
          const att = order[k], def = order[1 - k];
          if (!game.groups.includes(att) || !game.groups.includes(def)) break;
          game.current = att.side;
          if (!game.canStrike(att) || !game.canFight(att, def)) continue;
          if (t === 0 && k === 0 && !has(att, "ambush")) att.acted = true; // closed in this turn
          game.strike(att, def.cell);
        }
        if (game.groups.length < 2) break;
        game.beginTurn();
        game.turn++;
        if (game.groups.length < 2) break;
      }
    } finally { P.starvation = saved; }
    const aliveA = game.groups.includes(ga), aliveB = game.groups.includes(gb);
    const hpA = aliveA ? ga.hp / ga.stats.hp : 0, hpB = aliveB ? gb.hp / gb.stats.hp : 0;
    let result = "draw";
    if (aliveA && !aliveB) result = "a";
    else if (aliveB && !aliveA) result = "b";
    return { result, turns: game.turn, hpA, hpB, log: game.log, ground };
  }

  // Score of a against b: 1 win, 0.5 draw, 0 loss, averaged over who strikes first; null if they can't fight
  function matchup(a, b, opts) {
    const r1 = duel(a, b, 0, opts), r2 = duel(a, b, 1, opts);
    if (r1.result === "nomeet") return { score: null, why: "nomeet" };
    if (r1.result === "nofight") return { score: null, why: "nofight" };
    const s = r => (r.result === "a" ? 1 : r.result === "b" ? 0 : 0.5);
    return { score: (s(r1) + s(r2)) / 2, r1, r2 };
  }

  global.NH = {
    P, DEFAULTS, AGES, byId, terrainByKind, abilityById,
    setOverrides(o) { overrides = o || {}; invalidate(); },
    getOverrides: () => overrides,
    invalidate, roundHE, era, power, raw, statsOf, abilitiesOf, medianOf, balancedPower, paceOf,
    nicheOf, layerOfNiche, isHost, canEnter, canPlace, fitsHabitat, stressOf, foodSource, isPrey, listed, maxPreySize, preyShare, hunterReach, isWaterKind, styleOf,
    Game, aiPhase, autoPlay, duel, matchup, meetingGround, has,
  };
})(typeof window !== "undefined" ? window : globalThis);
