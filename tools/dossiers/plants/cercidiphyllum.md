# Cercidiphyllum (Katsura), plant id `cercidiphyllum`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Oval, size 0.95, tall 1.0, wide 1.1, tint #F0E8B0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("cercidiphyllum")

## 1 Identity
- Cercidiphyllum (katsura).

## 3 Size
- 20-30 m; pyramidal, often multi-stemmed.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/cercidiphyllum (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: none usable (fetch rate-limited); form from general knowledge: multi-stemmed, pyramidal when young, broad dome when old, W/H ~0.9-1.1. Changed shape 1->0, fork 0.25->0.2, crownBase 0.2->0.15, width 0.8->0.95, clumps 20, blob 0.3. Scores: proportions 2 (unverified), silhouette 2, anatomy 1, colour 2 (data crown = autumn gold).

Verdict: improved after 2 round(s). katsura: often 2+ stems, broad dome W/H~1 from ~0.15H (no tree photo fetched); narrow cone W/H 0.63 crown 0.34H -> ellipsoid, width 0.95, crownBase 0.15, 20 masses: W/H 0.96
