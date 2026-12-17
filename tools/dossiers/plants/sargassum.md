# Sargassum, plant id `sargassum`

Game data: group Brown alga, Paleogene-present, under, form Kelp, size 0.6, tint #C8A858. Terrain Seabed.
Builder: UWSargassum (PlantShapesUnder.cs), instead of the shared AddWeed(Sargassum) in AddKelp.

## 1 Identity
- Sargassum (Sargassaceae, Fucales, Phaeophyceae): brown alga genus (~350 spp.), mostly attached; S. natans/fluitans holopelagic (https://en.wikipedia.org/wiki/Sargassum).
## 2 Age
- PBDB has no Sargassum records. Fucalean fossils are rare; Sargassum-like thalli reported from the Miocene; molecular clocks place Sargassaceae diversification in the Paleogene-Neogene. Game Paleogene: plausible, not clear-cut either way; kept (flagged as uncertain).
## 3 Size
- Attached plants typically 0.3-1 m (S. muticum to several m); leaves ('blades') 1-10 cm, lanceolate, toothed, with midrib; bladders 2-5 mm, spherical, stalked (Wikipedia; AlgaeBase).
## 5 Body plan
- Disc holdfast, short stipe, long main axes with alternate laterals; leaves and stalked berry-like bladders along them (refs3_sargassum/02,03,05).
## 6/7 Colour
- Golden to olive brown, bladders paler amber. Known.
## 10 References
- refs3_sargassum/03 (close-up of axis with leaves and bladders, side), /02 (herbarium/drawing S. muticum), /04 (on sand, top), /05 (floating, side), /06 (aquarium). Front = side.
## 11 Data problems
- Age uncertain (see 2), no change.
## Model log
- Before: shared branched weed, tile 103124 tris (far over budget).
- After (r4): disc holdfast, 2-3 wiry axes, alternate laterals each with lance toothed leaves and round bladders; close-up 8-10 laterals, map 3-4. Specimen 11306 -> 55014 (close-up only), tile 103124 -> 20608.
- Trim (batch 4, coordinator; close-up meshes confirmed encyclopedia-only: CreateSpecimen/UWCloseUp, limit ~40k for the 3-specimen build): close-up laterals 8-10 -> 7-9, leaves per lateral 5 -> 4; silhouette unchanged. Specimen 55014 -> 39302, tile 20608 unchanged.
