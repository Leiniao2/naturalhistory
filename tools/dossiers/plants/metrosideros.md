# Metrosideros excelsa (Pohutukawa), plant id `metrosideros`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 1.0, tall 0.85, wide 1.3, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("metrosideros")

## 1 Identity
- Metrosideros excelsa, pohutukawa (red crown in flower).

## 3 Size
- 10-20 m; broad dome, often multi-stemmed, wider than tall.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/metrosideros (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/metrosideros_c 01 (coastal pohutukawa pair, side, flowering), 03 (park group), 02 (seed heads). Photo: broad rounded dome W/H ~1.5-1.7, crown from ~0.2H, several short trunks, red bloom. Changed shape 3->0, fork 0.2->0.18, width 1.3->1.5, stems 3->4, clumps 22, blob 0.32, squash 0.85. Scores: proportions 2, silhouette 2, anatomy 1 (trunks mostly hidden), colour 2.

Verdict: improved after 3 round(s). photo pohutukawa: broad dome W/H~1.6 on several short trunks, crown from ~0.2H; thin umbrella (shape 3) -> rounded dome, 4 stems, width 1.5, squash 0.85, 22 masses; tile 24.5k->22.9k
