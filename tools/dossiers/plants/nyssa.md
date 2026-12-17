# Nyssa (Tupelo), plant id `nyssa`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Oval, size 1.0, tall 1.1, wide 0.95, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("nyssa")

## 1 Identity
- Nyssa (tupelo).

## 3 Size
- 20-30 m; pyramidal-oval with a leader.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/nyssa (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/nyssa 04 (Golden Valley young tree in autumn, side), 01 (autumn leaves), 03 (N. ogeche)

Photo: excurrent oval-pyramidal crown W/H ~0.55-0.6, branches low (~0.15-0.2H), scarlet in autumn (data crown colour). Model before: W/H 0.59, crown from 0.16H. Changed crownBase 0.25->0.2, fork 0.25->0.2, width 0.55->0.58, clumps 15. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 0.59->0.62, crown base 0.16->0.10H, clumps 12->15; tile 139060->15108 (single 17662->2628)
