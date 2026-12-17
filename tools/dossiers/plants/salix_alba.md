# Salix alba (White willow), plant id `salix_alba`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Slender, size 1.0, tall 1.0, wide 1.15, tint #D8F0C0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("salix_alba")

## 1 Identity
- Salix alba, white willow.

## 3 Size
- 20-30 m; broad irregular crown of silvery leaves, slightly drooping.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/salix_alba (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/salix_alba_e 02/03 (old white willow, Haabersti Tallinn: massive trunk, hanging branchlets), 01 (willow catkins, other species)

Photo: massive short trunk, broad rounded crown W/H ~1.0+, crown base ~0.25H, branchlets hanging, silvery-grey foliage. Model before: dark ball W/H 0.95. Changed slender 16->12, width 0.8->0.9, droop 0.2->0.3, lean 0.04, clumps 16, blob 0.32, leafC silvery (0.58,0.64,0.50). Scores: proportions 2, silhouette 1 (no long hanging branchlets), anatomy 1, colour 2, refinement 1. Refs weak (no full side view).

Verdict: improved after 3 round(s). W/H 0.95->1.13, silvery leaf, droop 0.3; tile 3267->13251 (single 819->2364)
