# Bauhinia blakeana (Orchid tree), plant id `bauhinia`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 0.9, tall 0.9, wide 1.0, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("bauhinia")

## 1 Identity
- Bauhinia x blakeana, Hong Kong orchid tree.

## 3 Size
- 6-12 m; spreading umbrella.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/bauhinia (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/bauhinia 01 (flower), 03/04 (Bauhinia blakeana street trees, side)

Photo: spreading, slightly drooping irregular crown W/H ~1.2, low crown base ~0.2H, green foliage with scattered magenta flowers. Model before: umbrella W/H 0.98, crown from 0.33H, all magenta. Changed shape umbrella->ellipsoid, width 1->1.2, crownBase 0.25->0.22, squash 0.7, droop 0.1, clumps 17, blob 0.3, slender 14. Scores: proportions 2, silhouette 2, anatomy 1, colour 1 (crown field paints canopy magenta; photo mostly green: data), refinement 1.

Verdict: improved after 2 round(s). W/H 0.98->~1.2, crown base 0.33->0.22H; colour needs data fix; tile 24458->17351 (single 4189->3513)
