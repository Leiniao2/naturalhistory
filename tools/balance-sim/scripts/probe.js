// Usage: node tools/balance-sim/scripts/probe.js SPECIES_ID [PERIOD] [N]   (TRY=overrides.json to test stat edits)
// One animal against everyone alive in PERIOD (default: its first): its stats as played and where they
// come from (formula, hand-set, raw after the era factor), then its N worst duels, marking prey and hunters.

globalThis.window=globalThis;const R=require('path').join(__dirname,'..')+'/';
require(R+'data.js');require(R+'engine.js');const N=NH,D=NH_DATA;
if(process.env.TRY)N.setOverrides(JSON.parse(require('fs').readFileSync(process.env.TRY,'utf8')));
const id=process.argv[2],me=N.byId.get(id);const a=process.argv[3]?D.ages.indexOf(process.argv[3]):me.age;
const last=s=>s.lastAge<0?12:s.lastAge;const st=s=>{const x=N.statsOf(s);return `${x.attack}/${x.defense}/${x.hp}/${x.moves}`};
const r=N.raw(me);console.log(`${me.zh} ${me.en} ${me.sizeCm}cm ${me.diet} ${N.styleOf(me)} play ${st(me)} raw ${r.attack}/${r.defense}/${r.hp} hand ${me.attack||'-'}/${me.defense||'-'}/${me.hp||'-'}/${me.moves||'-'} formula ${JSON.stringify(r.formula)} abil ${N.abilitiesOf(me)} prey ${me.prey}`);
const out=[];for(const o of D.species){if(o===me||!(o.age<=a&&a<=last(o)))continue;const m=N.matchup(me,o);if(m.score==null)continue;out.push([m.score,o])}
out.sort((x,y)=>x[0]-y[0]);const W=out.filter(x=>x[0]>=.75).length,L=out.filter(x=>x[0]<=.25);console.log(`fights ${out.length}, wins ${W}, losses ${L.length}`);
for(const [s,o] of out.slice(0,+process.argv[4]||12))console.log(`  ${(s*100).toFixed(0).padStart(3)}% vs ${o.zh} ${o.en} ${o.sizeCm}cm ${o.diet} ${st(o)} [${N.abilitiesOf(o)}] ${N.isPrey(me,o)?'(its prey)':''}${N.isPrey(o,me)?'(hunts it)':''}`);
