# Carya (Hickory), plant id `carya`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Tall, size 1.1, tall 1.1, wide 0.9, tint #E8F4B0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("carya")

## 1 Identity
- Carya (hickory).

## 3 Size
- 20-35 m; tall oval crown on a long bole.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/carya (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/carya_d 01 (park trees, side), 02-03 (seedling, leaves). Photo: straight bole, oval crown W/H ~0.7-0.8, crown from ~0.3H. Changed crownBase 0.4->0.3, width 0.55->0.7, clumps 20, blob 0.3. Scores: proportions 2, silhouette 2, anatomy 1 (no shaggy bark), colour 2.

Verdict: improved after 2 round(s). photo park hickories: oval crowns W/H~0.75 from ~0.3H on straight trunks; narrow crown W/H 0.55 from 0.4H -> crownBase 0.3, width 0.7, 20 masses: W/H 0.81; tile 114.2k->20.9k (single 16.3k->3.1k)
