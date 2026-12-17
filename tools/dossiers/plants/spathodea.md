# Spathodea campanulata (African tulip tree), plant id `spathodea`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Emergent, size 1.15, tall 1.0, wide 0.9, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("spathodea")

## 1 Identity
- Spathodea campanulata, African tulip tree.

## 3 Size
- 15-25 m; dense oval crown with scarlet flowers.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/spathodea (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/spathodea 01 (Funchal, crown), 03 (Tenerife, whole tree side), 02 (flowers)

Photo: dense rounded-oval crown W/H ~0.85-0.9, crown base ~0.3H, dark green with orange-red flower clusters on top. Model before: W/H 0.69, all orange. Changed width 0.6->0.75, slender 18, fork 0.33, clumps 16, blob 0.36. Scores: proportions 2, silhouette 2, anatomy 1, colour 1 (crown field paints whole crown orange; photo is green with orange flowers: data), refinement 1.

Verdict: improved after 2 round(s). W/H 0.69->0.89; colour needs data fix; tile 26603->23535 (single 3312->3418)
