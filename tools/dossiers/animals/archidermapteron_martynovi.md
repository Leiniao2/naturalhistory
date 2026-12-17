# Archidermapteron martynovi - dossier

1. **Identity**: Archidermapteron martynovi Vishniakova 1980; stem Dermaptera (Archidermaptera, Protodiplatyidae group). A primitive earwig without forceps. Living look-alike: Forficula auricularia (body, tegmina, wing package) - cerci entirely different.
2. **Age**: PBDB: Karabastau Fm., Mikhailovka (Aulie), Karatau, Kazakhstan; Kimmeridgian 154.8-149.2 Ma. Game Jurassic-Jurassic OK. (Wikipedia says "found in Russia" - USSR-era wording; PBDB country KZ.)
3. **Size**: no measurement found (single specimen; Wikipedia gives none). Game sizeCm 1.5 kept (plausible for Jurassic archidermapterans, ~1-2 cm; unverified).
4. **Sexes**: unknown; single specimen.
5. **Body plan**: earwig body: flat prognathous head, square pronotum, short tegmina covering the mesothorax with hind-wing tips folded beneath ("wing package", Wikipedia), long abdomen; cerci long, filiform, many-segmented, ~80% of body length (as long as thorax + abdomen) and longer than antennae (Wikipedia). Legs short, splayed, 3 tarsomeres (as in Dermaptera).
6. **Surface**: smooth sclerites; segment rings in geometry.
7. **Colour**: unknown; brown with paler legs (inferred from Forficula).
8. **Posture/movement**: ground crawler (Ground, mapLegs 3, mapHip 0.31; build prints 0.30 - kept).
9. **Ecology**: omnivore litter-dweller (inferred). OK.
10. **References**:
    - Wikipedia "Archidermapteron" (cerci, wing package); PBDB occ:1199231 (locality/age)
    - Forficula auricularia (Commons): MHNT female dorsal; female side; Bastavales live (side/oblique); 2024 live (front-ish) - living relative
    - no image of the fossil itself obtained (Wikipedia links an external drawing only); no top view of the fossil.
11. **Data problems**: none confirmed. sizeCm unverified.

## Model log
- r0: hind legs trailing far back along the abdomen (forced into the rear third of a long model), cerci 66% of body with 10 coarse beads; no hind-wing tips.
- r1 (final): all legs on the thorax, short and splayed, femur/tibia/3-part tarsus with claws; cerci 80% of body, 22 segments; hind-wing tips beneath the tegmina. Map note: middle and hind pairs now both fall in the middle third of the model length, so they swing in phase on the map. Tris 5096 -> 6276.
- Map legs (2026-12-14): measured on the exported Archidermapteron.fbx (feet = lowest 4% of the
  height, 3-means along the length from the antenna tips): front 0.212, middle 0.369, hind 0.503
  (below-hip vertices: 0.218 / 0.367 / 0.497). Set species.json mapLegFront 0.21, mapLegRear 0.50
  (the middle pair falls at the midpoint 0.355, close to 0.369) and mapLegBand 0.15 (narrower blend:
  the pairs are only ~0.14 of the length apart). Note: if LimbMeshes.ForWalker can mark the legs in
  the mesh, the shader uses those marks and these fields are ignored.

- 2026-12-14: mapLegFront/mapLegRear/mapLegBand (0.21/0.50/0.15) removed again. mapLegs 3 + Ground makes it a tripod walker (SpeciesColonies.StepsInTripod): LimbMeshes.ForWalker marks each leg in the mesh and the shader then uses those marks (_StrideLegPos.w = 2), ignoring the fields. They would only apply if the legs could not be told apart in the mesh (then the 3-pair placement works correctly). No code changed.
