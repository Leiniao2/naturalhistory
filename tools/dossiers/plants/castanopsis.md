# Castanopsis (Chinquapin), plant id `castanopsis`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Dome, size 1.1, tall 1.0, wide 1.05, tint #9CC880.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("castanopsis")

## 1 Identity
- Castanopsis, evergreen Fagaceae of East Asia.

## 3 Size
- 20-30 m; broad dense evergreen dome.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/castanopsis (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/castanopsis_b 01-04 (Shinmeisha great Castanopsis sieboldii, side)

Photo: huge billowing dense dome W/H ~1.2, crown from ~0.2H, massive short bole, yellow-green in bloom. Model before: W/H 1.01, slim bole, dark green. Changed width 0.9->1.2, slender 18->12, fork 0.25, limbs 7, clumps 17, blob 0.36, squash 0.75, leafC (0.26,0.44,0.16). Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.01->1.23, bole slender 18->12, clumps 12->17; tile 34382->27317 (single 4401->3818)
