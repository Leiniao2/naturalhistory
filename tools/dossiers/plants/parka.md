# Parka, plant id `parka`

Game data: group Green alga, Silurian-Devonian, under, form SeaLettuce, size 0.9, tint #6A8A40. Terrain Lakebed.
Builder: UWParka (PlantShapesUnder.cs).

## 1 Identity
- Parka decipiens Fleming 1831: a thalloid streptophyte (charophyte-grade) alga compared with Coleochaete (Niklas 1976, Am. J. Bot.; Hemsley 1990; https://en.wikipedia.org/wiki/Parka_decipiens). 'Green alga' holds in the broad sense (streptophyte green alga, not chlorophyte).
## 2 Age
- PBDB Parka: Pridoli (422.7 Ma) - Lochkovian (413 Ma). Game Sil-Dev: correct.
## 3 Size
- Thallus discoid to ellipsoid, 0.5-7 cm; sporangial 'packets' ~1 mm, crowded over the surface, smaller toward the margin; one cell layer with a cuticle.
## 5/7 Look
- Known: flat disc, packet mosaic, cuticle. Inferred: green colour (fossils are carbonised films), life on pool beds.
## 10 References
- Commons fetch rate-limited; Wikipedia figure of the Old Red Sandstone specimen (top view, packet mosaic).
## 11 Data problems
- None. (Description's Coleochaete comparison correct.)
## Model log
- Before: SeaLettuce form gave green balls on the bed; tile 5500.
- After (r1): lobed flat discs, gently domed, surface studded with hex-packed spore packets (close-up), plain discs on the map. Specimen 654 -> 26766, tile 5500 -> 7348.
- Budget check (batch 4): close-up meshes are encyclopedia-only (limit ~40k for 3 specimens); specimen 26766 tris - within limit, unchanged.
