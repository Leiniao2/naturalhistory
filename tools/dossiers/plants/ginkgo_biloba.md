# Ginkgo biloba (Ginkgo), plant id `ginkgo_biloba`

Game data: group Ginkgophyte, Paleogene-extant, layer canopy, form Ginkgo, size 1.0, tall 1.0, wide 1.0, tint #F0F8A0.
Builder: AddGinkgoTree (PlantShapesSpecies.cs), GinkgoSpecFor("ginkgo_biloba")

## 1 Identity
- Ginkgo biloba (golden autumn crown in game data).

## 3 Size
- 20-35 m; conical when young, broad irregular when old; fan leaves in clusters on spur shoots.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/ginkgo_biloba (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/ginkgo_biloba_c 02/03 (Green-Wood Cemetery ginkgo, autumn, side), 04 (Humenne manor park old ginkgo)

Photo: irregular conical crown W/H ~0.55, foliage from ~0.1H, dense clumps of fans along all branches, gold in autumn. Model before: bare skeleton with a few small fans (sparse from the side). Changed limbs 9->11, spurs 5->8, perSpur 5->8, leaf 0.065->0.1, crownAt 0.22->0.12, width 0.55, rise 0.6. Top view now dense; side view still slatted because every fan lies flat (horizontal) and is edge-on to a side camera. Scores: proportions 2, silhouette 1 (side see-through), anatomy 1, colour 2, refinement 1. Needs builder change: AddGinkgoTree should tilt/vary fan orientation (or add a clustered foliage mass per spur) so the side view fills.

Verdict: needs-work after 3 round(s). denser spurs (5x5 -> 8x8 per limb), leaf 0.065->0.1, crownAt 0.22->0.12; side view still sparse (flat fans) -> builder; tile 6880->24476 (single 1373->3566)
