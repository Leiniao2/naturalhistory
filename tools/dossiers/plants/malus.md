# Malus sylvestris (Apple blossom), plant id `malus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Round, size 0.8, tall 0.9, wide 1.1, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("malus")

## 1 Identity
- Malus sylvestris, European crab apple.

## 3 Size
- 7-10 m; low rounded spreading crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/malus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/malus 03 (fruiting branches), 04 (blossom); no whole-tree photo. Changed crownBase 0.22->0.2, width 1.1->1.15, clumps 18, blob 0.32. Scores: proportions 2 (from knowledge), silhouette 2, anatomy 1, colour 2.

Verdict: improved after 1 round(s). crab apple: low rounded dome W/H~1.1-1.2 on short stout trunk (refs are branch close-ups); width 1.15, 18 masses, crownBase 0.2; tile 28.2k->19.4k
