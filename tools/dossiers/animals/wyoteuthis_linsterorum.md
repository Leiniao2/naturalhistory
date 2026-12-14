# Wyoteuthis linsterorum (Wyoteuthis)

1. **Identity**: Belemnite (Belemnitida, Megateuthididae), a squid-like coleoid with an internal calcite guard. Living look-alike: a stout loliginid/ommastrephid squid. Described 2023 (Papers in Palaeontology).
2. **Age**: Oxfordian, ~160 Ma, Redwater Shale Member, Sundance Formation, Wyoming. Game: Jurassic-Jurassic. OK.
3. **Size**: whole animal ~55-60 cm mantle tip to arm ends (Univ. Manchester press release: ~60 cm; ScienceAlert: 55-60 cm). Guard ~60 mm across at the front, preserved ~10 cm, estimated 160-175 mm complete. Typical Sundance belemnites (Pachyteuthis) 5-10 cm x 1-2 cm guards. **sizeCm 40 -> 60** (fixed).
4. **Sexes / stages**: unknown; adult modelled.
5. **Body plan**: mantle stout and barrel-like ("chunky but rather short squid"); mantle diameter ~0.2 of total length (inferred from 6 cm guard in a ~60 cm animal; model 0.36 incl. fins, mantle 0.21); rhombic fins on the rear third; 10 subequal arms with paired hook rows, no long tentacles (belemnite soft-part fossils, Posidonia Shale, Commons Fossil-Belemnoidea-complete); arms ~1/3 of total length; large eyes on a short head; funnel below. Blunt rear over the guard.
6. **Surface**: smooth skin with chromatophores (normal-map detail only); hooks as pale marks on the arms' inner faces.
7. **Colour**: unknown; reddish-brown chromatophores over a pale body, like living squid (inferred).
8. **Posture/movement**: jet swimming, fins for steering; swims mantle-first (mapBackward true) - consistent with Swim, horizontal pose, arms to -Y.
9. **Ecology**: carnivore of the shallow Sundance Sea (small fish, crustaceans).
10. **References**:
   - https://www.manchester.ac.uk/about/news/peculiar-new-species-of-jurassic-squid-found-in-wyoming/ (sizes)
   - https://www.sciencealert.com/scientists-found-a-barrel-shaped-squid-like-creature-from-the-jurassic-one-of-the-chunkiest (guard 60 mm, est. 160-175 mm, total 55-60 cm)
   - Commons Fossil-Belemnoidea-complete.jpg (side, soft parts + hooked arms); WDC belemnite with tentacle hooklets (dorsal/ventral slab); BelemniteDB2.jpg (life restoration, three-quarter; D. Bogdanov); Belemnitenrostren.jpg (guards, shape of rear).
   - No Wyoteuthis-specific image on Commons; no front or top view of a living belemnite exists - inferred from squid.
11. **Data problems**: sizeCm 40 -> 60 (species.json, prompts.json, 6 existing_species.txt copies). Description (guard ~10 cm x 6 cm, megateuthidid) agrees with the press release; kept.

## Model log
- r0: good overall squid shape; fins flat rhombic slabs (nh.flat_panel), eyes protruding goggles, mantle a bit slender.
- r1: fins rebuilt as nh_foil aerofoils (rounded outer corner); eyes sunk 0.016 into sockets.
- r2: mantle radius +12-15% (barrel-like, guard 6 cm wide). tris 6044 -> 7488. Verdict good.
