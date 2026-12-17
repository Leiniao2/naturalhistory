# Handroanthus chrysotrichus (Golden trumpet tree), plant id `handroanthus_chrysotrichus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Emergent, size 1.1, tall 0.85, wide 1.1, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("handroanthus_chrysotrichus")

## 1 Identity
- Handroanthus chrysotrichus, golden trumpet tree (in flower).

## 3 Size
- 5-10 m; small umbrella crown yellow in flower.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/handroanthus_chrysotrichus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/handroanthus_chrysotrichus 01 (open-grown in bloom, side), 03 (crown from below), 04 (flowering twigs)

Photo: leafless bloom, irregular spreading crown W/H ~1.2 of sinuous visible branches, crown base ~0.35H. Model before: yellow umbrella W/H 0.91 from 0.42H. Changed shape umbrella->open clumped, width 0.9->1.15, crownBase 0.35->0.33, core 0.4, clumps 18, blob 0.26, limbs 6, slender 14. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 0.91->1.22, open clumped crown with branches showing; tile 24720->16862 (single 3312->3075)
