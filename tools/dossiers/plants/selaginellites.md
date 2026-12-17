# Selaginellites, plant id `selaginellites`

## 1 Identity
- Selaginellites Zeiller, form genus for fossil heterosporous spikemosses (Selaginellales) resembling living Selaginella; game entry S. crassicinctus Hoskins & Abbott 1956, a cone (strobilus) with Selaginella-type megaspores and microspores. Living look-alike: creeping Selaginella (S. kraussiana, S. apoda).
- Sources: PBDB taxon 288966 ; Hoskins & Abbott 1956, J. Paleontology ("Selaginellites crassicinctus, a new species from the Desmoinesian Series of Kansas") ; Taylor, Taylor & Krings, Paleobotany (2009), Selaginellales.

## 2 Age
- Genus (PBDB): 50 occurrences, Emsian (Early Devonian, ~400 Ma) to Albian (Early Cretaceous, ~110 Ma).
- Species S. crassicinctus: Desmoinesian (Moscovian, Middle Pennsylvanian), Kansas only.
- Game had Carboniferous-Triassic -> fixed to Carboniferous-Carboniferous (species entry, AGE RULE). Description "known from the Carboniferous onwards" -> "known from the Devonian to the Cretaceous" (genus range) + 9 translations.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Living analogue | creeping shoots 5-30 cm, mats; leaves 1-3 mm, 4-ranked | Flora of N. America (Selaginella) |
| Cones (S. crassicinctus) | slender, ~1-4 cm, four-ranked sporophylls | Hoskins & Abbott 1956 (summary) |
- plants.json size 0.9 (Clubmoss scale): small mat - fine.

## 4 Sexes / stages
- Heterosporous; cones with mega- and microsporangia. Drawn: ~80% of mats with 2-4 erect cones.

## 5 Body plan
- Prostrate, flat-branching sprays of four-ranked scale leaves (anisophyllous) forming a mat; erect four-angled strobili at spray tips. Vegetative morphology inferred from Selaginella (the species is known from cones).

## 6 Surface
- Leaves as jagged leafy ribbons (SelaSpray); strobili with alternating sporophyll rings.

## 7 Colour (inferred)
- Fresh to dark green (tint #80B060); cones pale yellow-green (fruit #ECC85C).

## 8 Posture
- Prostrate, tips lifting; cones erect.

## 9 Ecology
- Coal-swamp floor and wet ground (coal-ball and compression floras); terrains CoalSwamp/Wetland/Rainforest ok.

## 10 References
- refs/selaginellites_a/01 Selaginellites sp. compression on shale, side-on specimen (Commons kz) - fossil, poorly visible.
- refs/selaginellites_b/01 Selaginella in amber (Cretaceous, paper figure), top - second source showing the four-ranked sprays.
- refs/selag_d/01 S. apoda mat, top (living analogue, from the w00 selaginella set); refs/selag_e/03 S. selaginoides with erect cones, side.
- No 3/4 or side view of the fossil plant exists; habit inferred from Selaginella.

## 11 Data problems
- Ages fixed (see 2). Description fixed (genus range).

## Model
- AddSelaginellites (PlantShapesGround.cs): 5-7 SelaSpray sprays (shared helper, unchanged) + 2-4 erect Strobilus cones at the main spray tips. ~1.0k tris/plant, tile 19.9k.
