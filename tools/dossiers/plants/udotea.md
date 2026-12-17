# Mermaid's fan, plant id `udotea`

Game data: group Green alga, Neogene-present, layer under, form Fan, size 0.7, tint #A8C880, terrains Seabed.
Builder: UWUdotea (UWGrid fan) (Assets/Scripts/World/PlantShapesUnder.cs, case "udotea" in UnderWaterSpecies).

## 1 Identity
- Udotea (Udoteaceae, Bryopsidales, Chlorophyta) - calcified siphonous green alga. Group correct. https://en.wikipedia.org/wiki/Udotea
## 2 Age
- Game Neogene-present; no clear error.
## 3 Size
- Blades 5-15 cm across on a 1-3 cm stalk from a bulbous holdfast (AlgaeBase; U. flabellum).
## 4 Life stages
- Modelled: the mature erect thallus (the form seen on shores and in photos).
## 5 Body plan
- Stiff flat fan (flabellate) blade, often wider than tall, lobed or split at the rim, with concentric growth zones (photos 186032963, 250456240, 201773237).
## 6/7 Surface and colour
- Grey-green to olive green. Known.
## 8/9 Posture, ecology
- Sand and seagrass beds, warm seas; terpenoid grazing defences.
## 10 References
- https://en.wikipedia.org/wiki/Udotea
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 186032963 (cc-by-nc), 278823944 (cc-by-nc), 250456240 (cc-by-nc), 121949937 (cc-by-nc), 201773237 (cc-by-nc), 32082777 (cc-by-nc). Saved in $S/refs7j/udotea with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- looks.json had tall 1.25 / wide 0.85, squeezing the fan into a narrow leaf; fixed to 1.0 / 1.0.
## Model log
- Before: Fan form. After: UWUdotea - stalked flat fan, spread 1.25-1.55 rad (wider than tall), split rim, concentric growth zones; looks.json tall 1.25/wide 0.85 -> 1/1. Fans still a bit small vs photo proportions of stalk. Specimen/tile tris 2310/28544 -> 4854/3196. Verdict: improved. Unverified in-game (preview harness only).
