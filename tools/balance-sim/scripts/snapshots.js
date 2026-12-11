// Usage: node tools/balance-sim/scripts/snapshots.js [--out DIR] [--base OLD.json] [--try OVERRIDES.json]
//        [--ages Cambrian,Jurassic] [--min-fights 6]
//
// Balance snapshots: for every period, three moments (early, mid, late), every animal alive at
// that moment fights every other in 1v1 duels (NH.matchup: both strike-first orders), and the
// results are checked for imbalance against the animals' real biology (size, diet, prey lists,
// descent). Writes DIR/snapshots.json and DIR/snapshots.md (default DIR: the current folder).
//
// Who is alive at a moment of period a:
//   - survivors: animals that first appeared in an earlier period and last into a (all three moments);
//   - the period's new animals, by evolution steps from the period's own roots (links among the
//     period's new animals): early = depth 0, mid = depth <= 1, late = all of them. An animal stays
//     once it has appeared, as its descendants appear beside it.
//   Sessile ("Fixed") animals are in, as defenders: they can be struck but don't move.
//   Parasites fight by the host rule, so they skip the size checks and are listed apart.
//
// --base OLD.json  compare with an earlier run (flag counts, biggest score changes)
// --try  O.json    {"species_id": {"attack": 6, "defense": 4, "hp": 9, "moves": 2}, ...}: raw
//                  species.json values (before the era factor) to test without editing species.json
// --survivors-now  rule experiment: survivors scaled to the period being played (see below)
globalThis.window = globalThis;
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..');
require(dir + '/data.js'); require(dir + '/engine.js');
const N = globalThis.NH, D = globalThis.NH_DATA;

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : d; };
const OUT = opt('out', '.');
const MIN_FIGHTS = +opt('min-fights', 6);
const ONLY = opt('ages', null)?.split(',');
if (opt('try')) N.setOverrides(JSON.parse(fs.readFileSync(opt('try'), 'utf8')));

const pct = x => x == null ? '—' : (100 * x).toFixed(0) + '%';
const lastOf = s => (s.lastAge == null || s.lastAge < 0 ? D.ages.length - 1 : s.lastAge);
const abil = s => N.abilitiesOf(s).map(a => N.abilityById.get(a)?.name || a);
const parents = new Map();
for (const [f, t] of D.links) { if (!parents.has(t)) parents.set(t, []); parents.get(t).push(f); }
const ancestorsOf = id => { // every ancestor, any period
  const seen = new Set(), st = [...(parents.get(id) || [])];
  while (st.length) { const p = st.pop(); if (seen.has(p)) continue; seen.add(p); st.push(...(parents.get(p) || [])); }
  return seen;
};

function moments(a) {
  const born = D.species.filter(s => s.age === a);
  const ids = new Set(born.map(s => s.id)), depth = new Map();
  const dep = (id, seen = new Set()) => {
    if (depth.has(id)) return depth.get(id);
    if (seen.has(id)) return 0; seen.add(id);
    const ps = (parents.get(id) || []).filter(p => ids.has(p));
    const d = ps.length ? 1 + Math.max(...ps.map(p => dep(p, seen))) : 0;
    depth.set(id, d); return d;
  };
  born.forEach(s => dep(s.id));
  const survivors = D.species.filter(s => s.age < a && a <= lastOf(s));
  return {
    survivors, depth,
    early: [...survivors, ...born.filter(s => depth.get(s.id) === 0)],
    mid: [...survivors, ...born.filter(s => depth.get(s.id) <= 1)],
    late: [...survivors, ...born],
  };
}

const cache = new Map(); // a duel's result doesn't depend on the moment
let duels = 0;
function fight(x, y) {
  const k = x.id < y.id ? x.id + '|' + y.id : y.id + '|' + x.id;
  if (!cache.has(k)) {
    const [p, q] = x.id < y.id ? [x, y] : [y, x];
    const m = N.matchup(p, q); duels++;
    cache.set(k, m.score == null ? { none: m.why } : {
      s: m.score, // p's score
      init: m.r1.result !== m.r2.result && m.r1.result !== 'draw' && m.r2.result !== 'draw', // whoever strikes first wins
      draw: m.r1.result === 'draw' && m.r2.result === 'draw',
      turns: (m.r1.turns + m.r2.turns) / 2,
    });
  }
  const r = cache.get(k);
  if (r.none) return r;
  return x.id < y.id ? r : { ...r, s: 1 - r.s };
}

