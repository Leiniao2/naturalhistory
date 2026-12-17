# Nori, plant id `porphyra`

Game data: group Red alga, Neogene-present, layer under, form SeaLettuce, size 0.9, tint #6A2A4A, terrains Seabed.
Builder: UWNori (Assets/Scripts/World/PlantShapesUnder.cs, case "porphyra" in UnderWaterSpecies).

## 1 Identity
- Porphyra (Bangiaceae, Bangiales, Bangiophyceae, Rhodophyta) - red alga; many former Porphyra spp. now in Pyropia (Sutherland et al. 2011, J. Phycol. 47:1131). Group 'Red alga' correct. https://en.wikipedia.org/wiki/Porphyra
## 2 Age
- Bangiophyte red algae go back to Bangiomorpha (~1.05 Ga), but no fossil record for the genus; game Neogene-present kept (no clear error).
## 3 Size
- Blades 10-30 cm (up to ~1 m in some spp.), monostromatic (one cell thick), attached by a small disc; P. umbilicalis blade attached near its centre (Wikipedia; AlgaeBase).
## 4 Life stages
- Leafy gametophyte modelled; the microscopic shell-boring conchocelis phase (Drew-Baker 1949) is not shown.
## 5 Body plan
- A few thin, broad, lance-shaped to rounded sheets, very ruffled at the margins; out of water they slump in limp satiny folds over the rock (photos 206110207, 10576256).
## 6/7 Surface and colour
- Dark purple-brown to olive-black and glossy when exposed; rosy-purple and translucent at thin edges in water. Known.
## 8/9 Posture, ecology
- Upper to mid intertidal rocks, cool seas; farmed for nori.
## 10 References
- https://en.wikipedia.org/wiki/Porphyra ; https://www.algaebase.org (Porphyra umbilicalis).
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 206110207 (cc-by), 212244054 (cc-by), 10576256 (cc-by-sa), 88815304 (cc-by-nc), 65890107 (cc-by-nc), 198887623 (cc-by). Saved in $S/refs7j/porphyra with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- None found.
## Model log
- Before: shared SeaLettuce AddSheets branch, upright ruffled sheets, tile 36k. After (r3): own UWNori - few broad (W 0.3-0.42 L) satiny sheets slumped low over the rock, gentle ruffle, dark purple-olive. Scores: proportions 2, silhouette 2, anatomy 2, colour 2, refinement 1 (sheets a bit plain). Specimen/tile tris 2994/36460 -> 8754/4220. Verdict: improved. Unverified in-game (preview harness only).
