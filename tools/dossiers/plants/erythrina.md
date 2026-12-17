# Erythrina crista-galli (Coral tree), plant id `erythrina`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Open, size 0.9, tall 0.85, wide 1.1, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("erythrina")

## 1 Identity
- Erythrina crista-galli, cockspur coral tree.

## 3 Size
- 5-10 m; irregular open crown, red flowers.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/erythrina (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/erythrina 02 (Lisbon street tree, side), 03 (roots), 01 (pods)

Photo: rounded crown W/H ~1.1 on a short bole (crown from ~0.2H), green leaves dotted with red flower racemes. Model before: W/H 1.02, crown from 0.34H, whole crown red. Changed width 0.9->1.1, crownBase 0.3->0.22, fork 0.25->0.22, slender 12, clumps 17, blob 0.28. Scores: proportions 2, silhouette 2, anatomy 1, colour 1 (plants.json crown colour paints the whole canopy red; photo is green with red flowers: data), refinement 1.

Verdict: improved after 2 round(s). W/H 1.02->1.13, crown base 0.34->0.10-0.22H; colour needs data fix (crown field); tile 19899->13573 (single 2974->2953)
