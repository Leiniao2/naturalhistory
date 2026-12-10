// Usage: node tools/balance-sim/scripts/report.js STAGES.json OUT.md   (STAGES.json from stages.js ... nostarve)
// Readable simulation reports, to check the maths: stat derivation, a 1v1 with every blow broken
// down, two full 3v3 games, and one stage table.
globalThis.window = globalThis;
const dir = require('path').join(__dirname, '..');
require(dir + '/data.js'); require(dir + '/engine.js');
const N = globalThis.NH, D = globalThis.NH_DATA;
N.P.starvation = false;
const out = [];
const w = s => out.push(s);
const zh = q => D.species.find(s => s.zh === q);
const f2 = x => (Math.round(x * 100) / 100).toString();
const P = N.P;

// ---------- 1. stats ----------
function statBlock(def) {
  const r = N.raw(def), s = N.statsOf(def), era = N.era(def);
  const med = N.medianOf(def.age), own = N.power(r), bp = N.balancedPower(def, new Set());
  const parents = D.links.filter(l => l[1] === def.id).map(l => N.byId.get(l[0])).filter(Boolean);
  w(`### ${def.zh}（${def.sci}）— ${D.ages[def.age]}，${def.sizeCm} cm，${def.diet}，样式 ${def.style || 'Drift'}`);
  w(`- 能力：${N.abilitiesOf(def).map(a => N.abilityById.get(a)?.name || a).join('、') || '无'}`);
  w(`- 猎物清单：${def.prey.join('、') || '无'}${def.hosts.length ? '；宿主：' + def.hosts.join('、') : ''}`);
  w(`- 公式基础值（时代系数前）：攻 ${r.formula.attack} / 防 ${r.formula.defense} / 血 ${r.formula.hp} / 行动 ${r.formula.moves}` +
    `${def.attack || def.defense || def.hp ? `；species.json 手填：攻 ${def.attack || '-'} / 防 ${def.defense || '-'} / 血 ${def.hp || '-'}` : ''}`);
  w(`- × 时代系数 1.2^${def.age} = ${f2(era)} → 原始：攻 ${r.attack} / 防 ${r.defense} / 血 ${r.hp}，战力 = 血×(攻+防)/2 = ${f2(own)}`);
  w(`- 本时代战力中位数 ${f2(med)}；拉向中位数：${f2(med)} × (${f2(own)}/${f2(med)})^0.5 = ${f2(med * Math.pow(own / med, 0.5))}` +
    `${parents.length ? `；祖先下限 = 祖先战力×1.1（${parents.map(p => p.zh + ' ' + f2(N.balancedPower(p, new Set()))).join('、')}）` : ''} → 目标战力 ${f2(bp)}`);
  w(`- 每项 × √(${f2(bp)}/${f2(own)}) = ${f2(Math.sqrt(bp / own))}，取整 → **最终：攻 ${s.attack} / 防 ${s.defense} / 血 ${s.hp} / 行动 ${s.moves}**（战力 ${f2(N.power(s))}）`);
  w('');
}

