# Kigelia africana (Sausage tree), plant id `kigelia`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 1.05, tall 1.0, wide 1.15, tint #B8D890.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("kigelia")

## 1 Identity
- Kigelia africana, sausage tree.

## 3 Size
- 10-20 m; broad rounded crown, hanging sausage fruits.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/kigelia (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/kigelia_b 02 (Serengeti sausage tree, side), 01 (Funchal fruit), 03 (fruit)

Photo: short stout bole, very broad rounded crown W/H ~1.5, crown base ~0.3H, long sausage fruits hanging on cords. Model before: W/H 1.12, slim bole, dark. Changed width 1->1.45, slender 16->10, crownBase 0.25->0.3, squash 0.65, limbs 7, clumps 18, blob 0.32, leafC (0.22,0.42,0.16). Scores: proportions 2, silhouette 2, anatomy 1 (fruit are data beads, not long hanging sausages), colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.12->1.50, slender 16->10, clumps 12->18; tile 26979->26225 (single 4489->4019)
