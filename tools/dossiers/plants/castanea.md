# Castanea (Chestnut), plant id `castanea`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Spreading, size 1.05, tall 1.05, wide 1.15, tint #D0E890.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("castanea")

## 1 Identity
- Castanea (chestnut).

## 3 Size
- 20-35 m; broad rounded crown, spirally furrowed bark.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/castanea (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/castanea_c 02 (Anatolian sweet chestnut, open-grown, side), 01 (coppice), 03 (fruit). (refs/castanea are frogs: wrong taxon fetch)

Photo: dense rounded broad dome W/H ~1.0-1.1, crown base ~0.15-0.2H, stout bole. Model before: W/H 1.03, crown from 0.3H, dark. Changed crownBase 0.25->0.18, fork 0.25, width 0.95->0.97, slender 15->12, limbs 6, clumps 16, blob 0.36, leafC (0.26,0.46,0.17). Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 3 round(s). crown base 0.30->0.18H, slender 15->12, clumps 12->16; tile 29421->27020 (single 4829->3792)
