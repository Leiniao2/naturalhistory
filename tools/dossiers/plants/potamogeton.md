# Pondweed, plant id `potamogeton`

Game data: group Flowering plant, Cretaceous-present, under, form Pondweed, size 0.5, tint #90C060. Terrain Lakebed.
Builder: UWPondweed (PlantShapesUnder.cs), with UWPad.

## 1 Identity
- Potamogeton (Potamogetonaceae, Alismatales), ~100 spp.; drawn after floating-leaved kinds (P. natans) with submerged phyllodes (https://en.wikipedia.org/wiki/Potamogeton).
## 2 Age
- PBDB Potamogeton: Barremian (125.8 Ma) - Holocene. Game Cretaceous: correct.
## 3 Size
- Stems 0.5-2(-5) m; floating leaves elliptic 5-12 cm, leathery, on long petioles; submerged leaves narrow; flower spike 3-8 cm above water.
## 10 References
- refs3_potamogeton/01 (floating leaves, quarter), /02 (P. perfoliatus submerged), /03-05 (P. crispus).
## 11 Data problems
- None.
## Model log
- Before: shared limb-and-blob pondweed, tile 51200 tris (flat-shaded tubes).
- After (r2): slender stems with alternate lance submerged leaves, oval floating leaves on stalks at the surface, a greenish flower spike. Specimen 3214 -> 11770, tile 51200 -> 14538.
