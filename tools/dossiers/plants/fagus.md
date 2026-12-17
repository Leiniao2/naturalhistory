# Fagus (Beech), plant id `fagus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Dome, size 1.1, tall 1.1, wide 1.0, tint #E8FFC0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("fagus")

## 1 Identity
- Fagus (beech); model follows F. sylvatica.

## 3 Size
- 25-40 m; dense dome, smooth grey bark, crown to low on the trunk.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/fagus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/fagus_purpurea 02, 04 (open-grown copper beeches, side; same habit as green beech), 03 (autumn beech in forest). Photo: dense broad dome, W/H ~0.9-1.1, foliage nearly to the ground (~0.1H), short thick bole. Model before: lollipop dome on a bare trunk, crown 0.22H up. Tried shape 4 (column envelope): flat-topped/boxy, dropped. Final: fork 0.22, crownBase 0.02, width 0.95, clumps 22, blob 0.36, droop 0.1. Scores: proportions 2, silhouette 1 (lumpy masses, less skirt-like than photo), anatomy 1, colour 2. The blob-mass builder limits how fine the outline gets.

Verdict: improved after 4 round(s). open-grown beech photo: dense dome W/H~1.0, foliage to ~0.1H; lollipop crown base 0.22H -> fork 0.22, crownBase 0.02, 22 masses: W/H 1.13, crown 0.06-1.0H; tile 15.7k->22.3k (single 3.1k)
