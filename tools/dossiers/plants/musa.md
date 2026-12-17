# Musa (Banana), plant id `musa`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Palm, size 0.8, tall 0.75, wide 1.1, tint #C8F0A0.
Builder: AddPalmTree (PlantShapesSpecies.cs), PalmSpecFor("musa")

## 1 Identity
- Musa (banana).

## 3 Size
- 3-6 m pseudostem of leaf sheaths; huge paddle leaves torn into strips; hanging bunch.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/musa (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.
