# Ulmus (Elm), plant id `ulmus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Oval, size 1.15, tall 1.15, wide 1.1, tint #C8E0A0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("ulmus")

## 1 Identity
- Ulmus (elm); model follows U. americana.

## 3 Size
- 25-35 m; tall vase of ascending limbs arching at the top.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/ulmus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/ulmus_c 01 (avenue of elms, trunks and lower crowns); refs/ulmus were herbarium sheets. Form from general knowledge plus that photo: forked bole, broad vase, W/H ~1.0-1.2, crown from ~0.35H. Changed crownBase 0.45->0.38, width 1.0->1.25, clumps 22, blob 0.3, droop 0.15. Scores: proportions 2 (partly unverified), silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). elm: vase W/H~1.0-1.2 from ~0.35H (ref: avenue of elm trunks only); narrow vase W/H 0.79 crown 0.39H -> width 1.25, crownBase 0.38, 22 masses, slight droop; measured W/H ~1.0
