# Laurus (Laurel), plant id `laurus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.95, tall 1.15, wide 0.85, tint #C0E0A0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("laurus")

## 1 Identity
- Laurus (bay laurel).

## 3 Size
- 10-18 m; dense, bushy, often multi-stemmed columnar-ovoid evergreen.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/laurus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/laurus 03 (open-grown tree, side), 04 (shrubby form), 01 (trunk). Photo: dense oval crown W/H ~0.65, crown from ~0.12H, short bole. Changed shape 4 -> 0, stems 3 -> 2, width 0.55 -> 0.66, clumps 18, blob 0.34, crownBase 0.1. Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). photo dense oval crown W/H~0.65 from ~0.12H; column of loose masses -> 2 stems, 18 masses, crownBase 0.1, W/H 0.72; tile 43.1k->28.0k (single 7.5k->4.1k)
