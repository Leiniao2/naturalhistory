# Birds batch: 20 more birds. Brief for the per-set agents

Repo: /Users/bytedance/repoE/naturalhistory (Unity hex-map natural-history game). The game has about
40 birds and needs more. Three agents each build one SET of birds (listed below), staged under
`tools/newspecies/birds/`; the coordinator merges afterwards
(`python3 tools/newspecies/merge.py --dir tools/newspecies/birds`).
(`tools/newspecies/batch4/` belongs to another session's insect batch: never write there.)

Follow `tools/newspecies/batch3/BRIEF.md` in full, which itself follows
`tools/newspecies/batch2/BRIEF.md` (hard rules, map style vs habitats, combat stats, species entry
schema, 3D model, localization, new groups, taxonomy, checks), with these changes:

- Stage under `tools/newspecies/birds/` with your SET name: `birds/<set>.json`, `<set>_loc.json`,
  `<set>_groups.json`, `<set>_taxa.json`, `<set>_renders/`. New shared Blender modules:
  `tools/blender/nh_birds_<set>_<plan>.py`. Per-species scripts `tools/blender/<id>.py`.
- Existing species and groups: `birds/existing_species.txt` and `birds/existing_groups.txt`.
  Model file names must not clash with `Assets/Resources/Models/Species/*.fbx`.
- Build exactly the species of your set (ids below). If one turns out impossible (e.g. a clash you
  find), say so in the report instead of substituting silently.
- firstAge from the real fossil record of the species (or its genus when the species has none;
  living species without fossils: Quaternary); lastAge "" for living species, and for recently
  extinct ones follow `raphus_cucullatus` / `dinornis_robustus` in species.json.
- Groups: reuse existing bird groups when they fit exactly ("Avialan" for stem birds outside the
  crown, "Eagle", "Owl", "Parrot", "Penguin", "Ostrich", "Moa", "Songbird", "Waterfowl", ...).
  Otherwise define a new group in `<set>_groups.json` with the tags `BIRD` (rules.py) and a
  correct path built from the phylogeny.py constants (look at how "Ostrich", "Moa", "Parrot",
  "Eagle", "Avialan" are defined there and extend them). Do not invent a new group for a species
  an existing group already covers.
- Look at the existing bird models first and reuse their helpers: `tools/blender/nh_pal_bird.py`,
  `nh_neo_bigbird.py`, `raphus_cucullatus.py`, `superb_lyrebird.py`, `vegavis_iaai.py`,
  `gastornis_giganteus.py`, and the scripts of the birds listed in existing_species.txt
  (`tools/blender/<id>.py`). Fliers use mapStyle "Soar" with wingBeat/wingRoot like the existing
  fliers; flightless walkers "Ground"; divers/swimmers as the penguins and Hesperornis; check the
  render reads as THAT bird (bill shape, crest, casque, colours, proportions).
- Combat roles: make each bird clearly distinctive (e.g. cassowary hard-hitting kicker, peregrine
  moves 4 and fragile, harpy eagle a hard hitter, elephant bird a huge-HP tank, kiwi a burrowing
  nocturnal prober, swift moves 4 with tiny HP). Prey lists must name species ids or groups that
  exist in the game (or are added in this batch), as existing hunters do.
- Other Claude sessions edit this repo at the same time. Touch nothing outside your own staged
  files, your new `tools/blender/` files and your new FBX + meta files. No git commands.

## Sets

- `mesozoic` (6): jeholornis_prima (Jeholornis prima), sapeornis_chaoyangensis (Sapeornis
  chaoyangensis), longipteryx_chaoyangensis (Longipteryx chaoyangensis, enantiornithine),
  yanornis_martini (Yanornis martini), eocypselus_rowei (Eocypselus rowei, Paleogene),
  messelornis_cristata (Messelornis cristata, Paleogene).
- `ratites` (7): casuarius_casuarius (Southern cassowary), aepyornis_maximus (Elephant bird),
  apteryx_mantelli (North Island brown kiwi), pinguinus_impennis (Great auk), strigops_habroptilus
  (Kakapo), pavo_cristatus (Indian peafowl), opisthocomus_hoazin (Hoatzin).
- `raptors` (7): sagittarius_serpentarius (Secretarybird), falco_peregrinus (Peregrine falcon),
  harpia_harpyja (Harpy eagle), balaeniceps_rex (Shoebill), corvus_corax (Common raven),
  ramphastos_toco (Toco toucan), apus_apus (Common swift).

Report (short): species list (id, group, firstAge, a/d/hp/m, role), new groups and taxa, any
model you are unsure of.