// ---------- 2. a duel, every blow broken down ----------
function duelReport(a, b) {
  w(`### ${a.zh}（${a.sizeCm} cm）对 ${b.zh}（${b.sizeCm} cm）`);
  const sa = N.statsOf(a), sb = N.statsOf(b);
  w(`- ${a.zh}：攻 ${sa.attack} 防 ${sa.defense} 血 ${sa.hp}；${b.zh}：攻 ${sb.attack} 防 ${sb.defense} 血 ${sb.hp}`);
  w(`- 体型比 ${a.zh}/${b.zh} = ${f2(a.sizeCm / b.sizeCm)}（超过 10 倍或不到 1/10 则不能交战，除非能整只吞下）`);
  w(`- ${a.zh} 能吞下 ${b.zh}？${N.isPrey(a, b) ? '在猎物清单上' : '不在清单'}；${b.zh} 能吞下 ${a.zh}？${N.isPrey(b, a) ? '在猎物清单上' : '不在清单'}`);
  // Combat.FightScale: the same both ways
  const fs = (x, y, sx, sy) => P.blowShare * Math.sqrt(Math.max(1, sx.hp) * Math.max(1, sy.hp) * N.paceOf(x.age) * N.paceOf(y.age) / (N.era(x) * N.era(y)));
  const dmg = (x, y, sx, sy) => `${sx.attack}/${sy.defense} × 时代 ${f2(N.era(x))} × 体型比 ${f2(x.sizeCm / y.sizeCm)} × 节奏 ${f2(fs(x, y, sx, sy))} = ${f2(sx.attack / Math.max(1, sy.defense) * N.era(x) * x.sizeCm / y.sizeCm * fs(x, y, sx, sy))}`;
  const back = (y, x, sy, sx) => `${sy.defense}/${sx.attack} × 时代 ${f2(N.era(y))} × 体型比 ${f2(y.sizeCm / x.sizeCm)} × 节奏 ${f2(fs(y, x, sy, sx))} = ${f2(sy.defense / Math.max(1, sx.attack) * N.era(y) * y.sizeCm / x.sizeCm * fs(y, x, sy, sx))}`;
  w(`- 公式：${a.zh} 打 ${b.zh} 伤害 = 攻/防 × 时代 × 体型比 = ${dmg(a, b, sa, sb)}；${b.zh} 的反击 = 防/攻 × 时代 × 体型比 = ${back(b, a, sb, sa)}`);
  w(`- 公式：${b.zh} 打 ${a.zh} 伤害 = ${dmg(b, a, sb, sa)}；${a.zh} 的反击 = ${back(a, b, sa, sb)}`);
  w(`- （之后再乘能力修正：缩壳 ×0.5、伪装 ×0.7、冲锋 ×1.5 等；伤害按整数扣，小数累积到下一次）`);
  for (const first of [0, 1]) {
    const r = N.duel(a, b, first);
    w(`\n**${first === 0 ? a.zh : b.zh} 先手**，交战地形 ${r.ground ? r.ground.ka + '/' + r.ground.kb : '-'} → 结果：${r.result === 'a' ? a.zh + ' 胜' : r.result === 'b' ? b.zh + ' 胜' : r.result}，${r.turns} 回合`);
    for (const l of r.log || []) w(`  - 第 ${l.turn} 回合：${l.msg}`);
  }
  const m = N.matchup(a, b);
  w(`\n→ 1v1 得分（两种先手平均）：${a.zh} ${m.score == null ? m.why : m.score}\n`);
}

// ---------- 3. a 3v3 game ----------
let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
function gameReport(age, red, blue, kindsArr, title) {
  const g = new N.Game(8, 8, age, kindsArr);
  const placeOn = (def, side) => {
    const c = g.cells.filter(c => (side === 0 ? c.q < 3 : c.q >= 5) && N.canPlace(def, c, age) && g.groupsAt(c.i).every(o => o.side === side) && g.nicheFree(def, c.i));
    if (c.length) g.add(def, c[Math.floor(rnd() * c.length)].i, side);
  };
  red.forEach(d => placeOn(d, 0)); blue.forEach(d => placeOn(d, 1));
  w(`### ${title}`);
  const ab = { SaltWater: '海', FreshWater: '淡', Plain: '原', Hill: '丘', Mountain: '山', Desert: '漠', Wetland: '湿', Rainforest: '林', Savanna: '稀', Steppe: '草', Tundra: '冻' };
  w('地图（8×8，左右镜像；红方在左 3 列，蓝方在右 3 列）：\n```');
  for (let y = 0; y < 8; y++) w((y % 2 ? ' ' : '') + g.cells.filter(c => c.r === y).map(c => { const u = g.groupsAt(c.i)[0]; return u ? (u.side ? 'B' : 'R') : ab[c.kind] || '?'; }).join(' '));
  w('```');
  for (const x of g.groups) w(`- ${g.name(x)}：格 (${g.cells[x.cell].q},${g.cells[x.cell].r}) ${g.cells[x.cell].kind}，层 ${g.layer(x)}，攻 ${x.stats.attack} 防 ${x.stats.defense} 血 ${x.stats.hp} 行动 ${x.stats.moves}`);
  N.autoPlay(g, 40);
  w('\n战报：');
  let t = 0;
  for (const l of g.log) w(`  - 第 ${l.turn} 回合：${l.msg}`);
  w(`\n结果：${g.winner === 0 ? '红方胜' : g.winner === 1 ? '蓝方胜' : '平局'}，第 ${g.turn} 回合结束；剩余：${g.groups.map(x => g.name(x) + ' ' + x.hp + '/' + x.stats.hp).join('，') || '无'}\n`);
}

