# Laburnum anagyroides (Golden chain tree), plant id `laburnum`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.75, tall 1.1, wide 0.85, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("laburnum")

## 1 Identity
- Laburnum anagyroides, golden chain.

## 3 Size
- 5-8 m; small vase-ovoid tree with hanging yellow racemes.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/laburnum (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/laburnum 02, 01 (raceme close-ups), 03 (pods); no whole-tree photo. Changed crownBase 0.3->0.28, width 0.65->0.8, clumps 18, blob 0.28, droop 0.4. Scores: proportions 2 (from knowledge), silhouette 1-2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). small tree, crown from ~0.3H W/H~0.8 with hanging chains (refs only raceme close-ups); width 0.65->0.8, 18 drooping masses; tile 22.6k->17.4k
