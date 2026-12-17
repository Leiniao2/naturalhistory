# Pinus (Pine), plant id `pinus`

Game data: group Conifer, Cretaceous-extant, layer canopy, form Conifer / shape Pine, size 1.0, tall 1.0, wide 1.0, tint #C0D8B0.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("pinus")

## 1 Identity
- Pinus (pine); model follows P. sylvestris, Scots pine.

## 2 Age
- Early Cretaceous-extant (Pinus mundayi, ~130 Ma). Game Cretaceous: OK.

## 3 Size
- 25-35 m; mature crown flat-topped or rounded, on a long bare bole, ~0.4 H wide; upper bark orange.

## 5 Body plan and proportions
- Branches ascending, needles in tufts at branch ends (pads), irregular open crown with gaps; often leaning.

## 10 References
- refs/pinus (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/pinus_b 02 (open-grown pines on heath, side), 04 (heath), 01 (roots). Photo: broad irregular open crown W/H ~0.8, crown from ~0.4H, stout reddish trunk. Changed slender 30->20, crownAt 0.62->0.4, width 0.45->0.55, tiers 6->8, whorl 3->4, density 0.8->1.0. Forest-grown pines keep a higher crown; this is a compromise. Scores: proportions 2, silhouette 2, anatomy 1 (tufts slightly spiky), colour 2. Tile near the 30k cap.

Verdict: improved after 3 round(s). open-grown Scots pine photo: irregular open crown from ~0.4H, W/H~0.8; stick with tiny top tuft (crown 0.72H, W/H 0.58) -> crownAt 0.4, width 0.55, 8 tiers, stouter trunk (slender 20): crown 0.50-1.0H, W/H 0.82; tile 7.7k->29.0k
