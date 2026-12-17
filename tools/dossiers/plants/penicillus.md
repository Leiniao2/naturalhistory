# Merman's shaving brush, plant id `penicillus`

Game data: group Green alga, Neogene-present, layer under, form Tuft, size 0.7, tint #98B870, terrains Seabed.
Builder: UWPenicillus (UWLathe head + filament tips) (Assets/Scripts/World/PlantShapesUnder.cs, case "penicillus" in UnderWaterSpecies).

## 1 Identity
- Penicillus (Udoteaceae, Bryopsidales, Chlorophyta) - calcified siphonous green alga. Group correct. https://en.wikipedia.org/wiki/Penicillus
## 2 Age
- PBDB: Penicillus Tortonian (11.6 Ma)-Holocene, matches game Neogene.
## 3 Size
- Total 5-15 cm; stalk 2-5 cm; head (capitulum) 2-4 cm (P. capitatus) (AlgaeBase; Wikipedia).
## 4 Life stages
- Modelled: the mature erect thallus (the form seen on shores and in photos).
## 5 Body plan
- Single calcified stalk from a bulbous rhizoid mass in sand, topped by a dense rounded brush of free filaments (photos 29391675, 35035454, 93394121, 90118402).
## 6/7 Surface and colour
- Bright to olive/grey green; stalk paler and chalky. Known.
## 8/9 Posture, ecology
- Sandy lagoons and seagrass beds, Caribbean; lime-mud producer.
## 10 References
- https://en.wikipedia.org/wiki/Penicillus
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 29391675 (cc-by-nc), 35035454 (cc-by-nc), 93394121 (cc-by-nc), 25458051 (cc-by-nc), 29391678 (cc-by-nc), 90118402 (cc-by-nc). Saved in $S/refs7j/penicillus with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- looks.json had pose Upswept (pinches the top inward 30%) and tall 1.2 / wide 0.8, which turned the round brush into a tall egg; fixed to pose '' tall 1.0 wide 1.0 (the shape draws its own proportions).
## Model log
- Before: shaving-brush form, tile 48k. After: UWPenicillus - pale chalky stalk from a rhizoid bulb, flattened rounded brush head with free filament tips, bright green; looks.json Upswept/tall 1.2 removed (it squeezed the head into an egg). Specimen/tile tris 4490/47820 -> 10890/5948. Verdict: improved. Unverified in-game (preview harness only).
