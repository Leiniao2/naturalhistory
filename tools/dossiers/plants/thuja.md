# Thuja (Arborvitae), plant id `thuja`

Game data: group Conifer, Paleogene-extant, layer canopy, form Conifer / shape Columnar, size 0.95, tall 1.05, wide 0.85, tint #B8D890.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("thuja")

## 1 Identity
- Thuja (arborvitae); model follows T. occidentalis.

## 2 Age
- Paleogene-extant. Game OK.

## 3 Size
- 10-20 m; narrow cone ~0.3 H wide.

## 5 Body plan and proportions
- Flat fan-like sprays of scale leaves, red-brown shredding bark.

## 10 References
- refs/thuja (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/thuja 01 (young Thuja occidentalis, side), 03 (row of columns, side), 02 (cones/sprays)

Photo: dense narrow column/cone W/H ~0.3-0.35, foliage to the ground, flat sprays, solid outline. Model before: sparse spiky spire with gaps, W/H 0.38. Changed profile 0->1 (column), density 1->2.2, tiers 13->16, crownAt 0.05->0.02, needle/tip lighter. Scores: proportions 2, silhouette 2 (still slightly ragged), anatomy 2, colour 2, refinement 1.

Verdict: improved after 2 round(s). density 1->2.2, tiers 13->16, column profile; W/H 0.38->0.40; tile 5225->29695 (single 1094->4255)
