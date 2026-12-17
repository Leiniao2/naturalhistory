# Picea (Spruce), plant id `picea`

Game data: group Conifer, Neogene-extant, layer canopy, form Conifer / shape Spruce, size 1.05, tall 1.0, wide 0.9, tint #A8C8B0.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("picea")

## 1 Identity
- Picea (spruce); model follows P. abies, Norway spruce, Pinaceae.

## 2 Age
- Genus Paleogene-extant (fossils from the Cretaceous/Paleogene); game Neogene-extant: acceptable, earliest Picea fossils are Paleogene - flagged, not changed.

## 3 Size
- P. abies 35-55 m, DBH to 1.5 m; crown a narrow cone ~0.3 H wide (Wikipedia).

## 5 Body plan and proportions
- Single leader, whorled level branches with hanging branchlets (comb habit), dense dark needles; spire top; crown to near the ground in the open.

## 10 References
- refs/picea (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).
