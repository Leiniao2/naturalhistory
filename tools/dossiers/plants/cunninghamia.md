# Cunninghamia (Chinese fir), plant id `cunninghamia`

Game data: group Conifer, Cretaceous-extant, layer canopy, form Conifer / shape Columnar, size 1.0, tall 1.0, wide 1.0, tint #A0C8A0.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("cunninghamia")

## 1 Identity
- Cunninghamia lanceolata, China fir.

## 2 Age
- Genus Cretaceous-extant. Game OK.

## 3 Size
- 30-50 m; conical, ~0.35 H wide.

## 5 Body plan and proportions
- Stiff lanceolate leaves in two ranks, branches in whorls drooping at the tips.

## 10 References
- refs/cunninghamia (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/cunninghamia 01 (Wroclaw botanic garden tree, side), 03 (branch), 02 (cone)

Photo: broad dense irregular cone W/H ~0.5-0.6, foliage almost to the ground, light glossy green, drooping branch tips. Model before: narrow dark spruce spire W/H 0.35, crown from 0.08H. Changed width 0.35->0.52, density 1.5, droop 0.15->0.2, crownAt 0.1->0.05, needle/tip lighter green. Scores: proportions 2, silhouette 2, anatomy 2 (conifer whorls kept), colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 0.35->0.51, crown from 0.04H, lighter needles; tile 5704->20363 (single 1254->2915)