function snapshot(a, name, pool, survivors) {
  const surv = new Set(survivors.map(s => s.id));
  const row = new Map(pool.map(s => [s.id, { w: 0, n: 0, none: 0, beat: [], lost: [] }]));
  let pairs = 0, fights = 0, draws = 0, init = 0, turns = 0;
  const flags = [];
  for (let i = 0; i < pool.length; i++) for (let j = i + 1; j < pool.length; j++) {
    const x = pool[i], y = pool[j], r = fight(x, y); pairs++;
    if (r.none) { row.get(x.id).none++; row.get(y.id).none++; continue; }
    fights++; turns += r.turns; if (r.draw) draws++; if (r.init) init++;
    const X = row.get(x.id), Y = row.get(y.id);
    X.w += r.s; X.n++; Y.w += 1 - r.s; Y.n++;
    if (r.s >= 0.75) { X.beat.push(y.id); Y.lost.push(x.id); } else if (r.s <= 0.25) { Y.beat.push(x.id); X.lost.push(y.id); }
    // ---- real-biology checks on the pair ----
    for (const [h, p, sh] of [[x, y, r.s], [y, x, 1 - r.s]]) {
      if (sh > 0.25) continue; // h loses this one clearly
      if (h.diet === 'Parasite' || p.diet === 'Parasite') continue; // parasites feed on hosts far bigger than themselves by rule
      if (N.isPrey(h, p)) flags.push({ kind: 'prey-beats-hunter', hunter: h.id, prey: p.id, s: sh });
      else if (ancestorsOf(h.id).has(p.id) && !surv.has(h.id) && N.styleOf(h) !== 'Fixed' && h.diet === p.diet) flags.push({ kind: 'ancestor-beats-descendant', desc: h.id, anc: p.id, s: sh });
      else if (h.sizeCm >= 5 * p.sizeCm && ['Carnivore', 'Omnivore'].includes(h.diet) && N.styleOf(p) !== 'Fixed'
        && !N.abilitiesOf(p).length) flags.push({ kind: 'small-beats-big', big: h.id, small: p.id, ratio: h.sizeCm / p.sizeCm, s: sh });
    }
  }
  const rows = pool.map(s => {
    const R = row.get(s.id), st = N.statsOf(s);
    return {
      id: s.id, zh: s.zh, en: s.en, group: s.group, diet: s.diet, size: s.sizeCm, style: N.styleOf(s), survivor: surv.has(s.id),
      firstAge: D.ages[s.age], stats: st, power: N.power(st), abil: abil(s), fixed: !!(s.attack || s.defense || s.hp),
      score: R.n ? R.w / R.n : null, n: R.n, reach: R.n / Math.max(1, R.n + R.none), beat: R.beat.length, lost: R.lost.length,
    };
  });
  const scored = rows.filter(r => r.score != null && r.n >= MIN_FIGHTS && r.style !== 'Fixed' && r.diet !== 'Parasite');
  const parasites = rows.filter(r => r.diet === 'Parasite' && r.score != null && r.n >= 3).sort((p, q) => q.score - p.score);
  for (const r of scored) {
    if (r.score >= 0.8) flags.push({ kind: 'too-strong', id: r.id, s: r.score, n: r.n });
    if (r.score <= 0.15 && ['Carnivore', 'Omnivore'].includes(r.diet)) flags.push({ kind: 'weak-hunter', id: r.id, s: r.score, n: r.n });
  }
  const sv = scored.filter(r => r.survivor), nw = scored.filter(r => !r.survivor);
  const mean = xs => xs.length ? xs.reduce((t, r) => t + r.score, 0) / xs.length : null;
  const sd = xs => { const m = mean(xs); return xs.length ? Math.sqrt(xs.reduce((t, r) => t + (r.score - m) ** 2, 0) / xs.length) : 0; };
  // spearman: size vs score among the active hunters (real expectation: bigger hunters win more)
  const hunters = scored.filter(r => ['Carnivore', 'Omnivore'].includes(r.diet));
  const rank = (xs, f) => { const o = xs.map((r, i) => [f(r), i]).sort((p, q) => p[0] - q[0]); const out = []; o.forEach(([, i], k) => out[i] = k); return out; };
  let rho = null;
  if (hunters.length >= 6) {
    const a1 = rank(hunters, r => r.size), b1 = rank(hunters, r => r.score), n = hunters.length;
    rho = 1 - 6 * a1.reduce((t, v, i) => t + (v - b1[i]) ** 2, 0) / (n * (n * n - 1));
  }
  return {
    age: D.ages[a], moment: name, n: pool.length, survivors: survivors.length, pairs, fights, reach: fights / Math.max(1, pairs),
    draws: draws / Math.max(1, fights), initiative: init / Math.max(1, fights), turns: turns / Math.max(1, fights),
    parasites: parasites.map(r => r.id), spread: sd(scored), survivorScore: mean(sv), newScore: mean(nw), sizeRho: rho, rows, flags,
  };
}

