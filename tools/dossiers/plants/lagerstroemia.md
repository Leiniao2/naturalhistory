# Lagerstroemia indica (Crape myrtle), plant id `lagerstroemia`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.8, tall 1.1, wide 0.95, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("lagerstroemia")

## 1 Identity
- Lagerstroemia indica, crape myrtle.

## 3 Size
- 3-7 m; multi-stemmed vase, smooth mottled bark.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/lagerstroemia (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/lagerstroemia_d 03, 04 (flowering multi-stem trees, side), 02, 01 (pollarded). Photo: multi-stem vase, crown from ~0.35H, W/H ~0.7-0.8, pink bloom masses. Changed width 0.7->0.85, clumps 18, blob 0.3 (shape 2 vase, 3 stems kept). Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). photos crape myrtle: multi-stem vase, crown from ~0.35H, W/H~0.7-0.8; narrow vase of few masses -> width 0.85, 18 masses; tile 20.4k->15.7k
