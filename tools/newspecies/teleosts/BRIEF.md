# Modern teleosts: 18 ray-finned fish of the groups the game lacks. Brief for the per-set agents

Repo: ~/Personal/naturalhistory (Unity hex-map natural-history game). The game has only a scattering
of modern bony fish; seahorses, cod, tuna, eels, flatfish, pufferfish, anglerfish, cichlids, pike
and others are missing. Three agents each build one SET (below), staged under
`tools/newspecies/teleosts/`; the coordinator merges afterwards
(`python3 tools/newspecies/merge.py --dir tools/newspecies/teleosts`) and writes the evolution links.
Other sessions work in this repo in parallel: never write outside the files listed for you.

Follow `tools/newspecies/batch3/BRIEF.md` in full, which itself follows
`tools/newspecies/batch2/BRIEF.md` (hard rules, map style vs habitats, combat stats, species entry
schema, 3D model, localization, new groups, taxonomy, checks), and `tools/newspecies/colorful/BRIEF.md`
for colour and modelling, with these changes:

- Stage under `tools/newspecies/teleosts/` with your SET name: `teleosts/<set>.json`,
  `<set>_loc.json`, `<set>_groups.json`, `<set>_taxa.json`, `<set>_renders/`. New shared Blender
  modules: `tools/blender/nh_tl_<set>_<plan>.py` (agents must not share or edit each other's).
  Per-species scripts `tools/blender/<id>.py`; models `Assets/Resources/Models/Species/<Model>.fbx`
  (+ LODs, normal map, .meta files as the quality build makes them).
  Never `git add/commit/stash/checkout`; never edit any existing file (Data json, Localization,
  C#, tools/evolution, quality.json, other blender scripts or nh_* modules). Don't use Chrome or
  Google Flow, and don't make portraits.
- Existing species and groups: `teleosts/existing_species.txt`, `teleosts/existing_groups.txt`.
  Model file names must not clash with `Assets/Resources/Models/Species/*.fbx`.
- Look at existing fish models first and reuse their helpers: `tools/blender/nh_fish.py`,
  `salmo_salar.py`, `pterois_volitans.py`, `synchiropus_splendidus.py`, `amphiprion_ocellaris.py`,
  `mola_mola.py`, `silurus_glanis.py`, `cyprinus_carpio.py`, `ornate_butterflyfish.py`.
- SHAPE IS THE POINT here: each must read instantly as its kind at game scale (three-quarter view
  from above, small on screen): the seahorse's upright curled body, horse head and snout; the
  flatfish lying flat with both eyes on top; the eel's and moray's long body (mapUndulate as similar
  species do); the swordfish's bill; the tuna's torpedo body and finlets; the anglerfish's lure and
  huge mouth; the pufferfish (round, spiny); the angelfish's tall triangular fins; the betta's
  flowing fins; the mudskipper's bulging eyes and prop-up pectoral fins; the oarfish's red crest
  and ribbon body. Real colours and patterns in vertex colours (look up photos; the
  `.claude/skills/model-iterate/` scripts fetch references and make comparison sheets).
  Build with `--quality --detail scales` (`skin` for the moray, eel, anglerfish and pufferfish), render,
  LOOK at it and improve at least once after the first render.
- Each should play differently (hard hitter, tank, sprinter, ambusher, toxic prey, filter/grazer...)
  per the batch2 combat rules; hunters get sensible `prey` that exist in the game. The pufferfish
  and the stonefish get `toxin_production`; mapDefense as fits (Puff for the pufferfish).
- Groups: reuse existing ones where exact (`Reef fish`, `Bony fish`, `Cyprinid`... see
  existing_groups.txt), but prefer the specific new groups suggested below; define each new group
  in `<set>_groups.json` with tags copied from the closest existing fish group in
  `tools/evolution/rules.py` `groups` and a path from `tools/evolution/phylogeny.py` constants
  (TELEO + '/...': use real clades, e.g. Elopomorpha/Anguilliformes, Acanthomorpha/.../Syngnathiformes).
  Taxa for taxonomy in `<set>_taxa.json` (orders, families) as the colorful batch did.
- `firstAge`: the period the lineage's fossil record begins in, as batch3 says (many are Paleogene
  or Neogene; use Quaternary only if the record is that young), `lastAge` "".

## Set "reef" (6)
- `hippocampus_kuda` Spotted seahorse (new group "Seahorse"; male broods the young in a pouch)
- `synanceia_verrucosa` Reef stonefish (new group "Stonefish"; camouflaged ambusher, deadliest venom spines)
- `arothron_hispidus` White-spotted puffer (new group "Pufferfish"; inflates, tetrodotoxin)
- `gymnothorax_javanicus` Giant moray (new group "Moray eel"; second pharyngeal jaws, ambush from crevices)
- `bolbometopon_muricatum` Green humphead parrotfish (new group "Parrotfish"; beak grazes coral, head-ramming)
- `sphyraena_barracuda` Great barracuda (new group "Barracuda"; fast lunging predator)

## Set "open" (6)
- `thunnus_thynnus` Atlantic bluefin tuna (new group "Tuna and mackerel"; warm-bodied sprinter, long migrations)
- `xiphias_gladius` Swordfish (new group "Billfish"; slashing bill, heats its eyes and brain)
- `gadus_morhua` Atlantic cod (new group "Cod"; huge schools, cold seas)
- `pleuronectes_platessa` European plaice (new group "Flatfish"; lies flat, both eyes on one side, orange spots)
- `regalecus_glesne` Giant oarfish (new group "Oarfish"; longest bony fish, red crest)
- `melanocetus_johnsonii` Humpback anglerfish (new group "Anglerfish"; deep-sea lure, huge mouth)

## Set "fresh" (6)
- `anguilla_anguilla` European eel (new group "Freshwater eel"; crosses land on wet nights, spawns in the Sargasso Sea)
- `esox_lucius` Northern pike (new group "Pike"; lightning ambush from the weeds)
- `arapaima_gigas` Arapaima (new group "Bonytongue"; giant air-breathing fish, armoured scales)
- `pterophyllum_scalare` Freshwater angelfish (new group "Cichlid"; tall fins, pairs guard their brood)
- `betta_splendens` Siamese fighting fish (new group "Gourami"; labyrinth organ, males fight, bubble nests)
- `periophthalmus_barbarus` Atlantic mudskipper (new group "Goby"; walks on mudflats, breathes air)

Report (short): species list (id, group, firstAge, a/d/hp/m, role, detail style), new groups and
taxa, any model you're unsure of.
