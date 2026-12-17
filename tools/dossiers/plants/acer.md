# Acer (Maple), plant id `acer`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Round, size 1.0, tall 1.0, wide 1.0, tint #F8E8A8.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("acer")

## 1 Identity
- Acer (maple), Sapindaceae; model follows A. platanoides/pseudoplatanus.

## 3 Size
- 20-30 m; rounded crown W/H ~0.8.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/acer (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/acer 03 (Sycamore Gap Acer pseudoplatanus, side), refs/acer_b 04 (leaf)

Photo: dense rounded dome, W/H ~1.0, crown base ~0.2H, stout bole. Model before: W/H 0.95, crown from 0.3H, slim stem (slender 20). Changed crownBase 0.25->0.2, fork 0.35->0.3, width 0.85->1.0, slender 20->16, limbs 6, clumps 16, blob 0.36. Scores: proportions 2, silhouette 2, anatomy 1 (blob foliage), colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 0.95->1.05, crown base 0.30->0.2H, slender 20->16, clumps 16; tile 33569->26336 (single 5234->3792)
