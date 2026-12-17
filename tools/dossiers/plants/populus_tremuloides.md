# Populus tremuloides (Quaking aspen), plant id `populus_tremuloides`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Slender, size 0.9, tall 1.15, wide 0.8, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("populus_tremuloides")

## 1 Identity
- Populus tremuloides, quaking aspen (autumn gold in game data).

## 3 Size
- 15-25 m; slender pale trunk, narrow columnar crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/populus_tremuloides (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/populus_tremuloides 01 (grove looking up, autumn), 02 (burnt stand), 04 (bark). No open side photo (fetch rate-limited). Model: fork 0.4, crownBase 0.45, width 0.38, shape 4 column, clumps 22, blob 0.26, core 0.3, leader. Scores: proportions 2, silhouette 1-2, anatomy 2 (white bark), colour 2 (crown colour gold from data).

Verdict: improved after 2 round(s). aspen: slender white trunk, narrow crown in upper half W/H~0.35-0.4; sparse column with one big core lump -> 22 small masses, core 0.3; tile 3.2k->9.4k. Refs weak (looking-up grove shot, burnt stand)
