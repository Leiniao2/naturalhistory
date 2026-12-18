# Elaeocarpus (Blue quandong), plant id `elaeocarpus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Bushy, size 1.1, tall 1.25, wide 0.85, tint #A8D088.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("elaeocarpus")

## 1 Identity
- Elaeocarpus (blueberry ash / rudraksha).

## 3 Size
- 15-30 m; tall narrow evergreen, some buttressing.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/elaeocarpus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/elaeocarpus (leaves, fruit); whole-tree fetch failed. Not compared against a whole-tree photo; left unchanged.

Verdict: needs-work after 0 round(s). no change: whole-tree photo fetch returned nothing; current tall column W/H ~0.69 with buttresses is plausible for E. angustifolius but unverified

## Model log (mi-g4, 2026-12-17)
Whole-tree photo now fetched: w_ground4/refs/elaeocarpus/06 (tall pale buttressed bole, crown from ~0.45H), 01 (forest stand). LeafSpec crownBase 0.3->0.42, width 0.55->0.7, bark paler (0.45->0.56 grey). Stand tile 26489->26471. Unverified in-game.
