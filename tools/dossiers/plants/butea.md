# Butea monosperma (Flame of the forest), plant id `butea`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 0.9, tall 0.95, wide 0.95, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("butea")

## 1 Identity
- Butea monosperma, flame of the forest.

## 3 Size
- 10-15 m; crooked trunk, irregular open crown, orange flowers.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/butea (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/butea 01 (in bloom with leaves), 02 (crooked trunk), 04 (Bagh-e-Jinnah, open-grown leafy tree, side)

Photo: crooked leaning stout trunk, irregular open crown W/H ~1.0-1.2, crown base ~0.3H; flame-orange bloom on bare twigs in season. Model before: W/H 0.89, straight slim stem. Changed width 0.8->1.1, slender 10, lean 0.06->0.1, clumps 15, blob 0.28. Scores: proportions 2, silhouette 2, anatomy 1 (trunk leans but is not twisted), colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 0.89->1.13, lean 0.06->0.1, slender 22->10; tile 24458->17749 (single 4189->3130)
