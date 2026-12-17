# Nothofagus (Southern beech), plant id `nothofagus`

Game data: group Flowering plant, Cretaceous-extant, layer canopy, form Broadleaf / shape Layered, size 0.95, tall 1.1, wide 0.95, tint #B8D898.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("nothofagus")

## 1 Identity
- Nothofagus (southern beech).

## 3 Size
- 20-40 m; layered crown of small leaves in flat sprays.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/nothofagus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/nothofagus 02 (N. cliffortioides adult, side), 03-04 (leaf close-ups). Photo: dense broad crown, W/H ~0.8, foliage from ~0.15H, layered. Changed fork 0.3->0.25, crownBase 0.2->0.14, width 0.7->0.8, clumps 22, blob 0.3 (squash 0.5 kept for the layered look). Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). photo N. solandri dense broad crown W/H~0.8 from ~0.15H; sparse layered puffs W/H 0.71 base 0.27H -> 22 masses, W/H 0.88, base 0.19H; tile 17.1k->19.0k
