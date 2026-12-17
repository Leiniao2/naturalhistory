# Paulownia tomentosa (Empress tree), plant id `paulownia`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Round, size 1.0, tall 1.05, wide 1.1, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("paulownia")

## 1 Identity
- Paulownia tomentosa, princess tree.

## 3 Size
- 12-20 m; broad rounded crown of very large leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/paulownia (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/paulownia_c 01 (flowering street tree, side), 02 (flowering branches), 04 (flower close-up). Photo: broad rounded dome, W/H ~1.3, crown from ~0.25H, dense lilac bloom. Changed fork 0.35->0.3, crownBase 0.3->0.25, width 0.9->1.15, clumps 18, blob 0.32. Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). photo flowering princess tree: broad dome W/H~1.3, crown from ~0.25H; W/H 0.9 dome -> width 1.15, crownBase 0.25, 18 masses; tile 24.2k->24.3k
