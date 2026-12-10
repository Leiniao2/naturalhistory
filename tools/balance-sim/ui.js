// Balance simulator UI: sandbox (hex board), period matchup matrix, team tournament, parameters.
(function () {
  "use strict";
  const D = window.NH_DATA, N = window.NH, P = N.P;
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const PORTRAITS = "../../Assets/Resources/Portraits/";
  const img = id => PORTRAITS + id + ".jpg";
  const SIDE_COLORS = ["#c8453b", "#2f68c4", "#2e9a5a", "#c99a1c"];
  const SIDE_NAMES = ["红方", "蓝方", "绿方", "黄方"];
  const AGE_ZH = D.ages.map(a => D.zh[a] || a);
  const MAP_KINDS = ["SaltWater", "FreshWater", "Plain", "Hill", "Mountain", "Desert", "Wetland", "Tundra", "IceSheet", "Savanna", "Rainforest", "Steppe"];
  const T = k => N.terrainByKind.get(k);
  const STYLE_ZH = { Ground: "陆行", Swim: "游泳", Fixed: "固着", Drift: "漂流（微生物）", Soar: "飞行", Swarm: "群飞", Float: "水面漂浮", "": "漂流" };
  const NICHE_ZH = { Microbe: "微生物（<1 cm）", Herbivore: "植食者", Carnivore: "肉食者", Scavenger: "食腐者", Pollinator: "传粉者", SeaSurface: "水面",
    Underground: "地下", Plankton: "浮游（<1 cm）", FilterFeeder: "滤食者", Predator: "捕食者", Benthic: "底栖", Grazer: "藻食者", Summit: "山顶", Air: "空中" };
  const LAYER_ZH = { surface: "地表层", under: "水下/地下层", sky: "天空层" };
  const FOOD_ZH = { Forage: "觅食（需栖息地）", Prey: "捕猎（需猎物在本格或相邻）", ForageOrPrey: "觅食或捕猎", Carrion: "食腐（需附近有动物）", Host: "寄生（宿主需在本格或相邻）" };
  const dietZh = d => D.zh[d] || d;
  const groupZh = new Map(D.species.map(s => [s.group.toLowerCase(), s.groupZh]));
  const tokenZh = t => (N.byId.get(t)?.zh) || groupZh.get(t.toLowerCase()) || D.zh[t] || t;
  const pct = v => (v * 100).toFixed(0) + "%";
  const fmt = v => (Math.abs(v) >= 100 ? v.toFixed(0) : Math.abs(v) >= 10 ? v.toFixed(1) : v.toFixed(2));

  function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = Math.imul(s ^ (s >>> 15), 2246822507) ^ Math.imul(s ^ (s >>> 13), 3266489909), (s ^= s >>> 16) >>> 0) / 4294967296); }
  let seedCounter = (Date.now() & 0xffffff) | 1;
  const newRng = () => rng(seedCounter += 7919);
  const pickW = (r, weights) => { const tot = Object.values(weights).reduce((a, b) => a + b, 0); let x = r() * tot; for (const [k, w] of Object.entries(weights)) { if ((x -= w) <= 0) return k; } return Object.keys(weights)[0]; };

  function toast(msg, ms = 2200) { const t = $("toast"); t.textContent = msg; t.style.display = "block"; clearTimeout(toast.h); toast.h = setTimeout(() => (t.style.display = "none"), ms); }
  function tip(html, ev) { const t = $("tip"); if (!html) { t.style.display = "none"; return; } t.innerHTML = html; t.style.display = "block"; t.style.left = Math.min(ev.clientX + 14, innerWidth - 340) + "px"; t.style.top = ev.clientY + 14 + "px"; }
  function modal(html) { $("modalBox").innerHTML = html; $("modal").style.display = "flex"; }
  $("modal").addEventListener("click", e => { if (e.target.id === "modal" || e.target.dataset.close) $("modal").style.display = "none"; });

  // ---------- persistence ----------
  const LS = { P: "nh-bal-params", O: "nh-bal-overrides", S: "nh-bal-setup", A: "nh-bal-age" };
  try { Object.assign(P, JSON.parse(localStorage.getItem(LS.P) || "{}")); } catch (e) { }
  try { N.setOverrides(JSON.parse(localStorage.getItem(LS.O) || "{}")); } catch (e) { }
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } };

  // ---------- period ----------
  let age = +(localStorage.getItem(LS.A) ?? D.ages.indexOf("Cretaceous"));
  const ageSel = $("age");
  D.ages.forEach((a, i) => ageSel.add(new Option(`${AGE_ZH[i]} · ${a}`, i)));
  ageSel.value = age;
  ageSel.onchange = () => {
    age = +ageSel.value; localStorage.setItem(LS.A, age);
    setup.age = age; rebuild(); renderList();
    if (age < D.ages.indexOf("Silurian")) toast("志留纪之前陆地不可进入：所有生物都在水中");
  };

  // ---------- environment helpers ----------
  function envOf(def) {
    const st = N.styleOf(def);
    if (st === "Fixed") return "fixed";
    if (st === "Soar" || st === "Swarm") return "fly";
    return def.habitats.every(N.isWaterKind) ? "water" : "land";
  }
  const hasWater = def => def.habitats.some(N.isWaterKind);
  const hasLand = def => def.habitats.some(h => !N.isWaterKind(h));
  function inScope(def, scope, a = age) {
    if (scope === "now") return def.age === a;
    if (scope === "alive") return def.age <= a && def.lastAge >= a;
    if (scope === "upto") return def.age <= a;
    if (scope === "prev") return def.age === a || def.age === a - 1;
    return true;
  }

  // ---------- map generation ----------
  function genKinds(w, h, preset, r) {
    const weights = {
      land: { Plain: 3, Hill: 1.4, Wetland: 1.4, Rainforest: 1.4, Savanna: 1.4, Steppe: 1.2, Desert: 0.6, Mountain: 0.35, FreshWater: 0.6, Tundra: 0.3 },
      sea: { SaltWater: 1 },
      coast: { SaltWater: 3, FreshWater: 0.4, Plain: 1.2, Wetland: 0.8, Rainforest: 0.6, Savanna: 0.5, Hill: 0.4 },
      plain: { Plain: 1 },
    }[preset];
    const half = Math.ceil(w / 2);
    const seeds = [];
    const n = Math.max(3, Math.round(w * h / 7));
    for (let i = 0; i < n; i++) seeds.push({ q: r() * half, r: r() * h, k: weights ? pickW(r, weights) : MAP_KINDS[Math.floor(r() * MAP_KINDS.length)] });
    const kinds = new Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < half; x++) {
      let best = null, bd = 1e9;
      if (preset === "random") best = { k: MAP_KINDS[Math.floor(r() * MAP_KINDS.length)] };
      else for (const s of seeds) { const d = (s.q - x) ** 2 + (s.r - y) ** 2; if (d < bd) { bd = d; best = s; } }
      kinds[y * w + x] = best.k;
      kinds[y * w + (w - 1 - x)] = best.k; // mirrored: both sides get the same ground
    }
    return kinds;
  }

  // ---------- sandbox state ----------
  let setup = null;
  try { setup = JSON.parse(localStorage.getItem(LS.S) || "null"); } catch (e) { }
  if (!setup || !setup.kinds) setup = { w: 8, h: 8, age, kinds: genKinds(8, 8, "land", newRng()), units: [] };
  setup.age = age;
  $("mapSize").value = setup.w;
  let game = null;
  let mode = "select", brush = "Plain", placeSide = 0, placeDef = null;
  let selUnit = null, selTile = null, cycle = 0;
  let infoTarget = null; // what the right panel shows: {type:'unit',uid} | {type:'tile',i} | {type:'species',id}

  function buildGame(s, randomPlacement, r) {
    const g = new N.Game(s.w, s.h, s.age, s.kinds);
    g.sides = 2;
    if (!randomPlacement) {
      for (const u of s.units) { const def = N.byId.get(u.id); if (def && g.nicheFree(def, u.cell)) g.add(def, u.cell, u.side); }
    } else {
      for (const u of s.units) {
        const def = N.byId.get(u.id); if (!def) continue;
        const cols = u.side === 0 ? [0, Math.max(1, Math.floor(s.w * 0.4))] : [s.w - Math.max(1, Math.floor(s.w * 0.4)), s.w];
        const cand = g.cells.filter(c => c.q >= cols[0] && c.q < cols[1] && N.canPlace(def, c, s.age) && g.nicheFree(def, c.i));
        const best = cand.filter(c => N.fitsHabitat(def, c, s.age));
        const pool = best.length ? best : cand;
        if (pool.length) g.add(def, pool[Math.floor(r() * pool.length)].i, u.side);
      }
    }
    return g;
  }
  function rebuild() { game = buildGame(setup, false); selUnit = null; render(); }
  function saveSetup() { save(LS.S, setup); }
  // Edits made on the board before play begins become the setup
  function setupFromGame() {
    setup.units = game.groups.map(g => ({ id: g.def.id, cell: g.cell, side: g.side }));
    setup.kinds = game.cells.map(c => c.kind);
    saveSetup();
  }
  const pristine = () => game.turn === 1 && game.current === 0 && !game.groups.some(g => g.acted || g.fought || g.hp < g.stats.hp) && !game.log.length;

  // ---------- swatches / mode / side ----------
  const sw = $("swatches");
  for (const k of MAP_KINDS) {
    const d = document.createElement("div");
    d.className = "sw" + (k === brush ? " on" : ""); d.style.background = T(k).color; d.dataset.name = T(k).zh; d.dataset.k = k;
    d.onclick = () => { brush = k; setMode("paint"); [...sw.children].forEach(c => c.classList.toggle("on", c.dataset.k === k)); };
    sw.appendChild(d);
  }
  function setMode(m) { mode = m; [...$("mode").children].forEach(b => b.classList.toggle("on", b.dataset.m === m)); selUnit = null; render(); }
  $("mode").onclick = e => { const b = e.target.closest("button"); if (b) setMode(b.dataset.m); };
  $("sidePick").onclick = e => { const b = e.target.closest("button"); if (!b) return; placeSide = +b.dataset.s; [...$("sidePick").children].forEach(c => c.classList.toggle("on", c === b)); };
  $("genMap").onclick = () => {
    const n = +$("mapSize").value;
    setup = { w: n, h: n, age, kinds: genKinds(n, n, $("mapPreset").value, newRng()), units: setup.w === n ? setup.units : [] };
    // drop units that can no longer stand where they were
    setup.units = setup.units.filter(u => { const d = N.byId.get(u.id); return d && N.canPlace(d, { kind: setup.kinds[u.cell] }, age); });
    saveSetup(); rebuild();
  };

  // ---------- species list ----------
  function renderList() {
    const q = $("spSearch").value.trim().toLowerCase(), scope = $("spScope").value, env = $("spEnv").value;
    const list = D.species.filter(s => inScope(s, scope) && (!env || envOf(s) === env)
      && (!q || s.zh.toLowerCase().includes(q) || s.en.toLowerCase().includes(q) || s.sci.toLowerCase().includes(q) || s.groupZh.toLowerCase().includes(q) || s.group.toLowerCase().includes(q)))
      .sort((a, b) => a.age - b.age || N.power(N.statsOf(b)) - N.power(N.statsOf(a)));
    $("spCount").textContent = `${list.length} 个物种 · 点击选中后在地图上放置`;
    const box = $("spList");
    box.innerHTML = list.slice(0, 400).map(s => {
      const st = N.statsOf(s);
      return `<div class="sp${placeDef === s ? " on" : ""}" data-id="${s.id}"><img loading="lazy" src="${img(s.id)}" onerror="this.style.visibility='hidden'">
        <div class="nm"><b>${esc(s.zh)}</b><span>${esc(AGE_ZH[s.age])} · ${esc(dietZh(s.diet))} · ${esc(STYLE_ZH[s.style] || s.style)}</span></div>
        <div class="stat3">攻 ${st.attack} 防 ${st.defense}<br>HP ${st.hp} 行 ${st.moves}</div></div>`;
    }).join("") + (list.length > 400 ? `<div class="empty">还有 ${list.length - 400} 个，请用搜索缩小范围</div>` : "");
  }
  $("spList").onclick = e => {
    const el = e.target.closest(".sp"); if (!el) return;
    placeDef = N.byId.get(el.dataset.id);
    [...$("spList").children].forEach(c => c.classList.toggle("on", c === el));
    setMode("place");
    showInfo({ type: "species", id: placeDef.id });
  };
  ["spSearch", "spScope", "spEnv"].forEach(id => $(id).addEventListener("input", renderList));

  // ---------- board rendering ----------
  const svg = $("map");
  let geo = null;
  function layout() {
    const wrap = $("mapwrap").getBoundingClientRect();
    const w = game.w, h = game.h;
    const s = Math.max(12, Math.min((wrap.width - 30) / (Math.sqrt(3) * (w + 0.5)), (wrap.height - 30) / (1.5 * h + 0.5)));
    const W = Math.sqrt(3) * s * (w + 0.5), H = s * (1.5 * h + 0.5);
    svg.setAttribute("viewBox", `0 0 ${W + 20} ${H + 20}`);
    geo = { s, ox: 10 + Math.sqrt(3) * s / 2, oy: 10 + s };
  }
  const center = c => [geo.ox + Math.sqrt(3) * geo.s * (c.q + 0.5 * (c.r & 1)), geo.oy + 1.5 * geo.s * c.r];
  const hexPts = (x, y, s) => [...Array(6)].map((_, k) => { const a = Math.PI / 180 * (60 * k - 30); return `${(x + s * Math.cos(a)).toFixed(1)},${(y + s * Math.sin(a)).toFixed(1)}`; }).join(" ");

  let reachCache = null;
  function render() {
    if (!game) return;
    layout();
    const s = geo.s;
    const sel = selUnit && game.groups.find(g => g.uid === selUnit);
    if (!sel) selUnit = null;
    reachCache = sel && sel.side === game.current && !game.over ? game.reach(sel) : null;
    const attackable = new Set();
    if (reachCache) for (const [from, r] of reachCache) if (!r.passOnly && r.steps < sel.actions && sel.attacks > 0) {
      const save = [sel.cell, sel.niche]; sel.cell = from; sel.niche = N.nicheOf(sel.def, game.cells[from], game.age);
      for (const t of game.targetsFrom(sel, from)) if (game.canFight(sel, t.def)) attackable.add(t.tile);
      [sel.cell, sel.niche] = save;
    }
    let out = `<defs><clipPath id="cc" clipPathUnits="objectBoundingBox"><circle cx=".5" cy=".5" r=".5"/></clipPath></defs>`;
    for (const c of game.cells) {
      const [x, y] = center(c);
      out += `<polygon class="hex${selTile === c.i ? " sel" : ""}" data-i="${c.i}" points="${hexPts(x, y, s * 0.98)}" fill="${T(c.kind).color}"/>`;
      if (game.hidden(c.i)) out += `<polygon points="${hexPts(x, y, s * 0.98)}" fill="#111" opacity=".7" pointer-events="none"/>`;
      if (s > 26) out += `<text class="coord" x="${x}" y="${y + s * 0.82}" text-anchor="middle">${c.q},${c.r}</text>`;
    }
    if (reachCache) for (const [i, r] of reachCache) if (i !== sel.cell && !r.passOnly) { const [x, y] = center(game.cells[i]); out += `<polygon class="reach" points="${hexPts(x, y, s * 0.9)}"/>`; }
    for (const i of attackable) { const [x, y] = center(game.cells[i]); out += `<polygon class="atk" points="${hexPts(x, y, s * 0.86)}"/>`; }
    // units
    const byCell = new Map();
    for (const g of game.groups) { if (!byCell.has(g.cell)) byCell.set(g.cell, []); byCell.get(g.cell).push(g); }
    for (const [i, gs] of byCell) {
      const [cx, cy] = center(game.cells[i]);
      const n = gs.length, rad = n === 1 ? s * 0.6 : n === 2 ? s * 0.44 : s * 0.36;
      gs.forEach((g, k) => {
        const ang = n === 1 ? 0 : (Math.PI * 2 * k) / n - Math.PI / 2, off = n === 1 ? 0 : s * 0.38;
        const x = cx + off * Math.cos(ang), y = cy + off * Math.sin(ang) * 0.9;
        const col = SIDE_COLORS[g.side], isSel = g.uid === selUnit;
        const hp = Math.max(0, g.hp / g.stats.hp);
        const spent = g.side === game.current && (g.actions <= 0) ? 0.55 : 1;
        out += `<g class="unit" data-uid="${g.uid}" opacity="${spent}">
          <circle cx="${x}" cy="${y}" r="${rad + 3}" fill="${col}" ${isSel ? 'stroke="#ffeb3b" stroke-width="4"' : ""}/>
          <image href="${img(g.def.id)}" x="${x - rad}" y="${y - rad}" width="${rad * 2}" height="${rad * 2}" clip-path="url(#cc)" preserveAspectRatio="xMidYMid slice"/>
          <rect x="${x - rad}" y="${y + rad + 4}" width="${rad * 2}" height="${Math.max(3, s * 0.08)}" fill="#0008" rx="2"/>
          <rect x="${x - rad}" y="${y + rad + 4}" width="${rad * 2 * hp}" height="${Math.max(3, s * 0.08)}" fill="${hp > 0.5 ? "#4cc06d" : hp > 0.25 ? "#e3b336" : "#e0473b"}" rx="2"/>
          ${g.poisonTurns > 0 ? `<text x="${x + rad * 0.7}" y="${y - rad * 0.6}" font-size="${s * 0.3}">☠</text>` : ""}
          ${g.held > 0 ? `<text x="${x - rad * 1.1}" y="${y - rad * 0.6}" font-size="${s * 0.3}">⛓</text>` : ""}
        </g>`;
      });
    }
    svg.innerHTML = out;
    renderTurn();
    renderLog();
    renderInfo();
  }

  function renderTurn() {
    const alive = game.sidesAlive();
    const counts = [0, 1].map(sd => game.groups.filter(g => g.side === sd).length);
    $("turnInfo").innerHTML = game.over
      ? `第 ${game.turn} 回合 · <span style="color:${SIDE_COLORS[game.winner] || "#555"}">${game.winner >= 0 ? SIDE_NAMES[game.winner] + "获胜" : "平局"}</span>`
      : `第 ${game.turn} 回合 · 当前：<span style="color:${SIDE_COLORS[game.current]}">${SIDE_NAMES[game.current]}</span> <span class="muted" style="font-weight:400">（红 ${counts[0]} / 蓝 ${counts[1]}）</span>`;
    ["btnEnd", "btnAiPhase", "btnAuto"].forEach(id => ($(id).disabled = game.over || alive.length < 2));
  }
  function renderLog() {
    const box = $("log");
    box.innerHTML = game.log.length ? game.log.map(l => `<div class="${l.kind}"><span class="t">T${l.turn}</span>${esc(l.msg)}</div>`).join("")
      : `<div class="muted">战斗记录会显示在这里。放置单位：在左侧物种库选中物种 → 点击地图。操作：选中己方单位 → 白色高亮可移动，红色虚线可攻击。</div>`;
    box.scrollTop = box.scrollHeight;
  }

  // ---------- board interaction ----------
  svg.addEventListener("click", e => {
    const u = e.target.closest(".unit"), h = e.target.closest(".hex");
    let i = u ? game.groups.find(g => g.uid === +u.dataset.uid)?.cell : h ? +h.dataset.i : null;
    if (i == null) return;
    clickTile(i, u ? +u.dataset.uid : null);
  });
  let painting = false;
  svg.addEventListener("mousedown", e => { if (mode === "paint") { painting = true; } });
  window.addEventListener("mouseup", () => { if (painting) { painting = false; setupFromGame(); } });
  svg.addEventListener("mousemove", e => {
    const h = e.target.closest(".hex"), u = e.target.closest(".unit");
    if (painting && h) { const c = game.cells[+h.dataset.i]; if (c.kind !== brush) { c.kind = brush; refreshNiches(); render(); } return; }
    hover(e, u, h);
  });
  svg.addEventListener("mouseleave", () => tip(null));

  function refreshNiches() { for (const g of game.groups) g.niche = N.nicheOf(g.def, game.cells[g.cell], game.age); }

  function clickTile(i, uid) {
    const cell = game.cells[i];
    if (mode === "paint") { cell.kind = brush; refreshNiches(); setupFromGame(); render(); return; }
    if (mode === "erase") {
      const gs = game.groupsAt(i);
      if (gs.length) { game.remove(uid ? gs.find(g => g.uid === uid) || gs[0] : gs[gs.length - 1]); setupFromGame(); render(); }
      return;
    }
    if (mode === "place") {
      if (!placeDef) { toast("先在左侧物种库选择一个物种"); return; }
      if (!N.canPlace(placeDef, cell, game.age)) {
        toast(N.styleOf(placeDef) === "Fixed" ? `${placeDef.zh} 是固着生物，只能放在其栖息地` : `${placeDef.zh} 无法进入${T(cell.kind).zh}` + (game.age < 3 && !N.isWaterKind(cell.kind) ? "（志留纪前陆地封闭）" : ""));
        return;
      }
      if (!game.groupsAt(i).every(o => o.side === placeSide)) { toast("一格只能有一个阵营的单位"); return; }
      if (!game.nicheFree(placeDef, i)) { toast(`该地块的“${NICHE_ZH[N.nicheOf(placeDef, cell, game.age)]}”生态位已被占用`); return; }
      if (!pristine()) { toast("对局已开始：放置的单位只在本局有效，重置后消失"); }
      const g = game.add(placeDef, i, placeSide);
      if (pristine()) setupFromGame();
      selTile = i; showInfo({ type: "unit", uid: g.uid }); render();
      return;
    }
    // select / operate
    const sel = selUnit && game.groups.find(g => g.uid === selUnit);
    if (sel && sel.side === game.current && !game.over && reachCache) {
      // attack?
      const d = game.defender(sel, i);
      if (d && d !== sel) {
        const from = bestAttackFrom(sel, i);
        if (from != null) {
          if (from !== sel.cell) game.move(sel, from, reachCache);
          game.strike(sel, i);
          afterAction(); return;
        }
      }
      const r = reachCache.get(i);
      if (r && i !== sel.cell && !r.passOnly && !game.groupsAt(i).some(o => game.foes(sel, o) && game.layer(o) === N.layerOfNiche(N.nicheOf(sel.def, cell, game.age)))) {
        game.move(sel, i, reachCache); afterAction(); return;
      }
    }
    // pick something to show
    const gs = game.groupsAt(i);
    const again = selTile === i;
    selTile = i;
    if (uid) { selUnit = uid; showInfo({ type: "unit", uid }); }
    else if (gs.length) { cycle = (again ? cycle + 1 : 0) % gs.length; selUnit = gs[cycle].uid; showInfo({ type: "unit", uid: selUnit }); }
    else { selUnit = null; showInfo({ type: "tile", i }); }
    render();
  }

  // The tile to strike tile i from: where it stands if next to it, else the reachable neighbour that costs least
  function bestAttackFrom(g, i) {
    if (g.attacks <= 0 || g.actions <= 0) return null;
    let best = null;
    for (const [from, r] of reachCache) {
      if (r.passOnly || r.steps >= g.actions || !game.nb[from].includes(i)) continue;
      const save = [g.cell, g.niche]; g.cell = from; g.niche = N.nicheOf(g.def, game.cells[from], game.age);
      const d = game.defender(g, i);
      [g.cell, g.niche] = save;
      if (!d || !game.canFight(g, d)) continue;
      const cost = r.steps * 10 + r.hurt;
      if (!best || cost < best.cost) best = { from, cost };
    }
    return best ? best.from : null;
  }

  function afterAction() {
    game.checkOver();
    if (game.over) toast(game.winner >= 0 ? `${SIDE_NAMES[game.winner]}获胜！` : "平局");
    render();
  }

  function hover(e, u, h) {
    if (!h && !u) { tip(null); return; }
    const sel = selUnit && game.groups.find(g => g.uid === selUnit);
    if (u) {
      const g = game.groups.find(x => x.uid === +u.dataset.uid);
      if (!g) return;
      let html = `<b>${esc(g.def.zh)}</b> <span style="color:${SIDE_COLORS[g.side]}">●</span> ${SIDE_NAMES[g.side]}<br>HP ${g.hp}/${g.stats.hp} · 攻 ${g.stats.attack} 防 ${g.stats.defense} · 行动 ${g.actions}/${game.maxActions(g)}`;
      if (sel && sel !== g && sel.side === game.current && game.foes(sel, g) && reachCache) {
        const from = bestAttackFrom(sel, g.cell);
        if (from != null) {
          const save = [sel.cell, sel.niche, sel.hp]; const r = reachCache.get(from);
          sel.cell = from; sel.niche = N.nicheOf(sel.def, game.cells[from], game.age); sel.hp -= r.hurt;
          const d = game.defender(sel, g.cell);
          const f = game.predict(sel, d, r.steps > 0);
          [sel.cell, sel.niche, sel.hp] = save;
          html += `<hr style="border-color:#fff3">攻击预测（${esc(d.def.zh)}）：` + (f.flees ? `<b>对方会喷墨逃走</b>，双方都不受伤害` : f.eats ? `<b>直接捕食</b>，回复 ${f.dealt} HP` :
            `造成 <b>${f.dealt}</b>${f.kills ? "（击杀）" : ""}，反受 <b>${f.back}</b>${f.ambush ? "（伏击无反击）" : ""}`) + (r.steps ? `<br>需先移动 ${r.steps} 格` + (r.hurt ? `，地形伤害 ${r.hurt}` : "") : "");
        } else if (!game.canFight(sel, g)) html += `<hr style="border-color:#fff3">体型差距过大，无法交战`;
      }
      tip(html, e);
    } else {
      const c = game.cells[+h.dataset.i];
      tip(`${esc(T(c.kind).zh)} (${c.q},${c.r})` + (reachCache && reachCache.has(c.i) && reachCache.get(c.i).hurt ? `<br>移动到此损失 ${reachCache.get(c.i).hurt} HP` : ""), e);
    }
  }

  // ---------- turn controls ----------
  $("btnEnd").onclick = () => { game.endPhase(); selUnit = null; afterAction(); };
  $("btnAiPhase").onclick = () => { N.aiPhase(game); game.endPhase(); selUnit = null; afterAction(); };
  $("btnAuto").onclick = () => { N.autoPlay(game, 40); selUnit = null; afterAction(); };
  $("btnReset").onclick = () => rebuild();
  $("btnClear").onclick = () => { setup.units = []; saveSetup(); rebuild(); };

  $("btnBatch").onclick = () => {
    const n = Math.max(2, +$("batchN").value || 100), rand = $("batchRand").checked;
    if (setup.units.filter(u => u.side === 0).length === 0 || setup.units.filter(u => u.side === 1).length === 0) { toast("红蓝双方都至少需要一个单位"); return; }
    const res = { wins: [0, 0], draw: 0, turns: 0, surv: new Map() };
    const keyOf = (side, id) => side + ":" + id;
    let i = 0;
    const r = newRng();
    const step = () => {
      const t0 = performance.now();
      while (i < n && performance.now() - t0 < 40) {
        const g = buildGame(setup, rand, r);
        g.first = g.current = i % 2;
        const start = g.groups.map(x => ({ x, k: keyOf(x.side, x.def.id) }));
        N.autoPlay(g, 40);
        if (g.winner >= 0) res.wins[g.winner]++; else res.draw++;
        res.turns += g.turn;
        for (const { x, k } of start) {
          const e = res.surv.get(k) || { n: 0, alive: 0, hp: 0 };
          e.n++; if (g.groups.includes(x)) { e.alive++; e.hp += x.hp / x.stats.hp; }
          res.surv.set(k, e);
        }
        i++;
      }
      $("turnInfo").textContent = `批量模拟中… ${i}/${n}`;
      if (i < n) setTimeout(step, 0); else { renderTurn(); showBatch(res, n, rand); }
    };
    step();
  };

  function showBatch(res, n, rand) {
    const rows = [...res.surv.entries()].sort().map(([k, e]) => {
      const [side, id] = k.split(":"); const def = N.byId.get(id);
      return `<tr><td><span class="side-dot" style="background:${SIDE_COLORS[side]}"></span></td><td><img class="thumb" style="width:26px;height:26px" src="${img(id)}"> ${esc(def.zh)}</td><td>${pct(e.alive / e.n)}</td><td>${e.alive ? pct(e.hp / e.alive) : "-"}</td></tr>`;
    }).join("");
    modal(`<h3 style="margin-top:0">批量模拟结果（${n} 局${rand ? "，随机布阵" : "，固定布阵"}，先手轮换）</h3>
      <div class="cards">
        <div class="card"><b style="color:var(--red)">${pct(res.wins[0] / n)}</b><span>红方胜 (${res.wins[0]})</span></div>
        <div class="card"><b style="color:var(--blue)">${pct(res.wins[1] / n)}</b><span>蓝方胜 (${res.wins[1]})</span></div>
        <div class="card"><b>${pct(res.draw / n)}</b><span>平局/超时 (${res.draw})</span></div>
        <div class="card"><b>${(res.turns / n).toFixed(1)}</b><span>平均回合数</span></div>
      </div>
      <table class="t"><tr><th></th><th>物种</th><th>存活率</th><th>存活者平均剩余 HP</th></tr>${rows}</table>
      <p class="muted">超过 40 回合按剩余强度（强度 × HP 比例）判定，差距 &lt; 5% 记平局。</p>
      <div style="text-align:right"><button class="b" data-close="1">关闭</button></div>`);
  }

  // ---------- info panel ----------
  function showInfo(t) { infoTarget = t; renderInfo(); }
  function renderInfo() {
    const box = $("info");
    const t = infoTarget;
    if (t?.type === "unit") {
      const g = game.groups.find(x => x.uid === t.uid);
      if (g) { box.innerHTML = speciesHtml(g.def, g); return; }
    }
    if (t?.type === "species") { box.innerHTML = speciesHtml(N.byId.get(t.id)); return; }
    if (t?.type === "tile" || selTile != null) { box.innerHTML = tileHtml(game.cells[t?.i ?? selTile]); return; }
    box.innerHTML = `<div class="empty">点击地块查看地块数据<br>点击动物查看动物数据<br><br>左侧选中物种后点击地图放置；<br>“选择/操作”模式下选中己方单位，<br>点击高亮地块移动，点击红框攻击。</div>`;
  }

  function tileHtml(c) {
    if (!c) return "";
    const t = T(c.kind);
    const gs = game.groupsAt(c.i);
    const niches = N.isWaterKind(c.kind) ? ["SeaSurface", "Plankton", "FilterFeeder", "Predator", "Benthic"].concat(game.age >= 8 ? ["Grazer"] : [])
      : c.kind === "Mountain" ? ["Summit"] : ["Microbe", "Herbivore", "Carnivore", "Scavenger", "Underground"].concat(game.age >= 9 ? ["Pollinator"] : []);
    const fitting = D.species.filter(s => inScope(s, "alive", game.age) && N.fitsHabitat(s, c, game.age)).length;
    return `<div class="sec"><div class="info-head"><div style="width:72px;height:72px;border-radius:10px;background:${t.color};flex:none"></div>
      <div><h2>${esc(t.zh)}</h2><div class="sub">${c.kind} · 坐标 (${c.q}, ${c.r})</div></div></div></div>
      <div class="sec"><div class="kv">
        <div>类别</div><div>${N.isWaterKind(c.kind) ? "水域" : "陆地"}${c.kind === "Mountain" ? "（仅山地物种可进入）" : ""}</div>
        <div>可进入</div><div>${N.isWaterKind(c.kind) ? "游泳、水面漂浮、漂流、飞行、群飞" : game.age < 3 ? "志留纪前陆地封闭" : "陆行、飞行、群飞、陆生微生物"}</div>
        <div>非栖息地惩罚</div><div>${N.isWaterKind(c.kind) ? `每回合 ${pct(P.stressWater)} 最大 HP` : ["IceSheet", "Desert", "Tundra"].includes(c.kind) ? `每回合 ${pct(P.stressHarsh)} 最大 HP（严酷）` : c.kind === "Mountain" ? "无" : `每回合 ${pct(P.stressOther)} 最大 HP`}</div>
        <div>生态位</div><div>${niches.map(n => `<span class="tag${gs.some(g => g.niche === n) ? " green" : ""}">${NICHE_ZH[n]}</span>`).join("")}</div>
        ${game.hidden(c.i) ? `<div>墨汁</div><div><span class="tag red">被墨汁遮蔽到第 ${game.inked.get(c.i)} 回合结束：看不见、不能攻击</span></div>` : ""}
        <div>当前时代栖息</div><div>${fitting} 个物种以此为栖息地</div>
      </div></div>
      <div class="sec"><h3>地块上的单位（${gs.length}）</h3>${gs.length ? gs.map(g => `<div class="sp" data-uid="${g.uid}" onclick="NHUI.pick(${g.uid})"><img src="${img(g.def.id)}"><div class="nm"><b>${esc(g.def.zh)}</b><span style="color:${SIDE_COLORS[g.side]}">${SIDE_NAMES[g.side]}</span> · <span>${NICHE_ZH[g.niche]}</span></div><div class="stat3">HP ${g.hp}/${g.stats.hp}</div></div>`).join("") : `<div class="muted">空</div>`}</div>`;
  }

  function speciesHtml(def, g) {
    if (!def) return "";
    const st = g ? g.stats : N.statsOf(def), raw = N.raw(def), era = N.era(def);
    const pw = N.power(st), med = N.medianOf(def.age);
    const peers = D.species.filter(s => s.age === def.age).map(s => N.power(N.statsOf(s))).sort((a, b) => a - b);
    const rank = peers.filter(p => p < pw).length / Math.max(1, peers.length - 1);
    const abil = N.abilitiesOf(def).map(id => N.abilityById.get(id));
    const cell = g ? game.cells[g.cell] : null;
    const niche = g ? g.niche : N.nicheOf(def, { kind: def.habitats[0] || "Plain" }, Math.max(age, def.age));
    const ov = N.getOverrides()[def.id];
    let live = "";
    if (g) {
      const fed = game.hasFood(g), stress = N.stressOf(def, cell);
      live = `<div class="sec"><h3>当前状态 · <span style="color:${SIDE_COLORS[g.side]}">${SIDE_NAMES[g.side]}</span></h3>
        <div class="hpbar"><i style="width:${(100 * g.hp / st.hp).toFixed(0)}%"></i></div>
        <div class="kv" style="margin-top:6px">
          <div>HP</div><div>${g.hp} / ${st.hp}</div>
          <div>行动</div><div>${g.actions} / ${game.maxActions(g)}${g.attacks ? "" : "（本回合已攻击）"}</div>
          <div>所在</div><div>${esc(T(cell.kind).zh)} (${cell.q},${cell.r}) · ${NICHE_ZH[g.niche]} · ${LAYER_ZH[game.layer(g)]}</div>
          <div>食物</div><div>${fed ? '<span class="tag green">有食物</span>' : `<span class="tag red">无食物：每回合 -${pct(P.starveLoss)} HP</span>`}</div>
          <div>地形</div><div>${stress ? `<span class="tag red">非栖息地：每回合 -${pct(stress)} HP</span>` : '<span class="tag green">适宜</span>'}</div>
          ${g.poisonTurns ? `<div>中毒</div><div>每回合 -${Math.ceil(g.poisonPer)} HP，剩 ${g.poisonTurns} 回合</div>` : ""}
          ${g.held ? `<div>被控制</div><div>下回合无法行动</div>` : ""}
          ${g.stationed ? `<div>驻守</div><div>下回合回复 ${pct(P.healPerTurn * (N.has(g, "regeneration") ? 2 : 1))} HP</div>` : ""}
        </div></div>`;
    }
    return `<div class="sec"><div class="info-head"><img src="${img(def.id)}" onerror="this.style.visibility='hidden'">
      <div><h2>${esc(def.zh)}</h2><div class="sub">${esc(def.en)}<br><i>${esc(def.sci)}</i><br>${esc(def.groupZh)} · ${esc(AGE_ZH[def.age])}${def.lastAge !== def.age ? "–" + AGE_ZH[def.lastAge] : ""}</div></div></div></div>
      ${live}
      <div class="sec"><h3>战斗数值（平衡后）${ov ? ' <span class="tag red">已覆盖</span>' : ""}</h3>
        <div class="stats"><div><b>${st.attack}</b><span>攻击</span></div><div><b>${st.defense}</b><span>防御</span></div><div><b>${st.hp}</b><span>HP</span></div><div><b>${st.moves}${N.abilitiesOf(def).includes("sprint") ? "+1" : ""}</b><span>行动/回合</span></div></div>
        <div class="kv" style="margin-top:8px">
          <div>强度</div><div>${fmt(pw)}（本时代中位 ${fmt(med)}，超过 ${pct(rank)} 的同期物种）</div>
          <div>时代系数</div><div>×${era.toFixed(2)}（伤害再乘一次）</div>
          <div>原始值</div><div>攻 ${raw.attack} 防 ${raw.defense} HP ${raw.hp}（公式：${raw.formula.attack}/${raw.formula.defense}/${raw.formula.hp}${def.attack ? "，species.json 手调" : ""}）</div>
          <div>体型</div><div>${def.sizeCm >= 100 ? (def.sizeCm / 100).toFixed(def.sizeCm >= 1000 ? 0 : 1) + " m" : def.sizeCm + " cm"}（只能与 1/${P.maxSizeRatio}–${P.maxSizeRatio} 倍体型交战）</div>
        </div></div>
      <div class="sec"><h3>生态</h3><div class="kv">
        <div>食性</div><div>${esc(dietZh(def.diet))}${def.mainDiet ? "（主要：" + esc(dietZh(def.mainDiet)) + "）" : ""} · ${FOOD_ZH[N.foodSource(def)]}</div>
        ${def.prey.length ? `<div>猎物</div><div>${def.prey.map(p => `<span class="tag">${esc(tokenZh(p))}</span>`).join("")}</div>` : (["Prey", "ForageOrPrey"].includes(N.foodSource(def)) ? `<div>猎物</div><div><span class="tag red">无（只能按清单取食）</span></div>` : "")}
        ${def.hosts.length ? `<div>宿主</div><div>${def.hosts.map(p => `<span class="tag">${esc(tokenZh(p))}</span>`).join("")}</div>` : ""}
        ${(() => {
          const mates = D.species.filter(o => o.id !== def.id && o.age <= def.lastAge && def.age <= o.lastAge);
          const tags = l => l.map(o => `<span class="tag">${esc(o.zh)}</span>`).join("");
          const hunters = mates.filter(o => N.isPrey(o, def)), parasites = mates.filter(o => o.diet === "Parasite" && N.isHost(o, def));
          return (hunters.length ? `<div>天敌</div><div>${tags(hunters)}</div>` : "") + (parasites.length ? `<div>寄生者</div><div>${tags(parasites)}</div>` : "");
        })()}
        <div>移动方式</div><div>${STYLE_ZH[def.style] || def.style}</div>
        <div>生态位</div><div>${NICHE_ZH[niche]} · ${LAYER_ZH[N.layerOfNiche(niche)]}</div>
        <div>栖息地</div><div>${def.habitats.map(h => `<span class="tag" style="border-left:8px solid ${T(h)?.color}">${esc(T(h)?.zh || h)}</span>`).join("")}</div>
      </div></div>
      <div class="sec"><h3>特殊能力（${abil.length}）</h3>${abil.length ? abil.map(a => `<div class="ab"><b>${esc(a.name)}</b>${a.unlock ? ' <span class="tag">玩家需解锁</span>' : ""}<br>${esc(a.desc)}</div>`).join("") : '<div class="muted">无</div>'}</div>
      <div class="sec"><h3>百科</h3><div class="desc">${esc(def.desc)}</div>
        <div class="row" style="margin-top:8px"><button class="b" onclick="NHUI.edit('${def.id}')">编辑数值</button></div></div>`;
  }

  window.NHUI = {
    pick(uid) { selUnit = uid; showInfo({ type: "unit", uid }); render(); },
    edit(id) { switchView("params"); openOverride(id); },
    showSpecies(id) { modal(`<div style="max-height:70vh;overflow-y:auto">${speciesHtml(N.byId.get(id))}</div><div style="text-align:right;margin-top:8px"><button class="b" data-close="1">关闭</button></div>`); },
  };

  // ---------- tabs ----------
  function switchView(v) {
    document.querySelectorAll("#tabs button").forEach(b => b.classList.toggle("on", b.dataset.v === v));
    document.querySelectorAll(".view").forEach(s => s.classList.toggle("on", s.id === "v-" + v));
    if (v === "sandbox") render();
    if (v === "params") renderParams();
  }
  $("tabs").onclick = e => { const b = e.target.closest("button"); if (b) switchView(b.dataset.v); };
  window.addEventListener("resize", () => render());

  // ---------- matrix ----------
  let mx = null;
  $("mxRun").onclick = () => {
    const scope = $("mxScope").value, env = $("mxEnv").value, playable = $("mxPlayable").checked;
    const pool = D.species.filter(s => inScope(s, scope) && (!playable || s.playable) && (!env || (env === "water" ? hasWater(s) : hasLand(s))))
      .filter(s => !(age < 3 && !hasWater(s)));
    if (pool.length < 2) { toast("物种太少"); return; }
    const n = pool.length, score = new Float32Array(n * n).fill(NaN);
    let i = 0;
    $("mxRun").disabled = true;
    const step = () => {
      const t0 = performance.now();
      while (i < n && performance.now() - t0 < 50) {
        for (let j = i + 1; j < n; j++) {
          const m = N.matchup(pool[i], pool[j]);
          if (m.score != null) { score[i * n + j] = m.score; score[j * n + i] = 1 - m.score; }
        }
        i++;
      }
      $("mxProg").style.width = pct(i / n);
      $("mxStatus").textContent = `${i}/${n}`;
      if (i < n) setTimeout(step, 0);
      else { $("mxRun").disabled = false; mx = { pool, score, n }; renderMatrix(); }
    };
    step();
  };

  function renderMatrix() {
    const { pool, score, n } = mx;
    const rows = pool.map((s, i) => {
      let sum = 0, cnt = 0, w = 0, d = 0, l = 0;
      for (let j = 0; j < n; j++) { const v = score[i * n + j]; if (Number.isNaN(v)) continue; sum += v; cnt++; if (v > 0.5) w++; else if (v < 0.5) l++; else d++; }
      return { s, i, mean: cnt ? sum / cnt : NaN, cnt, w, d, l, power: N.power(N.statsOf(s)) };
    });
    rows.sort((a, b) => (Number.isNaN(b.mean) ? -1 : b.mean) - (Number.isNaN(a.mean) ? -1 : a.mean));
    mx.order = rows.map(r => r.i);
    const valid = rows.filter(r => r.cnt >= 3);
    const strong = valid.filter(r => r.mean > 0.8), weak = valid.filter(r => r.mean < 0.2);
    let pairs = 0; for (let k = 0; k < n * n; k++) if (!Number.isNaN(score[k])) pairs++;
    $("mxCards").innerHTML = `
      <div class="card"><b>${n}</b><span>参与物种</span></div>
      <div class="card"><b>${pct(pairs / Math.max(1, n * (n - 1)))}</b><span>可交战的配对</span></div>
      <div class="card"><b style="color:var(--bad)">${strong.length}</b><span>过强（&gt;80%）</span></div>
      <div class="card"><b>${weak.length}</b><span>过弱（&lt;20%）</span></div>
      <div class="card"><b>${valid.length ? esc(valid[0].s.zh) : "-"}</b><span>最强：${valid.length ? pct(valid[0].mean) : ""}</span></div>`;
    $("mxRank").innerHTML = `<table class="t"><tr><th>#</th><th>物种</th><th>平均胜率</th><th>胜/平/负</th><th>强度</th><th></th></tr>` +
      rows.map((r, k) => `<tr><td>${k + 1}</td><td style="white-space:nowrap"><img class="thumb" style="width:26px;height:26px;vertical-align:middle" src="${img(r.s.id)}"> <a href="#" onclick="NHUI.showSpecies('${r.s.id}');return false">${esc(r.s.zh)}</a> <span class="muted" style="font-size:11px">${esc(dietZh(r.s.diet))}</span></td>
        <td>${Number.isNaN(r.mean) ? '<span class="muted">无对手</span>' : `<span class="bar"><i style="width:${pct(r.mean)};background:${r.mean > 0.8 ? "var(--bad)" : r.mean < 0.2 ? "#9aa" : "var(--accent)"}"></i></span> ${pct(r.mean)}`}</td>
        <td>${r.w}/${r.d}/${r.l}</td><td>${fmt(r.power)}</td>
        <td>${r.cnt >= 3 && r.mean > 0.8 ? '<span class="tag red">过强</span>' : r.cnt >= 3 && r.mean < 0.2 ? '<span class="tag">过弱</span>' : ""}</td></tr>`).join("") + `</table>`;
    // heat map
    const cv = $("mxHeat"), px = Math.max(3, Math.min(14, Math.floor(620 / n)));
    cv.width = cv.height = n * px;
    const ctx = cv.getContext("2d");
    const col = v => {
      if (Number.isNaN(v)) return "#d9d6cf";
      const a = [47, 104, 196], m = [242, 239, 232], b = [200, 69, 59];
      const t = v < 0.5 ? v / 0.5 : (v - 0.5) / 0.5, x = v < 0.5 ? a : m, y = v < 0.5 ? m : b;
      return `rgb(${x.map((c, k) => Math.round(c + (y[k] - c) * t)).join(",")})`;
    };
    mx.order.forEach((ri, y) => mx.order.forEach((ci, x) => { ctx.fillStyle = ri === ci ? "#fff" : col(score[ri * n + ci]); ctx.fillRect(x * px, y * px, px, px); }));
    mx.px = px;
  }
  const heatCell = e => {
    const r = e.target.getBoundingClientRect(), k = e.target.width / r.width;
    const x = Math.floor((e.clientX - r.left) * k / mx.px), y = Math.floor((e.clientY - r.top) * k / mx.px);
    if (x < 0 || y < 0 || x >= mx.n || y >= mx.n) return null;
    return [mx.order[y], mx.order[x]];
  };
  $("mxHeat").addEventListener("mousemove", e => {
    if (!mx) return; const c = heatCell(e); if (!c) return tip(null);
    const [a, b] = c, v = mx.score[a * mx.n + b];
    tip(`<b>${esc(mx.pool[a].zh)}</b> vs <b>${esc(mx.pool[b].zh)}</b><br>` + (a === b ? "自身" : Number.isNaN(v) ? "无法交战（体型差距或不同生态层）" : `行方胜率 ${pct(v)}`), e);
  });
  $("mxHeat").addEventListener("mouseleave", () => tip(null));
  $("mxHeat").addEventListener("click", e => { if (!mx) return; const c = heatCell(e); if (c && c[0] !== c[1]) showDuel(mx.pool[c[0]], mx.pool[c[1]]); });

  function showDuel(a, b) {
    const r = [N.duel(a, b, 0), N.duel(a, b, 1)];
    const res = x => ({ a: `<b style="color:var(--red)">${esc(a.zh)} 胜</b>`, b: `<b style="color:var(--blue)">${esc(b.zh)} 胜</b>`, draw: "平局", nofight: "无法交战（体型差距过大）", nomeet: "不在同一生态层，无法相遇" }[x.result]);
    const logs = x => x.log ? x.log.map(l => `<div class="${l.kind}"><span class="t">T${l.turn}</span>${esc(l.msg.replace(/^红·/, "").replace(/ 红·/g, " ").replace(/ 蓝·/g, " ").replace(/^蓝·/, ""))}</div>`).join("") : "";
    const ground = r[0].ground ? `${T(r[0].ground.ka).zh} vs ${T(r[0].ground.kb).zh}` : "";
    modal(`<div class="vs"><img src="${img(a.id)}"><div><b>${esc(a.zh)}</b><br><span class="muted">攻 ${N.statsOf(a).attack} 防 ${N.statsOf(a).defense} HP ${N.statsOf(a).hp}</span></div>
      <b style="font-size:18px">VS</b><img src="${img(b.id)}"><div><b>${esc(b.zh)}</b><br><span class="muted">攻 ${N.statsOf(b).attack} 防 ${N.statsOf(b).defense} HP ${N.statsOf(b).hp}</span></div></div>
      <div class="muted">地形：${ground}</div>
      <h4>${esc(a.zh)} 先手：${res(r[0])}</h4><div class="logbox" style="height:auto;max-height:180px">${logs(r[0])}</div>
      <h4>${esc(b.zh)} 先手：${res(r[1])}</h4><div class="logbox" style="height:auto;max-height:180px">${logs(r[1])}</div>
      <div class="row" style="justify-content:flex-end;margin-top:10px"><button class="b" id="duelToBoard">在沙盒中摆出</button><button class="b" data-close="1">关闭</button></div>`);
    $("duelToBoard").onclick = () => {
      $("modal").style.display = "none";
      const g = r[0].ground || { ka: "Plain", kb: "Plain" };
      setup = { w: 5, h: 5, age: Math.max(a.age, b.age), kinds: Array(25).fill(g.ka), units: [] };
      for (let k = 0; k < 25; k++) if (k % 5 >= 3) setup.kinds[k] = g.kb;
      setup.units = [{ id: a.id, cell: 11, side: 0 }, { id: b.id, cell: 13, side: 1 }];
      age = setup.age; ageSel.value = age; saveSetup(); rebuild(); switchView("sandbox");
    };
  }

  // ---------- tournament ----------
  let tn = null;
  $("tnRun").onclick = () => {
    const K = Math.max(1, +$("tnK").value), M = Math.max(4, +$("tnM").value), G = Math.max(2, +$("tnG").value);
    const size = +$("tnSize").value, preset = $("tnPreset").value, scope = $("tnScope").value, playable = $("tnPlayable").checked;
    const pool = D.species.filter(s => inScope(s, scope) && (!playable || s.playable) && N.styleOf(s) !== "Fixed"
      && (preset === "sea" ? hasWater(s) && ["Swim", "Float", "Drift", "Soar", "Swarm"].includes(N.styleOf(s)) : preset === "land" ? hasLand(s) && !(age < 3) : true));
    if (pool.length < K * 2) { toast("物种池太小（固着生物不参加锦标赛）"); return; }
    const r = newRng();
    const teams = [], seen = new Set();
    for (let tries = 0; teams.length < M && tries < M * 50; tries++) {
      const t = new Set(); while (t.size < K) t.add(pool[Math.floor(r() * pool.length)]);
      const key = [...t].map(s => s.id).sort().join(",");
      if (!seen.has(key)) { seen.add(key); teams.push({ members: [...t], w: 0, d: 0, l: 0, games: 0 }); }
    }
    const pairs = [];
    for (let a = 0; a < teams.length; a++) for (let b = a + 1; b < teams.length; b++) for (let k = 0; k < G; k++) pairs.push([a, b, k]);
    let i = 0;
    $("tnRun").disabled = true;
    const step = () => {
      const t0 = performance.now();
      while (i < pairs.length && performance.now() - t0 < 50) {
        const [a, b, k] = pairs[i++];
        const swap = k % 2 === 1; // sides and first move change each game
        const L = swap ? b : a, R = swap ? a : b;
        const s = { w: size, h: size, age, kinds: genKinds(size, size, preset, r), units: [] };
        teams[L].members.forEach(m => s.units.push({ id: m.id, side: 0 }));
        teams[R].members.forEach(m => s.units.push({ id: m.id, side: 1 }));
        const g = buildGame(s, true, r);
        g.first = g.current = Math.floor(k / 2) % 2;
        N.autoPlay(g, 40);
        const res = g.winner === 0 ? L : g.winner === 1 ? R : -1;
        for (const t of [a, b]) { teams[t].games++; if (res === -1) teams[t].d++; else if (res === t) teams[t].w++; else teams[t].l++; }
      }
      $("tnProg").style.width = pct(i / pairs.length);
      $("tnStatus").textContent = `${i}/${pairs.length} 局`;
      if (i < pairs.length) setTimeout(step, 0);
      else { $("tnRun").disabled = false; tn = { teams, pool, games: pairs.length }; renderTourney(); }
    };
    step();
  };

  function renderTourney() {
    const { teams } = tn;
    for (const t of teams) t.rate = (t.w + 0.5 * t.d) / Math.max(1, t.games);
    teams.sort((a, b) => b.rate - a.rate);
    const sp = new Map();
    for (const t of teams) for (const m of t.members) { const e = sp.get(m.id) || { def: m, sum: 0, n: 0 }; e.sum += t.rate; e.n++; sp.set(m.id, e); }
    const rows = [...sp.values()].map(e => ({ ...e, rate: e.sum / e.n })).sort((a, b) => b.rate - a.rate);
    const draws = teams.reduce((s, t) => s + t.d, 0) / 2;
    $("tnCards").innerHTML = `<div class="card"><b>${tn.games}</b><span>对局数</span></div><div class="card"><b>${teams.length}</b><span>队伍</span></div>
      <div class="card"><b>${rows.length}</b><span>出场物种</span></div><div class="card"><b>${pct(draws / tn.games)}</b><span>平局率</span></div>
      <div class="card"><b>${rows[0] ? esc(rows[0].def.zh) : "-"}</b><span>出场胜率最高：${rows[0] ? pct(rows[0].rate) : ""}</span></div>`;
    $("tnSpecies").innerHTML = `<table class="t"><tr><th>#</th><th>物种</th><th>出场胜率</th><th>出场队伍</th><th>强度</th></tr>` +
      rows.map((e, k) => `<tr><td>${k + 1}</td><td style="white-space:nowrap"><img class="thumb" style="width:26px;height:26px;vertical-align:middle" src="${img(e.def.id)}"> <a href="#" onclick="NHUI.showSpecies('${e.def.id}');return false">${esc(e.def.zh)}</a></td>
        <td><span class="bar"><i style="width:${pct(e.rate)};background:${e.rate > 0.75 ? "var(--bad)" : "var(--accent)"}"></i></span> ${pct(e.rate)} ${e.rate > 0.75 && e.n >= 2 ? '<span class="tag red">过强</span>' : ""}</td><td>${e.n}</td><td>${fmt(N.power(N.statsOf(e.def)))}</td></tr>`).join("") + `</table>`;
    $("tnTeams").innerHTML = `<table class="t"><tr><th>#</th><th>队伍</th><th>胜率</th><th>胜/平/负</th><th></th></tr>` +
      teams.map((t, k) => `<tr><td>${k + 1}</td><td><span class="team">${t.members.map(m => `<img title="${esc(m.zh)}" src="${img(m.id)}">`).join("")}</span> <span class="muted" style="font-size:11px">${t.members.map(m => esc(m.zh)).join("、")}</span></td>
        <td>${pct(t.rate)}</td><td>${t.w}/${t.d}/${t.l}</td><td><button class="b" onclick="NHUI.loadTeam(${k})">载入</button></td></tr>`).join("") + `</table>`;
  }
  NHUI.loadTeam = k => {
    const t = tn.teams[k], foe = tn.teams[k === 0 ? 1 : 0];
    const n = +$("tnSize").value;
    setup = { w: n, h: n, age, kinds: genKinds(n, n, $("tnPreset").value, newRng()), units: [] };
    t.members.forEach(m => setup.units.push({ id: m.id, side: 0 }));
    foe.members.forEach(m => setup.units.push({ id: m.id, side: 1 }));
    const g = buildGame(setup, true, newRng());
    setup.units = g.groups.map(x => ({ id: x.def.id, cell: x.cell, side: x.side }));
    saveSetup(); rebuild(); switchView("sandbox");
    toast(`红方：第 ${k + 1} 名队伍；蓝方：第 ${k === 0 ? 2 : 1} 名队伍`);
  };

  // ---------- parameters ----------
  const PARAMS = [
    ["eraGrowth", "时代成长系数", "每晚一个时代，攻/防/HP ×此值（伤害再乘一次）"],
    ["balance", "时代内平衡", "把同期物种强度拉向中位数"],
    ["balanceSpread", "平衡指数", "强度/中位数 的指数：0.5 把 16 倍差距压成 4 倍；1 = 不压缩"],
    ["lineageStep", "演化最低增幅", "演化后的物种至少比祖先强这么多倍"],
    ["blowShare", "单击伤害比例", "实力相当的两只动物一击打掉的最大 HP 比例（各时代相同；只改变打几下，不改变胜负）"],
    ["maxSizeRatio", "体型差上限", "体型相差超过此倍数无法交战（群飞/吸血例外）"],
    ["healPerTurn", "驻守回复", "驻守且上回合未行动时每回合回复的最大 HP 比例"],
    ["starveLoss", "饥饿损失", "无食物时每回合失去的最大 HP 比例"],
    ["starvation", "饥饿规则", "沙盒与锦标赛中启用食物网"],
    ["terrainStress", "地形惩罚", "进入/停留在非栖息地损失 HP"],
    ["stressHarsh", "严酷地形惩罚", "冰盖、沙漠、苔原"],
    ["stressWater", "水域错配惩罚", "咸淡水错配"],
    ["stressOther", "其他地形惩罚", "其他非栖息地"],
    ["lockUnlockable", "锁定需解锁能力", "模拟玩家尚未通过功能/行为树解锁能力的情况（野生动物始终拥有）"],
  ];
  function renderParams() {
    $("pForm").innerHTML = PARAMS.map(([k, label, hint]) => typeof N.DEFAULTS[k] === "boolean"
      ? `<div>${label}<div class="hint">${hint}</div></div><div><input type="checkbox" data-k="${k}" ${P[k] ? "checked" : ""}></div><div class="hint">默认 ${N.DEFAULTS[k] ? "开" : "关"}</div>`
      : `<div>${label}<div class="hint">${hint}</div></div><div><input type="number" step="0.05" data-k="${k}" value="${P[k]}"></div><div class="hint">默认 ${N.DEFAULTS[k]}</div>`).join("");
    renderOverrides();
    renderAgeTable();
  }
  $("pApply").onclick = () => {
    $("pForm").querySelectorAll("input").forEach(inp => { const k = inp.dataset.k; P[k] = inp.type === "checkbox" ? inp.checked : +inp.value; });
    save(LS.P, Object.fromEntries(Object.keys(N.DEFAULTS).map(k => [k, P[k]])));
    N.invalidate(); rebuild(); renderList(); renderParams(); toast("已应用，沙盒已按新数值重置");
  };
  $("pReset").onclick = () => { Object.assign(P, N.DEFAULTS); localStorage.removeItem(LS.P); N.invalidate(); rebuild(); renderList(); renderParams(); toast("已恢复默认"); };

  $("oSearch").addEventListener("input", () => {
    const q = $("oSearch").value.trim().toLowerCase();
    if (!q) { $("oResults").innerHTML = ""; return; }
    $("oResults").innerHTML = D.species.filter(s => s.zh.toLowerCase().includes(q) || s.en.toLowerCase().includes(q) || s.id.includes(q)).slice(0, 30)
      .map(s => `<div class="sp" onclick="NHUI.openOverride('${s.id}')"><img src="${img(s.id)}"><div class="nm"><b>${esc(s.zh)}</b><span>${esc(AGE_ZH[s.age])} · ${esc(s.en)}</span></div></div>`).join("");
  });
  function openOverride(id) {
    const def = N.byId.get(id), raw = N.raw(def), st = N.statsOf(def), o = N.getOverrides()[id] || {};
    const base = k => def[k] || raw.formula[k];
    $("oEdit").innerHTML = `<div class="vs"><img src="${img(id)}"><div><b>${esc(def.zh)}</b> <span class="muted">${esc(AGE_ZH[def.age])} · ${id}</span><br>
      当前平衡后：攻 ${st.attack} 防 ${st.defense} HP ${st.hp} 行动 ${st.moves} · 强度 ${fmt(N.power(st))}</div></div>
      <table class="t"><tr><th></th><th>公式值</th><th>species.json</th><th>覆盖为</th></tr>
      ${["attack", "defense", "hp", "moves"].map(k => `<tr><td>${{ attack: "攻击 (1–10)", defense: "防御 (1–10)", hp: "HP (3–15)", moves: "行动 (1–4)" }[k]}</td><td>${raw.formula[k]}</td><td>${def[k] || "-"}</td>
        <td><input type="number" min="0" step="1" data-o="${k}" value="${o[k] || ""}" placeholder="${base(k)}"></td></tr>`).join("")}</table>
      <div class="row" style="margin-top:8px"><button class="b primary" id="oApply">应用覆盖</button><button class="b" id="oDrop">移除此物种覆盖</button><span class="muted">留空 = 不覆盖。改动会影响本时代中位数，进而影响全部同期物种。</span></div>`;
    $("oApply").onclick = () => {
      const ov = { ...N.getOverrides() }, e = {};
      $("oEdit").querySelectorAll("input[data-o]").forEach(inp => { if (+inp.value > 0) e[inp.dataset.o] = Math.round(+inp.value); });
      if (Object.keys(e).length) ov[id] = e; else delete ov[id];
      applyOverrides(ov); openOverride(id);
    };
    $("oDrop").onclick = () => { const ov = { ...N.getOverrides() }; delete ov[id]; applyOverrides(ov); openOverride(id); };
  }
  NHUI.openOverride = openOverride;
  function applyOverrides(ov) { N.setOverrides(ov); save(LS.O, ov); rebuild(); renderList(); renderOverrides(); renderAgeTable(); toast("已应用"); }
  function renderOverrides() {
    const ov = N.getOverrides(), ids = Object.keys(ov);
    $("oList").innerHTML = ids.length ? `<table class="t"><tr><th>物种</th><th>覆盖</th><th>平衡后</th></tr>${ids.map(id => {
      const d = N.byId.get(id), st = d && N.statsOf(d);
      return d ? `<tr><td><a href="#" onclick="NHUI.openOverride('${id}');return false">${esc(d.zh)}</a></td><td>${Object.entries(ov[id]).map(([k, v]) => `${k}=${v}`).join(" ")}</td><td>${st.attack}/${st.defense}/${st.hp}/${st.moves}</td></tr>` : "";
    }).join("")}</table>` : `<div class="muted">无</div>`;
  }
  $("oExport").onclick = () => {
    const ov = N.getOverrides();
    modal(`<h3 style="margin-top:0">导出覆盖</h3><p class="muted">把这些字段写进 Assets/Resources/Data/species.json 对应物种即可在游戏中生效（时代系数之前的值）。</p>
      <textarea style="width:100%;height:300px;font-family:monospace">${esc(JSON.stringify(ov, null, 2))}</textarea><div style="text-align:right"><button class="b" data-close="1">关闭</button></div>`);
  };
  $("oImport").onclick = () => {
    modal(`<h3 style="margin-top:0">导入覆盖 JSON</h3><textarea id="impText" style="width:100%;height:300px;font-family:monospace" placeholder='{"tyrannosaurus_rex": {"attack": 6}}'></textarea>
      <div class="row" style="justify-content:flex-end"><button class="b primary" id="impGo">导入</button><button class="b" data-close="1">取消</button></div>`);
    $("impGo").onclick = () => { try { applyOverrides(JSON.parse($("impText").value)); $("modal").style.display = "none"; } catch (e) { toast("JSON 格式错误"); } };
  };
  $("oClear").onclick = () => applyOverrides({});

  function renderAgeTable() {
    const rows = D.ages.map((a, i) => {
      const sp = D.species.filter(s => s.age === i).map(s => ({ s, p: N.power(N.statsOf(s)) })).sort((x, y) => y.p - x.p);
      const ps = sp.map(x => x.p), med = ps.length ? ps[Math.floor(ps.length / 2)] : 0;
      return `<tr${i === age ? ' style="background:#eef5f0"' : ""}><td>${AGE_ZH[i]}</td><td>${sp.length}</td><td>×${N.era({ age: i }).toFixed(2)}</td><td>${fmt(ps[ps.length - 1] || 0)}</td><td>${fmt(med)}</td><td>${fmt(ps[0] || 0)}</td><td>${(ps[0] / Math.max(0.01, ps[ps.length - 1])).toFixed(1)}×</td>
        <td>${sp.slice(0, 4).map(x => `<a href="#" onclick="NHUI.showSpecies('${x.s.id}');return false">${esc(x.s.zh)}</a> <span class="muted">${fmt(x.p)}</span>`).join("、")}</td></tr>`;
    }).join("");
    $("ageTable").innerHTML = `<table class="t"><tr><th>时代</th><th>物种</th><th>时代系数</th><th>最弱</th><th>中位</th><th>最强</th><th>强弱比</th><th>最强的几个</th></tr>${rows}</table>`;
  }

  // ---------- start ----------
  renderList();
  rebuild();
})();
