# Handroanthus impetiginosus (Pink trumpet tree), plant id `handroanthus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Emergent, size 1.2, tall 1.0, wide 1.05, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("handroanthus")

## 1 Identity
- Handroanthus impetiginosus, pink ipe (in flower).

## 3 Size
- 20-30 m; tall bole, rounded-umbrella crown leafless and pink in flower.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/handroanthus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/handroanthus_b 01 (pink ipe, Mato Grosso, open-grown side), 02 (branches), 04 (China, tree)

Photo: rounded dome W/H ~1.1, crown base ~0.2-0.25H, crown solid pink. Model before: small umbrella on a tall bare bole (crown 0.5H up, W/H 0.8). Changed fork 0.5->0.3, crownBase 0.5->0.25, width 0.8->1.05, shape umbrella->ellipsoid, slender 25->18, clumps 16, blob 0.35. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). crown base 0.5->0.25H, W/H 0.8->~1.1, umbrella->dome; tile 25976->23868 (single 3312->3418)
