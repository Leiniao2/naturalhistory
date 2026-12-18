# Azolla, plant id `azolla`

## 1 Identity
Azolla (mosquito ferns; A. filiculoides, A. caroliniana), floating heterosporous ferns (Salviniales).
## 2 Age
Cretaceous (oldest Azolla megaspores Late Cretaceous) to present. Game Cretaceous-: fine.
## 3 Size
Plants 1-2.5 cm, triangular-pinnately branched, two-lobed overlapping leaves ~1 mm, forming mats on still water; green, red in sun and cold.
## 5 Body plan
Modelled: 2-3 mats per clump, each 4-5 plants with a main axis and two side branches of overlapping round leaflets.
## 7 Colour
Bright yellow-green to pinkish red (refs 01, 04, 06); the old mats were drawn too dark brown.
## 10 References
- w_ground2/refs_azolla/01 (pond covered with red Azolla, top), 03 (pond full of green Azolla, top), 04-06 Azolla filiculoides/caroliniana close-ups (Kew/Zell), 02 herbarium. Several photographers.
## 11 Data problems
The shared AddAzolla (also used by azolla_arctica) puts the leaflets at 0.003 x size, below CreatePlantGround's SinkBase line (0.005 x cell), so the leaflet rims are pulled down 0.04 x cell into spikes on ground tiles. Fixed for `azolla` here; azolla_arctica still uses the shared code.
## Model log (mi-g4, 2026-12-17)
r0: shared AddAzolla, tile 40800 (over budget), dark brown, spiky on the tile. r1 AddG4Azolla fewer larger branched plants: 43620 (too many). r2: 4-5 plants/mat, float height from the cell: tile 18820, no spikes. r3 colours bright green to pink-red: specimen 4254, tile 18820. Top view reads as the photos' mats. Unverified in-game.