// --survivors-now: a rule experiment, not the game's rule. Survivors take the era factor (and period
// balancing) of the period being played instead of the period they first appeared in.
const NOW = argv.includes('--survivors-now');
const runs = [];
for (let a = 0; a < D.ages.length; a++) {
  if (ONLY && !ONLY.includes(D.ages[a])) continue;
  const m = moments(a);
  const firsts = NOW ? m.survivors.map(s => [s, s.age]) : [];
  if (NOW) { for (const [s] of firsts) s.age = a; N.invalidate(); cache.clear(); }
  for (const name of ['early', 'mid', 'late']) runs.push(snapshot(a, name, m[name], m.survivors));
  if (NOW) { for (const [s, age] of firsts) s.age = age; N.invalidate(); cache.clear(); }
}

// ---------------- report ----------------
const byIdS = id => N.byId.get(id);
const nm = id => { const s = byIdS(id); return s ? `${s.zh}(${s.en})` : id; };
const statStr = r => `${r.stats.attack}/${r.stats.defense}/${r.stats.hp}/${r.stats.moves}`;
const L = [];
const w = s => L.push(s);
w('# Balance snapshots: 1v1 all-against-all, early/mid/late of each period');
w('');
w(`${NOW ? '**Rule experiment --survivors-now: survivors scaled to the period being played (not the game\'s rule).** ' : ''}Engine: tools/balance-sim/engine.js (port of the C# combat rules). Duels without food or terrain stress; both strike-first orders. Score = wins + ½ draws over the duels it could fight. Stats shown as attack/defense/HP/moves after the era factor and period balancing.${opt('try') ? ` **With test overrides from ${opt('try')}.**` : ''}`);
w('');
w('## Overview');
w('');
w('| period | moment | animals (survivors) | can fight | draws | first strike decides | avg turns | score spread | survivors vs new | size↔score (hunters) | flags |');
w('|---|---|---|---|---|---|---|---|---|---|---|');
for (const r of runs) w(`| ${r.age} | ${r.moment} | ${r.n} (${r.survivors}) | ${pct(r.reach)} | ${pct(r.draws)} | ${pct(r.initiative)} | ${r.turns.toFixed(1)} | ${r.spread.toFixed(2)} | ${pct(r.survivorScore)} / ${pct(r.newScore)} | ${r.sizeRho == null ? '—' : r.sizeRho.toFixed(2)} | ${r.flags.length} |`);
w('');
w('Read: *can fight* low = many pairs never meet (layer, habitat, size ratio > 10). *draws* high = fights stall (defense too high for the period). *first strike decides* high = the opener wins too often. *survivors vs new*: animals from earlier periods should hold their own (well below 35% = the era factor buries them). *size↔score*: Spearman rank correlation of body size with score among hunters; real-world expectation clearly positive (≥ 0.3).');
w('');

