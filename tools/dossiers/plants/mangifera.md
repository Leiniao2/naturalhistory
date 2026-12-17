# Mangifera (Mango), plant id `mangifera`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Dome, size 1.1, tall 1.05, wide 1.1, tint #88B870.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("mangifera")

## 1 Identity
- Mangifera (mango).

## 3 Size
- 15-30 m; dense dark evergreen dome.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/mangifera (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/mangifera_c (branch, fruit, panicle): no whole-tree photo. Form from general knowledge: dense dark evergreen dome, W/H ~1.0-1.2, crown from ~0.15H. Changed fork 0.28->0.25, crownBase 0.2->0.15, width 0.95->1.0, clumps 20, blob 0.32. Scores: proportions 2 (unverified), silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). mango: dense dark dome W/H~1.1 from ~0.15H (refs only fruit/flowers, form from knowledge); crownBase 0.2->0.15, width 1.0, 20 masses: W/H 1.17; tile 25.6k->26.3k
