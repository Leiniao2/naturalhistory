# Pseudotsuga (Douglas fir), plant id `pseudotsuga`

Game data: group Conifer, Paleogene-extant, layer canopy, form Conifer / shape Spruce, size 1.2, tall 1.15, wide 1.0, tint #90B888.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("pseudotsuga")

## 1 Identity
- Pseudotsuga (Douglas fir); model follows P. menziesii.

## 2 Age
- Paleogene-extant (Oligocene fossils). Game Paleogene: OK.

## 3 Size
- 60-90 m (record 120 m); trunk to 2+ m; forest trees clear to ~0.4 H; crown a narrow cone ~0.3 H wide.

## 5 Body plan and proportions
- Straight bole, thick furrowed brown bark, slightly drooping branches, pendent cones with 3-pronged bracts.

## 10 References
- refs/pseudotsuga (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/pseudotsuga (cones and shoots only); whole-tree fetch failed. Not compared against a whole-tree photo; left unchanged.

Verdict: needs-work after 0 round(s). no change: whole-tree photo fetch returned nothing (rate-limited); current conifer cone W/H 0.30, crown from 0.4H looks plausible for a forest-grown Douglas fir but is unverified

## Model log (mi-g4, 2026-12-17)
Fetched again ("Pseudotsuga menziesii tree", "Douglas fir tree", "Pseudotsuga menziesii"): only cones, shoots, bark and forest floor, no whole-tree photo. No change.
