# Tilia (Linden), plant id `tilia`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Dome, size 1.1, tall 1.15, wide 0.9, tint #E0F4B8.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("tilia")

## 1 Identity
- Tilia (lime/linden).

## 3 Size
- 20-40 m; tall ovoid dome.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/tilia (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/tilia 01 (Dobbertin abbey: tall lindens, side), 02 (flowers), 03 (flower)

Photo: tall dense ovoid-dome crown W/H ~0.65-0.75, foliage low (~0.15H), straight bole. Model before: all-vertex W/H 0.73, crown from 0.27H. Changed crownBase 0.2->0.15, fork 0.4->0.3, width 0.65->0.7, slender 20->18, clumps 16, blob 0.36. Scores: proportions 2, silhouette 2, anatomy 1 (blob foliage), colour 2, refinement 1.

Verdict: improved after 2 round(s). crown base 0.27->0.23H, W/H 0.73->0.84 (all-vertex), clumps 12->16; tile 34382->26000 (single 4401->3944)
