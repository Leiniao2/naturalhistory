# Crataegus monogyna (Hawthorn), plant id `crataegus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.7, tall 0.95, wide 1.05, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("crataegus")

## 1 Identity
- Crataegus monogyna, hawthorn.

## 3 Size
- 5-10 m; dense rounded small tree, often multi-stemmed.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/crataegus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/crataegus 02 (small hawthorn tree, side), 04 (shrubby tree in bloom), 01 (blossom)

Photo: dense rounded small tree W/H ~0.9-1.0 on short multiple stems, crown from ~0.15H, white with blossom in May. Model before: W/H 0.99, slim stems. Changed width 0.9->1.0, slender 10, fork 0.18, clumps 16, blob 0.32. Scores: proportions 2, silhouette 2, anatomy 1, colour 1 (white crown renders flat grey), refinement 1.

Verdict: improved after 2 round(s). W/H 0.99->1.06, stouter stems, clumps 12->16; tile 44086->20557 (single 7465->4022)
