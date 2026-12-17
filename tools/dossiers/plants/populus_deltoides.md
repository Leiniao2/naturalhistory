# Populus deltoides (Cottonwood), plant id `populus_deltoides`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Round, size 1.15, tall 1.2, wide 1.1, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("populus_deltoides")

## 1 Identity
- Populus deltoides, eastern cottonwood.

## 3 Size
- 25-40 m; massive, broad irregular crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/populus_deltoides (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/populus_deltoides_c 03, 04 (open-grown, side, leafless), 01 (leaves). Photo: short stout trunk forking into a broad vase/dome, W/H ~1.1-1.2, crown from ~0.3H. Changed shape 0->2, slender 18->16, fork 0.35->0.3, crownBase 0.35->0.3, width 0.85->1.1, clumps 20. Scores: proportions 2, silhouette 2, anatomy 1, colour 0-1 (crown colour data is white cotton; should probably be green or gold).

Verdict: improved after 2 round(s). photo cottonwood: broad open vase-dome W/H~1.1-1.2 from ~0.3H; narrow dome W/H~0.8 -> vase, width 1.1, 20 masses; tile 6.0k->19.2k. Data question: plants.json crown colour #F4F2EA (white cotton) paints the whole crown white-grey
