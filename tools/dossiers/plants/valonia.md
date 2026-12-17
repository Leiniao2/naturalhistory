# Bubble alga, plant id `valonia`

Game data: group Green alga, Paleogene-present, layer under, form Bubble, size 1.0, tint #3A8A60, terrains Seabed.
Builder: UWValonia (UWLathe) (Assets/Scripts/World/PlantShapesUnder.cs, case "valonia" in UnderWaterSpecies).

## 1 Identity
- Valonia ventricosa (Valoniaceae, Cladophorales, Ulvophyceae, Chlorophyta) - green alga; single multinucleate cell. Group correct. https://en.wikipedia.org/wiki/Valonia_ventricosa
## 2 Age
- No fossil record; game Paleogene kept.
## 3 Size
- Bubbles 1-4 cm, rarely >5 cm (Wikipedia).
## 4 Life stages
- Modelled: the mature erect thallus (the form seen on shores and in photos).
## 5 Body plan
- Glossy round to slightly ovoid bubbles, single or a few clustered, held by small rhizoids (photos 120303952, 67764933, 83749475).
## 6/7 Surface and colour
- Dark bottle-green to olive, with a mirror-like silvery-blue sheen. Known.
## 8/9 Posture, ecology
- Tropical/subtropical reefs and rubble; aquarium pest.
## 10 References
- https://en.wikipedia.org/wiki/Valonia_ventricosa
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 120303952 (cc-by-nc), 38099081 (cc-by-sa), 67764933 (cc-by-nc), 194078704 (cc0), 83749475 (cc-by), 395192432 (cc-by-nc). Saved in $S/refs7j/valonia with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- looks.json had tall 1.2 / wide 0.9 ('ovoid, taller than wide'), which stretched the bubbles 1.33x into eggs; photos show round to slightly ovoid cells. Fixed to tall 1.05 / wide 1.0 (1.0/1.0 collided with pachytheca's look key).
## Model log
- Before: Bubble form (many small balls, tile 65k). After: UWValonia - 3-5 glossy round bubbles (R 1-4 cm scale) with a silver sheen band; looks.json tall/wide fixed from 1.2/0.9 (eggs) to 1.05/1.0. Specimen/tile tris 6194/65100 -> 6390/4180. Verdict: improved. Unverified in-game (preview harness only).
