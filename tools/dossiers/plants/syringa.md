# Syringa vulgaris (Lilac), plant id `syringa`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.7, tall 1.05, wide 0.95, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("syringa")

## 1 Identity
- Syringa vulgaris, lilac.

## 3 Size
- 3-6 m; multi-stemmed upright shrub-tree.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/syringa (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/syringa 01 (wild lilac tree, side), 02 (flowering shrub row), 04 (panicles). Photo: dense oval, W/H ~0.7-0.8, crown from ~0.1H, several stems. Changed shape 4->0, fork 0.1->0.12, crownBase 0.1->0.12, width 0.7->0.8, clumps 18, blob 0.3. Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). photos: lilac multi-stem shrub-tree, dense oval W/H~0.8 from ~0.1H; column (shape 4) -> ellipsoid, width 0.8, 18 masses; tile 21.8k->17.0k
