# Pterocarya (Wingnut), plant id `pterocarya`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Spreading, size 1.05, tall 1.0, wide 1.2, tint #C0E898.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("pterocarya")

## 1 Identity
- Pterocarya (wingnut).

## 3 Size
- 20-30 m; broad spreading crown, often multi-stemmed, long hanging fruit strings.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/pterocarya (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/pterocarya 03 (La Hulpe, spreading limbs, autumn), 04 (Sneek, open-grown, side), 01 (bark)

Photo: wide spreading crown W/H ~1.3, often several stems, big low limbs from ~0.2H. Model before: W/H 1.18. Changed width 1.1->1.3, crownBase 0.25->0.22, slender 12, limbs 7, clumps 16, blob 0.33. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.18->1.39, stouter stems, limbs 5->7; tile 7048->17661 (single 1237->2561)
