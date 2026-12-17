# Liquidambar styraciflua (Sweetgum), plant id `liquidambar`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Oval, size 1.0, tall 1.15, wide 0.9, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("liquidambar")

## 1 Identity
- Liquidambar styraciflua, sweetgum.

## 3 Size
- 20-35 m; pyramidal with a leader when young.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/liquidambar (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/liquidambar_b 03 (autumn tree, side), 01-02 (fruit/leaf). Photo: oval-pyramidal crown, W/H ~0.55-0.6, foliage from ~0.12H, excurrent trunk. Changed shape 1->0, crownBase 0.2->0.12, width 0.55->0.62, clumps 22, blob 0.3. Scores: proportions 2, silhouette 2, anatomy 1, colour 2 (data crown colour is autumn red).

Verdict: improved after 3 round(s). photo tall oval-pyramidal crown W/H~0.55-0.6 from ~0.12H; narrow cone of a few large masses -> ellipsoid, crownBase 0.12, width 0.62, 22 masses with leader; tile 117.2k->20.8k (single 15.3k->3.2k)
