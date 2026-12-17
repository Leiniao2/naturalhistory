# Juglans (Walnut), plant id `juglans`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Round, size 1.1, tall 1.1, wide 1.15, tint #D8EEA8.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("juglans")

## 1 Identity
- Juglans (walnut).

## 3 Size
- 20-35 m; broad rounded crown, pinnate leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/juglans (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/juglans_c 02 (open-grown walnut in field, winter, side), 03 (autumn crown), 01 (fruit)

Photo: short bole, broad rounded open crown W/H ~1.1-1.3, crown base ~0.3H, light green pinnate foliage. Model before: W/H 1.05, slim bole. Changed width 0.95->1.1, slender 18->14, crownBase 0.28->0.3, limbs 6, clumps 15, blob 0.33, leafC lighter. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.05->1.12, slender 18->14, lighter leaf; tile 10500->17821 (single 1474->2457)
