# Acer rubrum (Red maple), plant id `acer_rubrum`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Oval, size 0.95, tall 1.0, wide 1.0, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("acer_rubrum")

## 1 Identity
- Acer rubrum, red maple.

## 3 Size
- 20-30 m; oval crown W/H ~0.6.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/acer_rubrum (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/acer_rubrum 04 (autumn crown), 03/02 (leaves, twigs); no good whole open-grown tree photo

Reference form (open-grown red maple): oval to rounded crown W/H ~0.7-0.8, crown base ~0.2H, red in autumn (data crown colour). Model before: ball of red on a bare bole, crown from 0.35H, all-vertex W/H 0.70. Changed crownBase 0.25->0.2, fork 0.38->0.3, width 0.6->0.72, slender 22->18, clumps 16, blob 0.36. Scores: proportions 2, silhouette 1 (refs weak), anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). crown base 0.35->0.30H, W/H 0.70->0.89, clumps 12->16; tile 125184->15243 (single 16222->2624)
