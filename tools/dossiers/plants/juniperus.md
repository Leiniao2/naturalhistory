# Juniperus (Juniper), plant id `juniperus`

Game data: group Conifer, Paleogene-extant, layer canopy, form Conifer / shape Columnar, size 0.8, tall 0.9, wide 0.95, tint #A8B898.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("juniperus")

## 1 Identity
- Juniperus (juniper).

## 2 Age
- Paleogene-extant. Game OK.

## 3 Size
- Shrubs to trees ~10-15 m; many columnar or conical.

## 5 Body plan and proportions
- Scale or needle leaves, blue-green; upswept branches; blue berry-cones.

## 10 References
- refs/juniperus (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/juniperus 02 (Yyteri dune juniper, side), 04 (Galicia columnar, side), 03 (prostrate form)

Photo: dense blunt column or irregular bush W/H ~0.45-0.6, foliage to the ground, solid grey-green mass. Model before: sparse spike W/H 0.38, 7 tiers of 3 sprays. Changed foliage sprays->boughs, density 1->3, tiers 7->14, whorl 3->4, width 0.3->0.45, crownAt 0, blunt top. Scores: proportions 2, silhouette 1 (still feathery-edged, photo is a solid mass), anatomy 2, colour 2, refinement 1.

Verdict: improved after 3 round(s). W/H 0.38->0.58, density 1->3, tiers 7->14, blunt; tile 23520->25090 (single 4054->3532)