// species flagged across moments, ranked
const tally = new Map();
const bump = (id, kind, info) => {
  if (!tally.has(id)) tally.set(id, { id, kinds: new Map(), where: new Set() });
  const t = tally.get(id); t.kinds.set(kind, (t.kinds.get(kind) || 0) + 1); t.where.add(info);
};
for (const r of runs) for (const f of r.flags) {
  const at = `${r.age} ${r.moment}`;
  if (f.kind === 'too-strong' || f.kind === 'weak-hunter') bump(f.id, f.kind, at);
  if (f.kind === 'prey-beats-hunter') { bump(f.hunter, 'loses to its prey', at); bump(f.prey, 'beats its hunter', at); }
  if (f.kind === 'ancestor-beats-descendant') bump(f.desc, 'loses to its ancestor', at);
  if (f.kind === 'small-beats-big') { bump(f.big, 'loses to far smaller', at); bump(f.small, 'beats far bigger', at); }
}
const ranked = [...tally.values()].map(t => ({ ...t, total: [...t.kinds.values()].reduce((x, y) => x + y, 0) })).sort((p, q) => q.total - p.total);
w('## Most flagged animals (start here)');
w('');
w('| animal | size cm | diet | stats (A/D/HP/M) | hand-set | abilities | flags | where |');
w('|---|---|---|---|---|---|---|---|');
for (const t of ranked.slice(0, 60)) {
  const s = byIdS(t.id), st = N.statsOf(s);
  w(`| ${nm(t.id)} \`${t.id}\` | ${s.sizeCm} | ${s.diet} | ${st.attack}/${st.defense}/${st.hp}/${st.moves} | ${s.attack ? `${s.attack}/${s.defense}/${s.hp}/${s.moves}` : '—'} | ${abil(s).join(', ') || '—'} | ${[...t.kinds].map(([k, v]) => `${k}×${v}`).join(', ')} | ${[...t.where].slice(0, 4).join('; ')}${t.where.size > 4 ? '…' : ''} |`);
}
w('');

for (const r of runs) {
  w(`## ${r.age} — ${r.moment}`);
  w('');
  w(`${r.n} animals (${r.survivors} survivors from earlier periods), ${r.fights} of ${r.pairs} pairs can fight; draws ${pct(r.draws)}, first strike decides ${pct(r.initiative)}.`);
  w('');
  const sc = r.rows.filter(x => x.score != null && x.n >= MIN_FIGHTS && x.style !== 'Fixed' && x.diet !== 'Parasite').sort((p, q) => q.score - p.score);
  const line = x => `| ${x.zh}(${x.en})${x.survivor ? ' ⟲' : ''} | ${x.size} | ${x.diet} | ${statStr(x)} | ${Math.round(x.power)} | ${pct(x.score)} (${x.n}) | ${pct(x.reach)} | ${x.abil.join(', ') || '—'} |`;
  w('| top / bottom | size cm | diet | A/D/HP/M | power | score (duels) | can fight | abilities |');
  w('|---|---|---|---|---|---|---|---|');
  sc.slice(0, 6).forEach(x => w(line(x)));
  if (sc.length > 12) w('| … | | | | | | | |');
  sc.slice(Math.max(6, sc.length - 6)).forEach(x => w(line(x)));
  w('');
  const ps = r.rows.filter(x => r.parasites.includes(x.id));
  if (ps.length) w(`Parasites (judged apart: they feed on far bigger hosts by rule): ${ps.map(x => `${x.zh} ${pct(x.score)} (${x.n}, ${statStr(x)})`).join('; ')}`), w('');
  const fl = r.flags.filter(f => !['too-strong', 'weak-hunter'].includes(f.kind));
  if (fl.length) {
    w('Pair checks against real biology:');
    w('');
    for (const f of fl.slice(0, 25)) {
      if (f.kind === 'prey-beats-hunter') w(`- prey beats hunter: ${nm(f.prey)} beats ${nm(f.hunter)}, which hunts it (hunter's score ${pct(f.s)})`);
      if (f.kind === 'ancestor-beats-descendant') w(`- ancestor beats descendant: ${nm(f.anc)} beats ${nm(f.desc)} (${pct(f.s)})`);
      if (f.kind === 'small-beats-big') w(`- far smaller wins: ${nm(f.small)} beats ${nm(f.big)}, ${f.ratio.toFixed(0)}× its size (${pct(f.s)})`);
    }
    if (fl.length > 25) w(`- … ${fl.length - 25} more in snapshots.json`);
    w('');
  }
}

