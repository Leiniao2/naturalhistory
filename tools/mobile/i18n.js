#!/usr/bin/env node
// Writes the pack's text in the 8 languages pack.json doesn't hold (en and zh are in it), from the
// main game's translations (Assets/Resources/Localization/<lang>.json, keyed by the English text,
// looked up as the game's Loc.T does). It reads the pack as it is: no level is regenerated.
//
//   node tools/mobile/i18n.js [--pack tools/mobile/pack]
//   → <pack>/i18n/<lang>.json:
//     { "lang": "ja",
//       "species":   { "<id>": { "name", "group", "desc" } },
//       "ages":      { "<age id>": "<name>" },
//       "abilities": { "<id>": { "name", "desc" } } }
//
// A field with no translation is left out, so the apps show the English. Then run sync.sh.
"use strict";
const fs = require("fs");
const path = require("path");
const ROOT = path.join(__dirname, "..", "..");
const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf("--" + k); return i >= 0 ? argv[i + 1] : d; };
const PACK = path.resolve(opt("pack", path.join(__dirname, "pack")));
const LANGS = ["ja", "ko", "de", "es", "fr", "it", "pt", "ru"];

const read = f => JSON.parse(fs.readFileSync(f, "utf8"));
const list = (o, k) => (Array.isArray(o) ? o : o[k]);
const pack = read(path.join(PACK, "pack.json"));
const data = f => path.join(ROOT, "Assets/Resources/Data", f);
const speciesData = new Map(list(read(data("species.json")), "species").map(s => [s.id, s]));
const abilityData = new Map(list(read(data("abilities.json")), "abilities").map(a => [a.id, a]));
const ageData = new Map(list(read(data("ages.json")), "ages").map(a => [a.id, a]));

// The English the game passes to Loc.T: commonName, group, description (species.json); an
// ability's name and description (abilities.json); an age's displayName (ages.json). The pack's
// own English comes first, as that is what the apps show in English.
const sources = {
  species: Object.values(pack.species).map(s => {
    const d = speciesData.get(s.id) || {};
    return [s.id, { name: [s.name.en, d.commonName], group: [s.group.en, d.group], desc: [s.desc.en, d.description] }];
  }),
  ages: pack.ages.map(a => [a.id, [ageData.get(a.id)?.displayName, a.id]]),
  abilities: Object.keys(pack.abilities).map(id => {
    const d = abilityData.get(id) || {};
    return [id, { name: [d.name], desc: [d.description] }];
  }),
};

const outDir = path.join(PACK, "i18n");
fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(outDir, { recursive: true });
const rows = [];
for (const lang of LANGS) {
  const table = new Map();
  for (const e of read(path.join(ROOT, "Assets/Resources/Localization", lang + ".json")).entries || [])
    if (e.k && e.v && !table.has(e.k)) table.set(e.k, e.v);
  const count = {};
  const tally = (kind, ok) => { const c = (count[kind] ||= [0, 0]); c[1]++; if (ok) c[0]++; };
  // the first English source that has a translation (a translation equal to the English counts as one)
  const tr = keys => { for (const k of keys) if (k && table.has(k)) return table.get(k); return undefined; };
  const fields = (kind, src) => {
    const o = {};
    for (const [f, keys] of Object.entries(src)) {
      const v = tr(keys);
      tally(`${kind}.${f}`, v !== undefined || !keys.some(Boolean));
      if (v !== undefined) o[f] = v;
    }
    return o;
  };
  const out = { lang, species: {}, ages: {}, abilities: {} };
  for (const [id, src] of sources.species) { const o = fields("species", src); if (Object.keys(o).length) out.species[id] = o; }
  for (const [id, keys] of sources.ages) { const v = tr(keys); tally("ages", v !== undefined); if (v !== undefined) out.ages[id] = v; }
  for (const [id, src] of sources.abilities) { const o = fields("abilities", src); if (Object.keys(o).length) out.abilities[id] = o; }
  fs.writeFileSync(path.join(outDir, lang + ".json"), JSON.stringify(out));
  rows.push([lang, count]);
}

const kinds = Object.keys(rows[0][1]);
console.log(["lang", ...kinds].join("\t"));
for (const [lang, count] of rows)
  console.log([lang, ...kinds.map(k => `${count[k][0]}/${count[k][1]}`)].join("\t"));
console.log(`wrote ${path.relative(process.cwd(), outDir)}/{${LANGS.join(",")}}.json`);