w('# 平衡模拟报告样本\n');
w('> 规则与游戏 C# 一致：Combat.Damage = 攻/防 × 1.2^时代 × 体型比；反击 = 防/攻 × 1.2^时代 × 体型比；能吞下（猎物清单）则直接吃掉；本报告关闭饥饿。\n');
w('## 1. 属性怎么来的\n');
['房角石', '俄亥俄等称虫', '异特龙', '剑龙', '宽齿鲭鲨', '蓝鲸'].map(zh).filter(Boolean).forEach(statBlock);
w('## 2. 1v1 逐击明细\n');
const pairs = [['房角石', '俄亥俄等称虫'], ['房角石', '裂盾鲎'], ['异特龙', '剑龙'], ['宽齿鲭鲨', '大白鲨']];
for (const [x, y] of pairs) { const a = zh(x), b = zh(y); if (a && b) duelReport(a, b); else w(`（缺：${!a ? x : y}）\n`); }
w('## 3. 3v3 完整对局\n');
const sea = Array(64).fill('SaltWater');
const ordo = ['房角石', '裂盾鲎', '俄亥俄等称虫'].map(zh), ordo2 = ['巨刻鲎', '原星蛇尾', '叉虫'].map(zh);
if (ordo.every(Boolean) && ordo2.every(Boolean)) gameReport(2, ordo, ordo2, sea, '奥陶纪初期（全海图）：房角石队 vs 巨刻鲎队');
const jur = ['异特龙', '剑龙', '梁龙'].map(zh), jur2 = ['角鼻龙', '圆顶龙', '弯龙'].map(zh);
const land = []; for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) land.push(['Plain', 'Plain', 'Savanna', 'Hill', 'Hill', 'Savanna', 'Plain', 'Plain'][x] === 'Hill' && y % 3 === 0 ? 'Wetland' : ['Plain', 'Plain', 'Savanna', 'Hill', 'Hill', 'Savanna', 'Plain', 'Plain'][x]);
if (jur.every(Boolean) && jur2.every(Boolean)) gameReport(8, jur, jur2, land, '侏罗纪（陆地图）：异特龙队 vs 角鼻龙队');
else w(`（侏罗纪物种缺：${[...jur, ...jur2].map((d, i) => d ? '' : i).join('')}）`);
// ---------- 4. one stage table ----------
const st = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8')).find(s => s.age === 'Ordovician' && s.stage === '初期');
w('## 4. 奥陶纪初期 全部物种（3v3 各 400 局随机组队，关闭饥饿）\n');
w('| 物种 | 体型 cm | 食性 | 攻/防/血/行动 | 1v1 胜率（场次） | 1v1 打不了的对手 | 3v3 出场胜率（出场） |');
w('|---|---|---|---|---|---|---|');
for (const x of st.rows.sort((a, b) => (b.t ?? 0) - (a.t ?? 0))) {
  const s = N.statsOf(N.byId.get(x.id));
  w(`| ${x.zh} | ${x.size} | ${x.diet} | ${s.attack}/${s.defense}/${s.hp}/${s.moves} | ${x.d == null ? '-' : Math.round(100 * x.d) + '%'}（${x.dn}） | ${Math.round(100 * x.none)}% | ${x.t == null ? '-' : Math.round(100 * x.t) + '%'}（${x.tn}） |`);
}
require('fs').writeFileSync(process.argv[3], out.join('\n') + '\n');
console.log('wrote', process.argv[3], out.length, 'lines');
