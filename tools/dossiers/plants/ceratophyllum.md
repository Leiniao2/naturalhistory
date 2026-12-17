# Rigid hornwort, plant id `ceratophyllum`

Game data: group Flowering plant, Cretaceous-present, under, form Whorl, size 1.0, tint #4A8A3A. Terrain Lakebed.
Builder: UWHornwort (PlantShapesUnder.cs).

## 1 Identity
- Ceratophyllum demersum (Ceratophyllaceae, Ceratophyllales): rootless submerged flowering plant (https://en.wikipedia.org/wiki/Ceratophyllum_demersum).
## 2 Age
- PBDB Ceratophyllum: Albian (113 Ma) - Pleistocene. Game Cretaceous: correct.
## 3 Size
- Stems 1-3 m; whorls of 8-12 leaves, 1-4 cm, forked 1-2 times, toothed; whorls crowded at tips ('fox tail').
## 10 References
- Commons fetch rate-limited; Wikipedia and Flora of North America. Photos missing on the sheet.
## 11 Data problems
- None.
## Model log
- Before: shared whorls of simple blades, tile 62720.
- After (r2): rootless stems, whorls crowding toward the tips; close-up leaves fork twice into fine segments, map leaves single stiff needles. Specimen 8694 -> 31734, tile 62720 -> 22360.
- Budget check (batch 4): close-up meshes are encyclopedia-only (limit ~40k for 3 specimens); specimen 31734 tris - within limit, unchanged.
