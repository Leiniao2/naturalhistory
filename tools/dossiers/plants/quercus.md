# Quercus (Oak), plant id `quercus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Round, size 1.05, tall 0.95, wide 1.2, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("quercus")

## 1 Identity
- Quercus (oak), Fagaceae; model follows open-grown Q. robur.

## 3 Size
- 20-40 m; open-grown crown broad, often wider than tall (W/H ~1); short stout trunk; leaves lobed.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/quercus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/quercus_b 02/03/04 (solitary Quercus robur on heath, winter, side)

Photo: open-grown oak, crown W/H ~1.35, crown base ~0.2H, short stout bole, broad rounded dome of wide-spreading limbs. Model before: W/H 1.14, ball cluster on a slim stem. Changed width 1.05->1.35, crownBase 0.25->0.2, fork 0.3->0.25, slender 14->12, limbs 7, clumps 17, blob 0.33, squash 0.75. Scores: proportions 2, silhouette 2 (broad low dome), anatomy 1 (limbs read, foliage as rounded masses), colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.14->1.39, crown base 0.16->0.09-0.2H, bole H:D 14->12; tile 16150->19407 (single 2354->2738)
