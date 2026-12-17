# Glyptostrobus (Chinese swamp cypress), plant id `glyptostrobus`

Game data: group Conifer, Cretaceous-extant, layer canopy, form Conifer / shape Buttressed, size 1.0, tall 0.9, wide 0.85, tint #D0E8A8.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("glyptostrobus")

## 1 Identity
- Glyptostrobus pensilis, Chinese swamp cypress.

## 2 Age
- Cretaceous-extant (fossils). Game OK.

## 3 Size
- 10-25 m; narrow cone; buttressed foot and knees in water.

## 5 Body plan and proportions
- Deciduous, feathery foliage.

## 10 References
- refs/glyptostrobus (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/glyptostrobus 02 (leafless tree, looking up), 03 (Villa Taranto), 01 (foliage). Photo: narrow cone, W/H ~0.35, straight trunk. Changed foliage 3->0 (airy fringe read as near-empty), density 1.3->1.4, width 0.3->0.36, tiers 11->13, whorl 5, crownAt 0.2->0.18. Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). Chinese swamp cypress: narrow conical crown W/H~0.35; sparse airy spire W/H 0.3 -> boughs foliage density 1.4, width 0.36, 13 tiers; tile 5.8k->23.8k
