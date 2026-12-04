// Usage: node tools/balance-sim/scripts/stages.js [GAMES=300] [OUT.json] [nostarve]
// Per period, three stages (by evolution steps from the period's starting animals: early 0 = StarterChoices roots, mid 1, late 2+), each:
// 1v1 round robin (NH.matchup) + random 3v3 games on a mirrored map (NH.autoPlay).
globalThis.window = globalThis;
const path = require('path'), dir = path.join(__dirname, '..'), GAMES = +(process.argv[2] || 300);
require(dir + '/data.js'); require(dir + '/engine.js');
const N = globalThis.NH, D = globalThis.NH_DATA;
if (process.argv[4] === 'nostarve') N.P.starvation = false;
let seed = 12345; const r = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const isW = k => k === 'SaltWater' || k === 'FreshWater';

// period-local evolution depth among playable species first appearing in the period
const parents = new Map();
for (const [f, t] of D.links) { if (!parents.has(t)) parents.set(t, []); parents.get(t).push(f); }
function stages(a) {
  const pool = D.species.filter(s => s.age === a && s.playable);
  const ids = new Set(pool.map(s => s.id)), depth = new Map();
  const dep = (id, seen = new Set()) => {
    if (depth.has(id)) return depth.get(id);
    if (seen.has(id)) return 0; seen.add(id);
    const ps = (parents.get(id) || []).filter(p => ids.has(p));
    const d = ps.length ? 1 + Math.max(...ps.map(p => dep(p, seen))) : 0;
    depth.set(id, d); return d;
  };
  pool.forEach(s => dep(s.id));
  const early = pool.filter(s => depth.get(s.id) === 0);
  const mid = pool.filter(s => depth.get(s.id) === 1), late = pool.filter(s => depth.get(s.id) >= 2);
  const maxD = Math.max(0, ...depth.values());
  return { 初期: early, 中期: mid, 后期: late, maxD };
}

const LAND = { Plain: 3, Hill: 1.4, Wetland: 1.4, Rainforest: 1.4, Savanna: 1.4, Steppe: 1.2, Desert: 0.6, Mountain: 0.35, FreshWater: 0.6, Tundra: 0.3 };
const COAST = { SaltWater: 3, FreshWater: 0.4, Plain: 1.2, Wetland: 0.8, Rainforest: 0.6, Savanna: 0.5, Hill: 0.4 };
const SEA = { SaltWater: 1 };
const pickW = w => { let t = 0; for (const k in w) t += w[k]; let x = r() * t; for (const k in w) { x -= w[k]; if (x <= 0) return k; } return Object.keys(w)[0]; };
function kinds(w, h, weights) {
  const half = Math.ceil(w / 2), seeds = [];
  for (let i = 0; i < Math.max(3, Math.round(w * h / 7)); i++) seeds.push({ q: r() * half, r: r() * h, k: pickW(weights) });
  const out = new Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < half; x++) {
    let best, bd = 1e9; for (const s of seeds) { const d = (s.q - x) ** 2 + (s.r - y) ** 2; if (d < bd) { bd = d; best = s; } }
    out[y * w + x] = out[y * w + (w - 1 - x)] = best.k;
  }
  return out;
}
function place(g, def, side) {
  const cand = g.cells.filter(c => (side === 0 ? c.q < 3 : c.q >= g.w - 3) && N.canPlace(def, c, g.age)
    && g.groupsAt(c.i).every(o => o.side === side) && g.nicheFree(def, c.i));
  if (!cand.length) return false;
  g.add(def, cand[Math.floor(r() * cand.length)].i, side); return true;
}

