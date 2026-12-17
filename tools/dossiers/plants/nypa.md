# Nypa fruticans (Nipa palm), plant id `nypa`

Game data: group Palm, Cretaceous-extant, layer canopy, form Palm, size 0.75, tall 0.7, wide 1.15, tint #D8F0A0.
Builder: AddPalmTree (PlantShapesSpecies.cs), PalmSpecFor("nypa")

## 1 Identity
- Nypa fruticans, nipa palm.

## 3 Size
- Stemless; erect pinnate fronds up to 9 m from a creeping rhizome in mangrove mud.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/nypa (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.
