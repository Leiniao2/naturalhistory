# Sclerocarya birrea (Marula), plant id `sclerocarya`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 1.05, tall 0.95, wide 1.1, tint #C8E098.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("sclerocarya")

## 1 Identity
- Sclerocarya birrea, marula.

## 3 Size
- 10-18 m; rounded-umbrella savanna crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/sclerocarya (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/sclerocarya_b 01 (marula, side), 02/03 (S. birrea subsp. afra, open savanna trees, side)

Photo: stout single bole with crooked limbs, broad flat-topped/rounded open crown W/H ~1.3-1.5, crown base ~0.35-0.4H. Model before: small umbrella W/H 1.11, slim bole. Changed width 1->1.4, slender 22->10, squash 0.6, limbs 7, clumps 17, blob 0.3. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.11->1.30, bole slender 22->10; tile 11648->18922 (single 2029->2822)
