# Arachnids batch: 11 more spiders and close relatives. Brief for the per-set agents

Repo: /Users/bytedance/repoE/naturalhistory (Unity hex-map natural-history game). The game has only
two true spiders (joro_spider, nephila_jurassica) and few arachnids on land. Two agents each build one
SET (listed below), staged under `tools/newspecies/arachnids/`; the coordinator merges afterwards
(`python3 tools/newspecies/merge.py --dir tools/newspecies/arachnids`).
`tools/newspecies/batch4/` and `tools/newspecies/birds/` belong to other sessions: never write there.

Follow `tools/newspecies/batch3/BRIEF.md` in full, which itself follows
`tools/newspecies/batch2/BRIEF.md` (hard rules, map style vs habitats, combat stats, species entry
schema, 3D model, localization, new groups, taxonomy, checks), with these changes:

- Stage under `tools/newspecies/arachnids/` with your SET name: `arachnids/<set>.json`,
  `<set>_loc.json`, `<set>_groups.json`, `<set>_taxa.json`, `<set>_renders/`. New shared Blender
  modules: `tools/blender/nh_ar_<set>_<plan>.py` (the two agents must not share or edit each other's).
- Existing species and groups: `arachnids/existing_species.txt`, `arachnids/existing_groups.txt`.
  Model file names must not clash with `Assets/Resources/Models/Species/*.fbx`.
- Read the existing arachnid models first and reuse their helpers: `tools/blender/joro_spider.py`,
  `nephila_jurassica.py`, `weygoldtina_anglica.py`, `eophalangium_sheari.py`,
  `gigantoscorpio_willsi.py`, `pulmonoscorpius_kirktonensis.py`, `nh_mite.py`, `nh_car_arthropod.py`.
  Every model must read as its animal at game scale: eight legs (plus pedipalps; solifuges' big
  chelicerae; the vinegaroon's whip tail and pincer palps; the scorpion's tail and sting), the
  right proportions and colours. Render each and LOOK at it.
- Each species should play differently (give each a clear role): venom hitter, ambusher, web
  trapper, sprinter, armoured tank, burrower, swimmer, spider-hunter... Stats per batch2 rules;
  remember the size rules (10x apart can't fight) and give hunters sensible `prey` (groups or ids,
  e.g. "Small animals", "Beetle", "Cockroach", "Fly", "Orb-weaver spider" ...; check they exist).
- Groups: existing ones to reuse where exact: "Orb-weaver spider", "Scorpion", "Uraraneid",
  "Whip spider", "Harvestman", "Trigonotarbid". New groups (define in `<set>_groups.json`, tags
  exactly ART+["Chelicerate","Terrestrial arthropod"] like the existing arachnids; path from
  `tools/evolution/phylogeny.py` constants, e.g. ARACH + "/Tetrapulmonata/Araneae/Mesothelae"):
  suggested "Mesothele spider", "Tarantula" (Mygalomorphae, for both mygalomorphs), "Cobweb spider",
  "Jumping spider", "Diving bell spider", "Camel spider" (Solifugae), "Vinegaroon" (Thelyphonida).
  The fossil set defines its own new groups, the living set its own; if both need one, the
  living set defines "Tarantula" and the fossil set reuses that name without defining it.

## Set "fossil" (4)
- `palaeothele_montceauensis` Palaeothele, Carboniferous mesothele spider (segmented abdomen), Montceau-les-Mines
- `rosamygale_grauvogeli` Rosamygale, Triassic mygalomorph (tarantula relative), Vosges
- `mongolarachne_jurassica` Mongolarachne, large Jurassic spider of Daohugou (long feathery legs)
- `chimerarachne_yingi` Chimerarachne, Cretaceous Burmese-amber tailed spider-relative (group "Uraraneid")

## Set "living" (7), all `firstAge` Quaternary unless the lineage's fossil record says otherwise
- `theraphosa_blondi` Goliath birdeater (tarantula; urticating hairs, huge HP, slow)
- `latrodectus_mactans` Southern black widow (cobweb spider; neurotoxic venom, web trapper)
- `portia_fimbriata` Fringed jumping spider (Portia; hunts other spiders, clever ambusher)
- `argyroneta_aquatica` Diving bell spider (lives under fresh water in an air bell; Swim, FreshWater)
- `galeodes_arabs` Camel spider (solifuge; desert sprinter, huge jaws, no venom)
- `mastigoproctus_giganteus` Giant vinegaroon (whip scorpion; acetic-acid spray, pincer palps)
- `leiurus_quinquestriatus` Deathstalker scorpion (group "Scorpion"; one of the most venomous)

Report (short): species list (id, group, firstAge, a/d/hp/m, role), new groups and taxa, unsure models.
