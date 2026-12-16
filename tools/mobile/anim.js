#!/usr/bin/env node
// How each pack species moves, attacks and defends on the mobile board (APP_SPEC.md "Animation"),
// from species.json as the main game reads it (World/SpeciesColonies.cs, ColonyGroup.Combat.cs,
// Shaders/MapFeatureFlap.cginc): written to pack/models/anim.json, keyed by species id.
//   node tools/mobile/anim.js        (after generate.js; sync.sh copies models/ into the apps)
"use strict";
const fs = require("fs");
const path = require("path");
const ROOT = path.join(__dirname, "..", "..");
const PACK = path.join(__dirname, "pack");
const pack = JSON.parse(fs.readFileSync(path.join(PACK, "pack.json"), "utf8"));
const sj = JSON.parse(fs.readFileSync(path.join(ROOT, "Assets/Resources/Data/species.json"), "utf8"));
const defs = new Map((sj.species || sj).map(s => [s.id, s]));

// as in SpeciesColonies.cs
const TAIL_SWIMMERS = new Set(["Bony fish", "Reef fish", "Early teleost", "Flying fish", "Gar", "Pachycormid", "Knifefish",
  "Lobe-finned fish", "Lungfish", "Coelacanth", "Jawless vertebrate", "Galeaspid", "Conodont", "Placoderm", "Acanthodian",
  "Palaeospondylid", "Chimaera", "Mackerel shark", "Carpet shark", "Xenacanth shark", "Symmoriiform shark", "Eugeneodont",
  "Cladoselachian shark", "Hybodont shark", "Ichthyosaur", "Mosasaur", "Thalattosuchian", "Vetulicolian", "Chordate"]);
const FLUKE_SWIMMERS = new Set(["Archaeocete whale", "Toothed whale", "Baleen whale", "Oceanic dolphin", "Sirenian"]);
const CRAWLERS = new Set(["Lobopodian", "Arthropod", "Trilobite", "Stem arthropod", "Stem chelicerate", "Synziphosurine",
  "Horseshoe crab", "Aglaspidid", "Chasmataspidid", "Sea spider", "Scorpion", "Phyllocarid", "Prawn", "Lobster", "Ostracod", "Eurypterid"]);
const BODY_FLEX = { "Lobopodian": 0.3, "Stem arthropod": 0.15, "Phyllocarid": 0.12, "Prawn": 0.12, "Lobster": 0.12, "Scorpion": 0.12 };
const SNAKE_WAVE = 0.85, EEL_WAVE = 0.55, THRASH_WAVE = 0.75, FISH_WAVE = 0.55, FLUKE_WAVE = 0.75;
const WALK_STRIDE = 0.5, HOP_STRIDE = 0.6, RUN_STRIDE = 0.8;
const STYLES = ["Drift", "Fixed", "Float", "Ground", "Soar", "Swarm", "Swim"];

function anim(id) {
  const d = defs.get(id) || {};
  const style = STYLES.includes(d.mapStyle) ? d.mapStyle : "Drift";
  const gait = ["Walk", "Hop", "Slither", "Run"].includes(d.mapGait) ? d.mapGait : "Walk";
  const swimWay = (d.mapSwim || "").toLowerCase();
  const predator = ["Carnivore", "Omnivore", "Scavenger"].includes(d.diet);
  const a = { style, gait };
  // legs: everything below the hip swings (ApplyStride)
  if (style === "Ground" && gait !== "Slither") {
    a.hip = d.mapHip > 0 ? d.mapHip : 0.45;
    a.legs = d.mapLegs > 0 ? d.mapLegs : 2;
    a.stride = gait === "Hop" ? HOP_STRIDE : gait === "Run" ? RUN_STRIDE : WALK_STRIDE;
    if (d.mapLegFront > 0 && d.mapLegRear > d.mapLegFront) {
      a.legRear = +(1 - d.mapLegRear).toFixed(3); a.legFront = +(1 - d.mapLegFront).toFixed(3); a.legBand = d.mapLegBand > 0 ? d.mapLegBand : 0.2;
    }
  }
  // body wave (ApplyUndulate, the wave part): snakes, eels, worms, tail and fluke swimmers, crawlers
  if ((style === "Ground" && gait === "Slither") || d.mapUndulate) {
    const eel = style !== "Ground", thrash = style === "Drift";
    a.wave = { amp: thrash ? THRASH_WAVE : eel ? EEL_WAVE : SNAKE_WAVE, waves: eel ? 1 : 1.5, grow: eel ? 0.75 : 0.2, idle: thrash ? 1.1 : 0.4 };
  } else if (style === "Swim" && !d.mapBackward && swimWay !== "fins" && (TAIL_SWIMMERS.has(d.group) || swimWay === "tail" || FLUKE_SWIMMERS.has(d.group))) {
    const fluke = FLUKE_SWIMMERS.has(d.group);
    a.wave = { amp: fluke ? FLUKE_WAVE : FISH_WAVE, waves: fluke ? 0.6 : 0.85, grow: fluke ? 2.2 : 2, idle: 0.9, vertical: fluke ? 1 : 0 };
  } else if (style === "Swim" && !(d.wingBeat > 0) && CRAWLERS.has(d.group) && (d.mapFlex > 0 || BODY_FLEX[d.group])) {
    a.wave = { amp: d.mapFlex > 0 ? d.mapFlex : BODY_FLEX[d.group], waves: 1, grow: 0.75, idle: 0.35 };
  }
  // attack and defence (ColonyGroup.Combat.cs DefaultAttack / DefaultDefense)
  a.attack = d.mapAttack || ({
    Fixed: "Lash", Drift: "Engulf", Float: "Bite", Soar: "Dive", Swarm: "Sting",
    Swim: d.mapBackward ? "Snap" : d.mapUndulate ? "Shock" : predator ? "Bite" : "Ram",
  }[style] || (gait === "Slither" ? "Strike" : gait === "Run" || gait === "Hop" ? "Pounce" : predator ? "Bite" : "Charge"));
  const big = (d.sizeCm || 0) >= 100; // the main game asks whether it is drawn over 0.9 cells wide
  a.defense = d.mapDefense || ({
    Fixed: "Hide", Drift: "Tighten", Float: "Scatter", Soar: "Mob", Swarm: "Tighten",
    Swim: d.mapBackward ? "Ink" : big ? "Brace" : "Scatter",
  }[style] || (gait === "Slither" ? "Coil" : gait === "Hop" ? (d.mapLegs === 1 ? "Rear" : "Puff") : !predator && !big ? "Scatter" : "Brace"));
  if (d.mapBackward) a.backward = 1; // cephalopods jet tail first
  return a;
}

const out = {};
for (const id of Object.keys(pack.species)) out[id] = anim(id);
fs.mkdirSync(path.join(PACK, "models"), { recursive: true });
fs.writeFileSync(path.join(PACK, "models", "anim.json"), JSON.stringify(out));
const count = k => Object.values(out).reduce((m, a) => (m[a[k]] = (m[a[k]] || 0) + 1, m), {});
console.log(`anim.json: ${Object.keys(out).length} species`, count("style"), count("attack"), count("defense"),
  "legs", Object.values(out).filter(a => a.legs).length, "wave", Object.values(out).filter(a => a.wave).length);
