# Colourful batch: 21 brightly coloured animals. Brief for the per-set agents

Repo: /Users/bytedance/repoE/naturalhistory (Unity hex-map natural-history game). The procedural
models look best on vividly coloured animals, so this batch adds 21 of them. Three agents each
build one SET (below), staged under `tools/newspecies/colorful/`; the coordinator merges afterwards
(`python3 tools/newspecies/merge.py --dir tools/newspecies/colorful`).
Other sessions work in this repo in parallel: never write outside the files listed for you.

Follow `tools/newspecies/batch3/BRIEF.md` in full, which itself follows
`tools/newspecies/batch2/BRIEF.md` (hard rules, map style vs habitats, combat stats, species entry
schema, 3D model, localization, new groups, taxonomy, checks), with these changes:

- Stage under `tools/newspecies/colorful/` with your SET name: `colorful/<set>.json`,
  `<set>_loc.json`, `<set>_groups.json`, `<set>_taxa.json`, `<set>_renders/`. New shared Blender
  modules: `tools/blender/nh_co_<set>_<plan>.py` (agents must not share or edit each other's).
  Never `git add/commit/stash/checkout`; never edit any existing file (Data json, Localization,
  C#, tools/evolution, quality.json, other blender scripts or nh_* modules).
- Existing species and groups: `colorful/existing_species.txt`, `colorful/existing_groups.txt`.
  Model file names must not clash with `Assets/Resources/Models/Species/*.fbx`.
- COLOUR IS THE POINT. Each model must carry the animal's real, saturated colour pattern in vertex
  colours: stripes, bands, spots, rings, eye-spots, contrasting crests, wattles and tails, placed
  where they are on the real animal (paint per face/vertex region, not one flat body colour).
  Look up photos of the species (WebSearch / WebFetch; `.claude/skills/model-iterate/` has
  `fetch_refs.py` and `sheet.py` to fetch reference photos and make a comparison sheet) and
  match the colours and their layout. Keep colours vivid but natural (no neon pure RGB).
- Shape also matters: the right body plan, proportions and the signature features (the mantis
  shrimp's club and stalked eyes, the lionfish's fan of spines, the quetzal's long tail streamers,
  the mandrill's ridged snout, the bird-of-paradise's flank plumes...). Read 2–3 existing models of
  similar animals first and reuse their helpers (`tools/blender/nh_model.py`; e.g. `ara_macao.py`,
  `pavo_cristatus.py`, `ramphastos_toco.py`, `common_kingfisher.py`, `agalychnis_callidryas.py`,
  `chamaeleo_calyptratus.py`, `ophiophagus_hannah.py`, `ornate_butterflyfish.py`,
  `enteroctopus_dofleini.py`, `glaucus_atlanticus.py`, `portia_fimbriata.py`, `monarch_butterfly.py`,
  `olive_baboon.py`, `anchiornis_huxleyi.py`; use `ls tools/blender | grep` to find the real names).
- Build each with LODs and a normal map:
  `/Applications/Blender.app/Contents/MacOS/Blender --background --python tools/blender/<id>.py -- --quality --detail <skin|scales|shell|fur|none> --render tools/newspecies/colorful/<set>_renders/<id>.png`
  (scales for reptiles and fish, skin for frogs, slugs, octopus; shell for crustaceans and insects;
  fur for the mandrill; none for birds). Report the detail style you used per model.
  Render it, LOOK at it, and fix it until it clearly reads as the species at game scale (from a
  three-quarter view above, small on screen): improve at least once after the first render.
- Each species should play differently; give each a clear role (venom hitter, toxic prey, ambusher,
  sprinter, tank, flier...) per the batch2 combat rules; hunters get sensible `prey` that exist.
  Warning colours go with toxins: give toxic animals `toxin_production` and mapDefense as fits.
- Groups: reuse existing ones where exact. New groups: define in `<set>_groups.json` with tags
  copied from the closest existing group in `tools/evolution/rules.py` `groups`, and a path built
  from `tools/evolution/phylogeny.py` constants.
- `firstAge`: from the lineage's fossil record as batch3 says (most here are Quaternary or Neogene);
  Caihong is Jurassic.

## Set "sea" (7)
- `odontodactylus_scyllarus` Peacock mantis shrimp (new group "Mantis shrimp"; club strike, hard hitter)
- `synchiropus_splendidus` Mandarinfish (dragonet; blue-orange maze pattern, toxic slime)
- `hapalochlaena_lunulata` Greater blue-ringed octopus (group "Octopus"; yellow with blue rings, deadly venom)
- `pterois_volitans` Red lionfish (red-white bands, venomous fin spines, ambush hunter)
- `amphiprion_ocellaris` Clown anemonefish (orange with white bands; lives in anemones)
- `hexabranchus_sanguineus` Spanish dancer (group "Sea slug"; big red nudibranch, swims by flapping)
- `metasepia_pfefferi` Flamboyant cuttlefish (new group "Cuttlefish"; purple-yellow-red, toxic flesh)

## Set "land" (7)
- `phyllobates_terribilis` Golden poison frog (new group "Poison dart frog"; most toxic frog, golden yellow)
- `heloderma_suspectum` Gila monster (new group "Beaded lizard"; pink-orange and black beads, venom bite)
- `micrurus_fulvius` Eastern coral snake (group "Elapid snake"; red-yellow-black rings)
- `morelia_viridis` Green tree python (new group "Python"; emerald with white dorsal flecks, coils on branches)
- `salamandra_salamandra` Fire salamander (group "Salamander"; black with yellow spots, toxic skin)
- `maratus_volans` Peacock spider (group "Jumping spider"; tiny, the male's raised iridescent fan)
- `morpho_menelaus` Blue morpho (group "Butterfly"; huge metallic blue wings, brown undersides with eye-spots)

## Set "birds" (7)
- `pharomachrus_mocinno` Resplendent quetzal (new group "Trogon"; green with red belly, long tail streamers)
- `chrysolophus_pictus` Golden pheasant (group "Gamebird"; gold crest, orange cape, red belly, long tail)
- `trichoglossus_moluccanus` Rainbow lorikeet (group "Parrot"; blue head, orange breast, green back)
- `paradisaea_raggiana` Raggiana bird-of-paradise (new group "Bird-of-paradise"; red-orange flank plumes)
- `merops_apiaster` European bee-eater (new group "Bee-eater"; chestnut, yellow throat, turquoise belly)
- `mandrillus_sphinx` Mandrill (group "Primate"; red and blue face and rump, heavy canines)
- `caihong_juji` Caihong (Jurassic paravian dinosaur, a close relative of Anchiornis; iridescent
  rainbow neck and head, bony crest, dark body; reuse Anchiornis's group "Avialan" unless taxonomy says otherwise)

Report (short): species list (id, group, firstAge, a/d/hp/m, role, detail style), new groups and
taxa, any model you're unsure of.
