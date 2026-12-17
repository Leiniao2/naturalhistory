# Cotinus coggygria (Smoke tree), plant id `cotinus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.75, tall 0.85, wide 1.2, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("cotinus")

## 1 Identity
- Cotinus coggygria, smoke tree.

## 3 Size
- 3-7 m; multi-stemmed rounded shrub-tree.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/cotinus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/cotinus_d 03/04 (smoke tree shrub with plumes, side), 01 (plumes and leaves)

Photo: dense rounded multi-stemmed shrub W/H ~1.2-1.3, foliage to the ground, covered with fluffy pink-tan smoke plumes. Model before: a few purple lumps on short stems, W/H 1.24, gaps. Changed stems 3->4, clumps 18, blob 0.32, perClump 4, crownBase 0.05->0.03, fork 0.08, width 1.1->1.08. Scores: proportions 2, silhouette 2, anatomy 1 (no wispy plume texture), colour 1 (data crown purple vs photo pinkish smoke), refinement 1.

Verdict: improved after 3 round(s). denser shrub, clumps 12->18, stems 3->4; tile 19415->16429 (single 3785->3597)
