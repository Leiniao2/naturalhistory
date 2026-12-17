# Sassafras (Sassafras), plant id `sassafras`

Game data: group Flowering plant, Cretaceous-extant, layer canopy, form Broadleaf / shape Oval, size 0.9, tall 1.0, wide 0.95, tint #C8E8A0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("sassafras")

## 1 Identity
- Sassafras.

## 3 Size
- 15-25 m; oval irregular crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/sassafras (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/sassafras 03 (Cannizaro champion tree, side, partly hidden among other trees; weak ref). Photo: tall trunk, oblong irregular crown W/H ~0.6, crown base ~0.4H. Tried shape 5 (open clumps): too sparse, reverted. Final: slender 26, fork 0.4, crownBase 0.38, width 0.6, clumps 16, blob 0.3, leader, lighter leafC. Scores: proportions 2, silhouette 1-2, anatomy 1 (no mitten leaves/autumn colour), colour 2. Needs a better open-grown ref.

Verdict: improved after 3 round(s). photo oblong open crown W/H~0.6 base ~0.4H; lumpy generic blob -> leader + 16 smaller masses, W/H 0.68, crown 0.36-1.0H; brighter leaf; tile 20.4k (single 3.9k)
