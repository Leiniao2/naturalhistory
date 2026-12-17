# Cinnamomum (Camphor tree), plant id `cinnamomum`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Dome, size 1.0, tall 0.95, wide 1.15, tint #A8D898.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("cinnamomum")

## 1 Identity
- Cinnamomum (camphor/cinnamon); model follows C. camphora.

## 3 Size
- 20-30 m; broad dense evergreen dome.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/cinnamomum (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/cinnamomum 01 (Vergelegen, old open-grown camphor, side), 02 (Golden Valley, young tree), 04 (Italy, old tree)

Photo: vast low dome, W/H ~1.3, crown base ~0.15-0.2H, massive short bole, bright yellow-green dense foliage. Model before: W/H 1.13, crown 0.27H up, dark green (0.18,0.36,0.14), slim stem. Changed width 1->1.3, crownBase 0.2->0.18, fork 0.3->0.25, slender 16->12, limbs 7, clumps 17, blob 0.35, squash 0.75, leafC -> (0.34,0.54,0.20). Scores: proportions 2, silhouette 2, anatomy 1 (blob foliage), colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.13->1.35, crown base 0.27->0.18H, bright camphor green, slender 16->12; tile 45334->29163 (single 6161->4038)
