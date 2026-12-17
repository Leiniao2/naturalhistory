# Abies (Fir), plant id `abies`

Game data: group Conifer, Neogene-extant, layer canopy, form Conifer / shape Fir, size 1.1, tall 1.05, wide 0.9, tint #98C0A8.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("abies")

## 1 Identity
- Abies (fir); model follows A. alba, silver fir.

## 2 Age
- Paleogene-extant; game Neogene: earliest Abies fossils Eocene - flagged.

## 3 Size
- 40-50 m, crown a cone ~0.3 H wide, old trees with a flattened 'stork's nest' top.

## 5 Body plan and proportions
- Level branches in regular tiers, upright cones, smooth grey bark, dark needles silvery beneath.

## 10 References
- refs/abies (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/abies_e 03 (open-grown fir, side), 01/02 (cones on shoot)

Photo: dense broad cone W/H ~0.5, dark foliage to the ground, single leader, level tiers. Model before: narrow sparse spire W/H 0.39. Changed width 0.32->0.46, density 1->2, tiers 13->16, crownAt 0.1->0.04. Scores: proportions 2, silhouette 2, anatomy 2 (conifer tiers kept), colour 2, refinement 1.

Verdict: improved after 3 round(s). W/H 0.39->0.56, density 1->2, tiers 13->16; tile 5589->24019 (single 953->3403)
