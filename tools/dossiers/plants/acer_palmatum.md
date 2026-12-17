# Acer palmatum (Japanese maple), plant id `acer_palmatum`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Layered, size 0.85, tall 0.9, wide 1.15, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("acer_palmatum")

## 1 Identity
- Acer palmatum, Japanese maple (red crown in game data).

## 3 Size
- 6-10 m; low, broad, layered, often multi-stemmed, wider than tall.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/acer_palmatum (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/acer_palmatum_c 01 (Seattle garden, side), 03 (Ninfa, close side), 04 (bonsai). Photo: wide layered mound W/H ~1.5, crown nearly to ground, several stems. Changed shape 3->0, crownBase 0.15->0.05, width 1.2->1.5, clumps 24, blob 0.26, squash 0.7, droop 0.2. Scores: proportions 2, silhouette 2, anatomy 1 (no visible layering), colour 2 (crown colour red from data).

Verdict: improved after 3 round(s). photo garden Japanese maple: low wide mound W/H~1.5, foliage to near ground, multi-stem; thin umbrella (crown 0.15H up) -> ellipsoid mound crownBase 0.05, width 1.5, 24 masses, droop 0.2; tile 15.2k->14.1k
