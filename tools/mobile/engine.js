// Natural History mobile: the reference rules (RULES.md). The Kotlin and Swift ports must match
// this exactly. Recorded games in pack/vectors.json check that.
"use strict";

const W = 4, H = 5, CELLS = W * H;
const NB_EVEN = [[-1, -1], [0, -1], [-1, 0], [1, 0], [-1, 1], [0, 1]];
const NB_ODD = [[0, -1], [1, -1], [-1, 0], [1, 0], [0, 1], [1, 1]];
const NB = [];
for (let i = 0; i < CELLS; i++) {
  const c = i % W, r = Math.floor(i / W);
  NB.push((r % 2 ? NB_ODD : NB_EVEN).map(([dc, dr]) => [c + dc, r + dr])
    .filter(([x, y]) => x >= 0 && x < W && y >= 0 && y < H).map(([x, y]) => y * W + x));
}
const rdiv = (x, y) => Math.floor((2 * x + y) / (2 * y));
const ceilDiv = (x, y) => Math.floor((x + y - 1) / y);

class Game {
  // level: pack level; species: pack species map; opts.versus for the sandbox
  constructor(level, species, opts = {}) {
    this.level = level; this.sp = species; this.versus = !!opts.versus;
    this.turn = 1; this.ep = level.ep || 0; this.eaten = 0; this.kills = 0;
    this.side = 0; this.result = null; this.wonTurn = 0; this.nextId = 1;
    this.eatSet = new Set((level.eats || []).map(([a, b]) => a + ">" + b));
    this.units = [];
    for (const u of level.units) this.spawn(u.s, u.side, u.cell);
  }
  spawn(s, side, cell) {
    const u = { id: this.nextId++, s, side, cell, hp: this.sp[s].hp, poison: 0, hunger: 0, acted: false, rested: false, cool: 0 };
    this.units.push(u);
    return u;
  }
  clone() {
    const g = Object.create(Game.prototype);
    Object.assign(g, this);
    g.units = this.units.map(u => ({ ...u }));
    return g;
  }
  key() { // the state, for the solver
    return this.turn + "|" + this.ep + "|" + this.eaten + "|" + this.kills + "|" + this.units.map(u => `${u.s}@${u.cell}:${u.side}:${u.hp}:${u.poison}:${u.hunger}:${+u.acted}:${+u.rested}:${u.cool}`).join(",");
  }
  // ----- queries -----
  st(u) { return this.sp[u.s]; }
  has(u, ab) { return this.st(u).ab.includes(ab); }
  at(cell) { return this.units.find(u => u.cell === cell) || null; }
  unit(id) { return this.units.find(u => u.id === id) || null; }
  lives(s, cell) { return this.sp[s].habitats.includes(this.level.terrain[cell]); }
  eats(a, b) { return this.eatSet.has(a.s + ">" + b.s); }
  edible(a, d) { return this.eats(a, d) && !this.has(d, "shell_retreat") && !this.has(d, "spines") && !this.has(d, "roll_up"); }
  canFight(a, b) {
    if (this.eats(a, b)) return true;
    const sa = this.st(a).size, sb = this.st(b).size;
    if (Math.max(sa, sb) <= 10 * Math.min(sa, sb)) return true;
    return this.has(a, "swarm") && sa < sb;
  }
  moves(u) { return this.st(u).mv + (this.has(u, "sprint") ? 1 : 0); }
  // move destinations, in breadth-first order (cell order among equals)
  reach(u) {
    const dist = new Map([[u.cell, 0]]), queue = [u.cell], out = [];
    while (queue.length) {
      const c = queue.shift(), d = dist.get(c);
      if (d >= this.moves(u)) continue;
      for (const n of NB[c]) {
        if (dist.has(n) || this.at(n) || !this.lives(u.s, n)) continue;
        dist.set(n, d + 1); queue.push(n); out.push(n);
      }
    }
    return out;
  }
  // predicted outcome of a strike, without changing anything
  predict(a, d, moved) {
    if (this.edible(a, d)) return { eat: true, dmg: d.hp, back: 0, kills: true };
    let dmg = Math.max(1, rdiv(3 * this.st(a).atk, this.st(d).def));
    if (this.has(d, "shell_retreat")) dmg = ceilDiv(dmg, 2);
    const kills = dmg >= d.hp;
    let back = this.has(d, "spines") ? 1 : 0;
    if (!kills && !(this.has(a, "ambush") && !moved)) back += Math.max(1, rdiv(2 * this.st(d).atk, this.st(a).def));
    return { eat: false, dmg, back, kills };
  }
  breedCost(s) { const t = this.sp[s]; return ceilDiv(t.atk + t.def + t.hp + t.mv, 3); }
  links(u) { return (this.level.evolve || []).filter(([f]) => f === u.s); }

