# Fraxinus (Ash), plant id `fraxinus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Oval, size 1.1, tall 1.2, wide 0.95, tint #D0EEA8.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("fraxinus")

## 1 Identity
- Fraxinus (ash).

## 3 Size
- 20-35 m; open oval crown, pinnate leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/fraxinus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/fraxinus_c 02 (old weeping ash, side), 01/03 (black buds). Form mostly from general knowledge: open oval dome W/H ~0.8, crown from ~0.3H. Changed fork 0.4->0.35, crownBase 0.35->0.3, width 0.65->0.8, clumps 20, blob 0.3, core 0.6->0.8. Scores: proportions 2 (partly unverified), silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). ash: open oval-dome W/H~0.8 from ~0.3H (refs weak: buds, weeping ash); narrow core W/H~0.6 -> width 0.8, crownBase 0.3, 20 masses: W/H 0.81; tile 120.2k->20.3k (single 16.1k->2.8k)