// ---------------- listed prey far bigger than the hunter ----------------
// Prey a hunter can still take (FoodWeb.IsPrey, size cap included) at 10× its length or more: only
// through a swarm, a big preyReach or sessile prey. Each should be a real specialist; list them.
{
  const big = [];
  for (const h of D.species) for (const p of D.species) {
    if (h === p || !(h.age <= lastOf(p) && p.age <= lastOf(h)) || p.sizeCm < 10 * h.sizeCm || !N.isPrey(h, p)) continue;
    big.push({ h, p, via: h.prey.find(t => [p.id.toLowerCase(), (p.group || '').toLowerCase()].includes(t.toLowerCase())) || 'clade tag' });
  }
  const hunters = new Set(big.map(b => b.h.id));
  w(`## Prey taken at 10× or more the hunter's size: ${big.length} pairs, ${hunters.size} hunters`);
  w('');
  w('Taken despite the size cap (FoodWeb.MaxPreySize): by a swarm, a species.json preyReach, or sessile prey grazed whatever its size. Each should be a real specialist (army ants, a venom-injecting larva, a coral grazer); otherwise fix the list or the reach from the real diet (tools/foodweb/prey_tool.py).');
  w('');
  for (const id of [...hunters].slice(0, 80)) {
    const l = big.filter(b => b.h.id === id), h = l[0].h;
    w(`- ${nm(id)} ${h.sizeCm} cm: ${l.slice(0, 6).map(b => `${b.p.en} ${b.p.sizeCm} cm (${b.via})`).join(', ')}${l.length > 6 ? ` … ${l.length} in all` : ''}`);
  }
  if (hunters.size > 80) w(`- … ${hunters.size - 80} more hunters`);
  w('');
  globalThis.__bigPrey = big.length;
}

// ---------------- compare with a base run ----------------
if (opt('base')) {
  const base = JSON.parse(fs.readFileSync(opt('base'), 'utf8'));
  w('## Change from the base run');
  w('');
  w('| period | moment | flags before → now | draws | first strike | size↔score |');
  w('|---|---|---|---|---|---|');
  const moves = [];
  for (const r of runs) {
    const b = base.find(x => x.age === r.age && x.moment === r.moment); if (!b) continue;
    w(`| ${r.age} | ${r.moment} | ${b.flags.length} → ${r.flags.length} | ${pct(b.draws)} → ${pct(r.draws)} | ${pct(b.initiative)} → ${pct(r.initiative)} | ${b.sizeRho?.toFixed(2) ?? '—'} → ${r.sizeRho?.toFixed(2) ?? '—'} |`);
    const old = new Map(b.rows.map(x => [x.id, x]));
    for (const x of r.rows) { const o = old.get(x.id); if (o && o.score != null && x.score != null && Math.abs(x.score - o.score) >= 0.1) moves.push({ x, o, at: `${r.age} ${r.moment}` }); }
  }
  w('');
  moves.sort((p, q) => Math.abs(q.x.score - q.o.score) - Math.abs(p.x.score - p.o.score));
  if (moves.length) {
    w('Biggest score changes (≥ 10 points):');
    w('');
    for (const m of moves.slice(0, 40)) w(`- ${m.at}: ${m.x.zh}(${m.x.en}) ${pct(m.o.score)} → ${pct(m.x.score)} (${m.o.stats.attack}/${m.o.stats.defense}/${m.o.stats.hp}/${m.o.stats.moves} → ${statStr(m.x)})`);
    w('');
  }
}

fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, 'snapshots.json'), JSON.stringify(runs));
fs.writeFileSync(path.join(OUT, 'snapshots.md'), L.join('\n'));
const tot = runs.reduce((t, r) => t + r.flags.length, 0);
console.log(`${runs.length} snapshots, ${duels} distinct duels, ${tot} flags, ${globalThis.__bigPrey} listed prey ≥10× the hunter → ${path.join(OUT, 'snapshots.md')}`);
for (const r of runs) console.log(`${r.age.padEnd(13)} ${r.moment.padEnd(5)} n=${String(r.n).padStart(3)} fight ${pct(r.reach).padStart(4)} draw ${pct(r.draws).padStart(4)} init ${pct(r.initiative).padStart(4)} surv/new ${pct(r.survivorScore).padStart(4)}/${pct(r.newScore).padStart(4)} rho ${r.sizeRho == null ? '  — ' : r.sizeRho.toFixed(2).padStart(5)} flags ${r.flags.length}`);
