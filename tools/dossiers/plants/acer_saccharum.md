# Acer saccharum (Sugar maple), plant id `acer_saccharum`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Round, size 1.05, tall 1.15, wide 0.95, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("acer_saccharum")

## 1 Identity
- Acer saccharum, sugar maple (autumn orange crown in game data).

## 3 Size
- 25-35 m; dense ovoid crown W/H ~0.65.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/acer_saccharum (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/acer_saccharum 01 (open-grown, side, autumn), 02-03 (park rows). Photo: dense broad oval, W/H ~0.85, crown from ~0.12H. Changed fork 0.35->0.25, crownBase 0.22->0.1, width 0.68->0.8, clumps 20, blob 0.32. Scores: proportions 2, silhouette 2, anatomy 1, colour 2 (data crown orange).

Verdict: improved after 2 round(s). open-grown sugar maple photo: dense oval crown W/H~0.85 from ~0.12H; crown from 0.3H -> fork 0.25, crownBase 0.1, width 0.8, 20 masses; tile 15.7k->20.3k
