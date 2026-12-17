# Cornus florida (Flowering dogwood), plant id `cornus_florida`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Layered, size 0.75, tall 0.8, wide 1.2, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("cornus_florida")

## 1 Identity
- Cornus florida, flowering dogwood.

## 3 Size
- 5-10 m; low, broad, horizontally layered crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/cornus_florida (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/cornus_florida 02 (memorial tree, side), 04 (cultivar), 03 (bract close-up). Photo: low-branched small tree, flat horizontal layers, W/H ~1.1-1.2, white bracts. Shape 3 + squash 0.45 already gave the layered look; changed crownBase 0.15->0.12, width 1.1->1.15, clumps 18. Scores: proportions 2, silhouette 2, anatomy 2 (layers), colour 2.

Verdict: improved after 2 round(s). photos: small tree with horizontal layered branches, W/H~1.2, crown from low; kept layered umbrella, crownBase 0.15->0.12, width 1.15, 18 masses; tile 43.9k->19.5k