  // ----- actions -----
  // every legal action of a unit, in a fixed order (the solver and the vectors rely on it)
  actions(u) {
    if (this.result || u.acted || u.side !== this.side) return [];
    const out = [];
    const froms = [u.cell, ...this.reach(u)];
    for (const from of froms) for (const n of NB[from]) {
      const d = this.at(n);
      if (d && d.side !== u.side && this.canFight(u, d)) out.push({ k: "attack", from, target: n });
    }
    for (const to of froms.slice(1)) out.push({ k: "move", to });
    for (const [, to, cost] of this.links(u)) if (this.ep >= cost && this.lives(to, u.cell)) out.push({ k: "evolve", to });
    if (this.turn >= u.cool && this.ep >= this.breedCost(u.s))
      for (const n of NB[u.cell]) if (!this.at(n) && this.lives(u.s, n)) out.push({ k: "breed", cell: n });
    out.push({ k: "rest" });
    return out;
  }

  act(id, a) {
    const u = this.unit(id);
    if (!u || u.acted || this.result || u.side !== this.side) throw new Error("can't act " + id);
    switch (a.k) {
      case "move": u.cell = a.to; break;
      case "attack": {
        const moved = a.from !== u.cell;
        u.cell = a.from;
        const d = this.at(a.target);
        u.acted = true;
        this.strike(u, d, moved);
        break;
      }
      case "evolve": {
        const link = this.links(u).find(l => l[1] === a.to);
        this.ep -= link[2];
        u.s = a.to; u.hp = this.st(u).hp; u.poison = 0; u.hunger = 0;
        break;
      }
      case "breed": {
        this.ep -= this.breedCost(u.s);
        const y = this.spawn(u.s, u.side, a.cell);
        y.acted = true; y.cool = this.turn + 3; u.cool = this.turn + 3;
        break;
      }
      case "rest": u.rested = true; break;
      default: throw new Error("unknown action " + a.k);
    }
    u.acted = true;
    this.check(false);
  }

  remove(u) { this.units = this.units.filter(x => x !== u); }

  strike(a, d, moved) {
    if (this.edible(a, d)) {
      this.remove(d);
      a.hp = Math.min(this.st(a).hp, a.hp + ceilDiv(this.st(a).hp, 2)); a.hunger = 0;
      if (a.side === 0) this.eaten++;
      return;
    }
    let dmg = Math.max(1, rdiv(3 * this.st(a).atk, this.st(d).def));
    if (this.has(d, "shell_retreat")) dmg = ceilDiv(dmg, 2);
    d.hp -= dmg;
    if (this.has(d, "spines")) a.hp -= 1;
    if (d.hp <= 0) { this.remove(d); if (a.side === 0) this.kills++; }
    else {
      if (this.has(a, "venom")) d.poison = 3;
      if (!(this.has(a, "ambush") && !moved)) a.hp -= Math.max(1, rdiv(2 * this.st(d).atk, this.st(a).def));
    }
    if (a.hp <= 0) this.remove(a);
  }

