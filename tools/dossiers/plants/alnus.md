# Alnus (Alder), plant id `alnus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Oval, size 0.9, tall 1.1, wide 0.85, tint #C8E8A8.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("alnus")

## 1 Identity
- Alnus (alder).

## 3 Size
- 15-25 m; narrow pyramidal-oval with a leader; dark leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/alnus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/alnus_b 02 (open-grown Alnus glutinosa, side), 03 (alder wood, trunks)

Photo: single straight bole, dense oval crown W/H ~0.6, crown base ~0.2H. Model before: narrow cone W/H 0.53 down to 0.10H, very dark. Changed shape cone->ellipsoid, width 0.5->0.55, crownBase 0.2->0.22, fork 0.25, slender 24->22, clumps 15, leafC brighter. Scores: proportions 2, silhouette 2, anatomy 1 (blob foliage), colour 2, refinement 1.

Verdict: improved after 4 round(s). W/H 0.53->0.69, crown base 0.10->0.13-0.22H, cone->oval; tile 108192->12933 (single 14766->2220)
