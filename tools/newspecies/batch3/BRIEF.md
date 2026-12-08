# Batch 3: ~95 more animals in the thin lineages. Brief for the per-clade agents

Follow `tools/newspecies/batch2/BRIEF.md` in full (hard rules, map style vs habitats, combat
stats, species entry schema, 3D model, localization, new groups, checks), with these changes:

- Stage everything under `tools/newspecies/batch3/` instead of `batch2/`, with your CLADE name in
  place of the period: `batch3/<clade>.json`, `<clade>_loc.json`, `<clade>_groups.json`,
  `<clade>_taxa.json`, `<clade>_renders/`. New shared Blender modules: `tools/blender/nh_b3_<clade>_<plan>.py`.
- Existing species and groups: `batch3/existing_species.txt` and `batch3/existing_groups.txt`
  (group :: its path in the tree of life). No duplicates; avoid a second species of a genus already
  in the game unless clearly different and well known. Model file names must not clash with
  `Assets/Resources/Models/Species/*.fbx`.
- Your species are one lineage spread over its history: pick each `firstAge` from the real fossil
  record (living species with no fossils: the period their lineage is first known, or Quaternary),
  and spread them over the periods where the lineage lived. Mix famous fossils with characterful
  living species; varied habitats (sea, fresh water, land), lifestyles and sizes.
- Groups: reuse existing ones when they fit exactly (e.g. "Sea snail", "Land snail", "Beetle",
  "Ant", "Leech", "Tapeworm", "Early bivalve"); otherwise define new ones (e.g. "Planarian",
  "Fluke", "Nematode", "Polychaete", "Mussel", "Oyster", "Cicada", "Mantis") in `<clade>_groups.json`
  with a correct phylogeny path built from the constants in `tools/evolution/phylogeny.py` and
  tags from `tools/evolution/rules.py` `groups`. IMPORTANT, tags drive which body parts and
  behaviours a species may evolve (rules.py F/E dicts: e.g. flame cells need "Worm" or "Mollusc",
  insect items need the insect tags): give a new group the same tags as its closest existing group
  (read rules.py `groups` and copy, e.g. a new beetle group = the tags of "Beetle").
- Taxonomy (`<clade>_taxa.json`): the Evolution Tree classification in
  `Assets/Resources/Data/taxonomy.json` (read only). For every species give its deepest group
  (family, or as deep as is known), and add any missing taxa down to it:
  `{"taxa": [{"name": Latin, "parent": an existing or earlier-listed taxon, "rank": phylum|subphylum|class|subclass|superorder|order|suborder|infraorder|superfamily|family|clade}], "species": [{"id": ..., "taxon": ...}]}`.
  Put every new Latin taxon name into `<clade>_loc.json` too (Chinese with 门/纲/目/科 as the
  file already does for similar taxa; most European languages keep or adapt the Latin).
- Parasites: `diet` "Parasite" with `hosts` (groups or ids from the game). Swarms of tiny insects
  `mapStyle` "Swarm"; worms in sediment "Swim" with SaltWater or "Ground" on land as similar
  existing species (look at "Leech", "Tapeworm", "Priapulid worm", lumbricus_terrestris).

Report (short): species list (id, group, firstAge, a/d/hp/m), new groups and taxa, unsure models.
