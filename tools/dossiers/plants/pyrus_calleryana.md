# Pyrus calleryana (Callery pear), plant id `pyrus_calleryana`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Oval, size 0.85, tall 1.05, wide 0.9, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("pyrus_calleryana")

## 1 Identity
- Pyrus calleryana, Callery pear.

## 3 Size
- 10-15 m; oval-pyramidal.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/pyrus_calleryana (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/pyrus_calleryana_c 02 (Bradford pear thicket in bloom), 01 (flowers), 04 (bonsai)

Reference form (Bradford/Callery pear): dense upright oval-teardrop W/H ~0.6-0.7, crown from ~0.15-0.2H, white in spring (data crown colour). Model before: narrow cone W/H 0.51. Changed shape cone->ellipsoid, width 0.55->0.65, crownBase 0.2->0.18, fork 0.22, slender 18, clumps 16, blob 0.36. Scores: proportions 2, silhouette 2, anatomy 1, colour 1 (white crown renders flat grey), refinement 1. No clean single-tree side photo.

Verdict: improved after 2 round(s). W/H 0.51->0.69, cone->oval, clumps 12->16; tile 132120->17659 (single 17182->3255)
