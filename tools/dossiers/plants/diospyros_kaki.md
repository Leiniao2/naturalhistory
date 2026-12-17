# Diospyros kaki (Persimmon), plant id `diospyros_kaki`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Round, size 0.8, tall 0.95, wide 0.95, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("diospyros_kaki")

## 1 Identity
- Diospyros kaki, persimmon.

## 3 Size
- 8-12 m; rounded crown, glossy leaves, orange fruit.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/diospyros_kaki (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/diospyros_kaki_c 04 (persimmon tree with fruit, autumn), 01/03 (fruit)

Reference form: rounded spreading small tree W/H ~0.9-1.0, crown base ~0.2H, orange autumn crown (data) and orange fruit. Model before: W/H 0.91, crown from 0.29H. Changed width 0.8->0.95, crownBase 0.22->0.2, fork 0.28, slender 14, clumps 15, blob 0.35. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1 (no good whole-tree side photo).

Verdict: improved after 2 round(s). W/H 0.91->1.12 (all-vertex), crown base 0.29->0.14H; tile 9702->13035 (single 1474->2566)