const pct = x => (100 * x).toFixed(0) + '%';
const out = [];
for (let a = 0; a < D.ages.length; a++) {
  const st = stages(a);
  for (const name of ['初期', '中期', '后期']) {
    const pool = st[name].filter(s => N.styleOf(s) !== 'Fixed');
    if (pool.length < 4) { out.push({ age: D.ages[a], stage: name, n: st[name].length, skip: true }); continue; }
    // 1v1
    const duel = new Map(pool.map(s => [s.id, { w: 0, n: 0, none: 0 }]));
    let pairs = 0, fights = 0, draws = 0;
    for (let i = 0; i < pool.length; i++) for (let j = i + 1; j < pool.length; j++) {
      const m = N.matchup(pool[i], pool[j]); pairs++;
      if (m.score == null) { duel.get(pool[i].id).none++; duel.get(pool[j].id).none++; continue; }
      fights++; if (m.score === 0.5) draws++;
      const A = duel.get(pool[i].id), B = duel.get(pool[j].id); A.w += m.score; A.n++; B.w += 1 - m.score; B.n++;
    }
    // 3v3 games
    const water = pool.filter(s => s.habitats.every(isW)).length / pool.length;
    const weights = a <= 2 || water > 0.8 ? SEA : water > 0.25 ? COAST : LAND;
    const team = new Map(pool.map(s => [s.id, { w: 0, n: 0, starved: 0, terrain: 0, kills: 0 }]));
    let played = 0, gdraws = 0, turns = 0, starvedAll = 0;
    for (let k = 0; k < GAMES; k++) {
      const g = new N.Game(8, 8, a, kinds(8, 8, weights));
      const sides = [[], []];
      for (const side of [0, 1]) for (let t = 0; t < 30 && sides[side].length < 3; t++) {
        const d = pool[Math.floor(r() * pool.length)];
        if (sides[side].includes(d)) continue;
        if (place(g, d, side)) sides[side].push(d);
      }
      if (sides[0].length < 2 || sides[1].length < 2) continue;
      g.first = g.current = k % 2;
      N.autoPlay(g, 40); played++; turns += g.turn;
      if (g.winner < 0) gdraws++;
      for (const side of [0, 1]) for (const d of sides[side]) {
        const e = team.get(d.id); e.n++; e.w += g.winner === side ? 1 : g.winner < 0 ? 0.5 : 0;
      }
      for (const l of g.log) {
        const m = l.msg; const who = pool.find(d => m.includes('·' + d.zh + ' ') || m.includes('·' + d.zh + '（'));
        if (!who) continue;
        if (m.includes('饿死')) { team.get(who.id).starved++; starvedAll++; }
        if (m.includes('不适宜的地形')) team.get(who.id).terrain++;
      }
    }
    const rows = pool.map(s => {
      const d = duel.get(s.id), t = team.get(s.id);
      return { id: s.id, zh: s.zh, diet: s.diet, size: s.sizeCm, d: d.n ? d.w / d.n : null, dn: d.n, none: d.none / Math.max(1, pool.length - 1),
        t: t.n ? t.w / t.n : null, tn: t.n, starved: t.starved, terrain: t.terrain, pw: N.power(N.statsOf(s)) };
    });
    out.push({ age: D.ages[a], stage: name, n: pool.length, maxD: st.maxD, pairs, fights, draws, played, gdraws, turns: turns / Math.max(1, played), starvedAll, weights: weights === SEA ? 'sea' : weights === COAST ? 'coast' : 'land', rows });
  }
}
if (process.argv[3]) require('fs').writeFileSync(process.argv[3], JSON.stringify(out));
for (const o of out) {
  if (o.skip) { console.log(`${o.age} ${o.stage}: ${o.n} 种（太少，跳过）`); continue; }
  const rs = o.rows.filter(x => x.t != null && x.tn >= 8).sort((x, y) => y.t - x.t);
  const ds = o.rows.filter(x => x.d != null && x.dn >= 3).sort((x, y) => y.d - x.d);
  console.log(`\n## ${o.age} ${o.stage} — ${o.n} 种, map ${o.weights}, 1v1 能交战 ${pct(o.fights / o.pairs)}, 平 ${pct(o.draws / Math.max(1, o.fights))}; 3v3 ${o.played} 局 平 ${pct(o.gdraws / Math.max(1, o.played))} 均 ${o.turns.toFixed(1)} 回合, 饿死 ${o.starvedAll}`);
  console.log('  3v3 top:', rs.slice(0, 5).map(x => `${x.zh}${pct(x.t)}`).join(' '));
  console.log('  3v3 bot:', rs.slice(-4).map(x => `${x.zh}${pct(x.t)}`).join(' '));
  console.log('  1v1 top:', ds.slice(0, 5).map(x => `${x.zh}${pct(x.d)}`).join(' '));
  console.log('  1v1 bot:', ds.slice(-3).map(x => `${x.zh}${pct(x.d)}`).join(' '));
  const lone = o.rows.filter(x => x.none > 0.7).map(x => x.zh);
  if (lone.length) console.log('  >70%对手打不了:', lone.slice(0, 8).join(' '), lone.length > 8 ? `…共${lone.length}` : '');
  const starv = o.rows.filter(x => x.starved >= 3).sort((x, y) => y.starved - x.starved).map(x => `${x.zh}×${x.starved}/${x.tn}`);
  if (starv.length) console.log('  饿死:', starv.slice(0, 8).join(' '));
}