  // ----- the AI side: the wild animals, or the sandbox's computer opponent -----
  aiPhase(side, allHunters) {
    for (const id of this.units.filter(u => u.side === side).map(u => u.id)) {
      const w = this.unit(id);
      if (!w || this.result) continue;
      const sees = this.has(w, "echolocation") || this.has(w, "electroreception");
      const hunter = allHunters || ["Carnivore", "Omnivore"].includes(this.st(w).diet);
      const froms = hunter ? [w.cell, ...this.reach(w)] : [w.cell];
      let best = null;
      for (const from of froms) {
        const save = w.cell; w.cell = from;
        for (const n of NB[from]) {
          const t = this.at(n);
          if (!t || t.side === side || !this.canFight(w, t)) continue;
          if (this.has(t, "camouflage") && !sees) continue;
          const f = this.predict(w, t, from !== save);
          const score = f.eat ? 1000 : 2 * Math.min(f.dmg, t.hp) - f.back;
          if (score <= 0) continue;
          if (!best || score > best.score || (score === best.score && (t.id < best.t.id || (t.id === best.t.id && from < best.from))))
            best = { score, from, t, moved: from !== save };
        }
        w.cell = save;
      }
      if (best) { w.cell = best.from; this.strike(w, best.t, best.moved); }
    }
  }

  upkeep() {
    for (const u of [...this.units].sort((a, b) => a.id - b.id)) {
      const max = this.st(u).hp;
      if (u.poison > 0) { u.hp -= 1; u.poison -= 1; }
      if (!this.versus && u.side === 0 && this.st(u).diet === "Carnivore") {
        u.hunger += 1;
        if (u.hunger > 3) u.hp -= ceilDiv(max, 4);
      }
      if (u.rested) u.hp = Math.min(max, u.hp + Math.max(1, Math.floor(max / 10)));
    }
    this.units = this.units.filter(u => u.hp > 0);
  }

  endTurn() {
    if (this.result) return;
    if (this.versus) {
      if (this.side === 0) { this.side = 1; return; } // side 1 plays its half of the turn
      this.side = 0;
    } else {
      this.aiPhase(1, false);
    }
    this.upkeep();
    this.ep += this.level.income || 0;
    this.turn++;
    for (const u of this.units) { u.acted = false; u.rested = false; }
    this.check(true);
  }

  // the goal (and the loss, at the end of a turn)
  check(endOfTurn) {
    if (this.result) return;
    const mine = this.units.filter(u => u.side === 0), theirs = this.units.filter(u => u.side === 1);
    if (this.versus) {
      if (!theirs.length && mine.length) this.win(endOfTurn);
      else if (!mine.length) this.result = "lost";
      return;
    }
    const g = this.level.goal;
    let met = false;
    switch (g.type) {
      case "evolve": met = mine.some(u => u.s === g.species); break;
      case "eat": met = this.eaten >= g.count; break;
      case "clear": met = theirs.length === 0; break;
      case "spread": met = mine.length >= g.count; break;
      case "reach": met = mine.some(u => u.cell === g.cell); break;
      case "survive": met = endOfTurn && this.turn > g.turns && mine.length > 0; break;
    }
    if (met && mine.length > 0) { this.win(endOfTurn); return; }
    if (endOfTurn && (!mine.length || this.turn > this.level.limit)) this.result = "lost";
  }
  // the turn in which the goal was met (a check at the end of a turn counts for the turn just ended)
  win(endOfTurn) { this.result = "won"; this.wonTurn = endOfTurn ? this.turn - 1 : this.turn; }
  stars() {
    if (this.result !== "won") return 0;
    return this.wonTurn <= this.level.par ? 3 : this.wonTurn <= this.level.par + 2 ? 2 : 1;
  }
}

module.exports = { Game, W, H, CELLS, NB, rdiv, ceilDiv };
