# Batch 4: ~20 more insects. Brief for the per-lineage agents

Insects are thin in the game (80 of 1162 species). Follow `tools/newspecies/batch3/BRIEF.md`, which
follows `tools/newspecies/batch2/BRIEF.md`, in full (hard rules, map style vs habitats, combat stats,
species entry schema, 3D model, localization, new groups, taxonomy, checks), with these changes:

- Stage everything under `tools/newspecies/batch4/` with your LINEAGE name in place of the clade:
  `batch4/<lineage>.json`, `<lineage>_loc.json`, `<lineage>_groups.json`, `<lineage>_taxa.json`,
  `<lineage>_renders/`. New shared Blender modules: `tools/blender/nh_b4_<lineage>_<plan>.py`.
- Existing species and groups: `batch4/existing_species.txt`, `batch4/existing_groups.txt`.
  No duplicates; no second species of a genus already in the game; model file names must not
  clash with `Assets/Resources/Models/Species/*.fbx`.
- Fill the gaps: insect orders and lifestyles the game lacks, rather than more ants, beetles,
  roachoids or palaeodictyopterans (it already has many). About half famous fossils with a firm
  name in the literature, half characterful living species; spread `firstAge` over the periods
  (Carboniferous..Quaternary), using the real fossil record of each lineage.
- Each insect should play differently: give each a clear combat or lifestyle role (venom,
  armour, speed, camouflage, swarming, parasite, pollinator, aquatic hunter, burrower, ...).
- Read the existing insect models first (e.g. `tools/blender/` scripts of anax_imperator,
  lucanus_cervus, schistocerca_gregaria, vespa_mandarinia, hymenopus_coronatus,
  lethocerus_indicus, and the `nh_b3_insects_*` modules) and reuse their helpers; every model must
  read as its insect at game scale (silhouette, wings, legs, colours). Render and look at each.
- Other Claude sessions edit this repo at the same time. Touch nothing outside your own staged
  files, your new `tools/blender/` files and your new FBX + meta files. No git commands.

Report (short): species list (id, group, firstAge, a/d/hp/m, one-line role), new groups and taxa,
any model you are unsure of.
