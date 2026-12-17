# Parrotia persica (Persian ironwood), plant id `parrotia`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 0.85, tall 0.8, wide 1.15, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("parrotia")

## 1 Identity
- Parrotia persica, Persian ironwood.

## 3 Size
- 6-12 m; broad, spreading, multi-stemmed.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/parrotia (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/parrotia 01 (Mariemont specimen, side, autumn), 03 (upright form), 02 (leaves). Photo: wide low mound W/H ~1.6-2, foliage from the ground, multi-stem. Changed shape 3->0, stems 3->4, fork 0.15->0.12, crownBase 0.15->0.05, width 1.15->1.6, clumps 22, blob 0.28, squash 0.65. Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). photo Persian ironwood: low wide multi-stem mound W/H~1.8 from the ground; thin flat umbrella -> 4 stems, crownBase 0.05, width 1.6, 22 masses; tile 24.4k->18.8k
