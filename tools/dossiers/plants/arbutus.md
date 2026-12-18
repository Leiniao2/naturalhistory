# Arbutus unedo (Strawberry tree), plant id `arbutus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.85, tall 0.95, wide 1.1, tint #98C078.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("arbutus")

## 1 Identity
- Arbutus unedo, strawberry tree.

## 3 Size
- 5-10 m; irregular rounded, red peeling bark.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/arbutus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/arbutus_f 01 (fruit), 02 (juvenile specimen), 04 (bark); no whole-tree photo fetched

Reference form (strawberry tree, from description): dense rounded small tree/shrub W/H ~1.0, low crown, often 2+ stems, red-brown peeling bark, red fruit. Model before: W/H 0.99. Changed slender 10, fork 0.2, crownBase 0.2->0.15, width 0.9->1.0, clumps 16, blob 0.34. Not verified against a side photo.

Verdict: needs-work after 2 round(s). W/H 0.99->1.05, stouter stems, clumps 12->16; needs photo check; tile 27792->19508 (single 4745->3822)

## Model log (mi-g4, 2026-12-17)
Fetched again ("Arbutus unedo tree"): branches, fruit, red fibrous bark (bark colour matches), no whole-tree photo. No change.
